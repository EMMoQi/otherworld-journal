"""
Otherworld Journal — local development server
Run:    python server.py
Access: http://127.0.0.1:5000
Requires: Python 3.8+ standard library only

Runtime environment variables (all optional):
  OPENAI_API_KEY          — your OpenAI secret key (never logged or echoed)
  OPENAI_TEXT_MODEL       — chat model, default: gpt-4.1-mini
  OPENAI_IMAGE_MODEL      — image model, default: gpt-image-1.5
  OPENAI_TIMEOUT          — HTTP timeout in seconds, default: 60

The server never reads or stores the key anywhere except in-process memory
from the environment. No key is ever sent to the browser.

AI endpoints require the key; they return a clear error when unconfigured.
"""

import base64
import openai_transport
import gemini_transport
import creative_agent
import journal_core
import hashlib
import hmac
import http.server
import io
import json
import mimetypes
import os
import re
import secrets
import sqlite3
import threading
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from contextlib import contextmanager
from http.cookies import SimpleCookie
from typing import Optional

# ── Configuration ────────────────────────────────────
HOST = "127.0.0.1"
PORT = 5000
DB_PATH = os.environ.get("NOTEBOOK_DB_PATH", os.path.join(os.path.dirname(__file__), "data.db"))
SESSION_COOKIE = "yw_session"
STATIC_DIR = os.path.dirname(os.path.abspath(__file__))

# File-upload limits
MAX_IMPORT_FILES     = 20
MAX_IMPORT_BYTES     = 20 * 1024 * 1024   # 20 MB per file
MAX_PORTRAIT_BYTES   = 10 * 1024 * 1024   # 10 MB
ALLOWED_TEXT_EXTS    = {".txt", ".md"}
ALLOWED_IMAGE_EXTS   = {".png", ".jpg", ".jpeg", ".webp"}
ALLOWED_IMPORT_EXTS  = ALLOWED_TEXT_EXTS | ALLOWED_IMAGE_EXTS

# AI provider — read once at startup, never transmitted to client
_OPENAI_KEY          = os.environ.get("OPENAI_API_KEY", "")
_TEXT_MODEL          = os.environ.get("OPENAI_TEXT_MODEL", "gpt-4.1-mini")
_IMAGE_MODEL         = os.environ.get("OPENAI_IMAGE_MODEL", "gpt-image-1.5")
_AI_TIMEOUT          = int(os.environ.get("OPENAI_TIMEOUT", "60"))
_OPENAI_CHAT_URL     = "https://api.openai.com/v1/chat/completions"
_OPENAI_IMAGE_URL    = "https://api.openai.com/v1/images/generations"
_AI_VERIFIED = False
_AI_PROVIDER = 'openai'
WORKFLOW_PROTOCOL = 'creative-journeys-v3'
_RECOVERED_DATABASES = set()

# Multipart safety
MAX_MULTIPART_BYTES = 50 * 1024 * 1024  # 50 MB total

# ── Database ─────────────────────────────────────────
_db_lock = threading.Lock()


@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    try:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        with conn:
            yield conn
    finally:
        conn.close()


def init_db():
    """Create tables if absent; additive migrations only — existing data is preserved."""
    with _db_lock, get_db() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                username   TEXT    NOT NULL UNIQUE COLLATE NOCASE,
                salt       TEXT    NOT NULL,
                hash       TEXT    NOT NULL,
                created_at TEXT    NOT NULL
            );
            CREATE TABLE IF NOT EXISTS sessions (
                token      TEXT    PRIMARY KEY,
                user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                created_at TEXT    NOT NULL
            );
            CREATE TABLE IF NOT EXISTS notebooks (
                id         TEXT    PRIMARY KEY,
                user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                title      TEXT    NOT NULL,
                synopsis   TEXT    NOT NULL DEFAULT '',
                body       TEXT    NOT NULL DEFAULT '',
                created_at TEXT    NOT NULL,
                updated_at TEXT    NOT NULL
            );
            CREATE TABLE IF NOT EXISTS characters (
                id          TEXT    PRIMARY KEY,
                notebook_id TEXT    NOT NULL REFERENCES notebooks(id) ON DELETE CASCADE,
                name        TEXT    NOT NULL DEFAULT '',
                description TEXT    NOT NULL DEFAULT '',
                portrait    BLOB,
                portrait_mime TEXT  DEFAULT NULL,
                sort_order  INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS worlds (
                id          TEXT    PRIMARY KEY,
                notebook_id TEXT    NOT NULL REFERENCES notebooks(id) ON DELETE CASCADE,
                name        TEXT    NOT NULL DEFAULT '',
                description TEXT    NOT NULL DEFAULT '',
                sort_order  INTEGER NOT NULL DEFAULT 0,
                is_origin   INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS imports (
                id          TEXT    PRIMARY KEY,
                notebook_id TEXT    NOT NULL REFERENCES notebooks(id) ON DELETE CASCADE,
                user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                filename    TEXT    NOT NULL,
                mime        TEXT    NOT NULL,
                size        INTEGER NOT NULL,
                data        BLOB    NOT NULL,
                uploaded_at TEXT    NOT NULL,
                character_id TEXT   DEFAULT NULL
            );
        """)
        # Additive migration: portrait columns on characters (safe on old schema)
        for col, defn in [("portrait", "BLOB"), ("portrait_mime", "TEXT DEFAULT NULL")]:
            try:
                conn.execute(f"ALTER TABLE characters ADD COLUMN {col} {defn}")
            except sqlite3.OperationalError:
                pass  # column already exists
        # Additive migration: character_id on imports
        try:
            conn.execute("ALTER TABLE imports ADD COLUMN character_id TEXT DEFAULT NULL")
        except sqlite3.OperationalError:
            pass  # column already exists

        journal_core.init_schema(conn)
        journal_core.migrate_worldlines(conn)
        if DB_PATH not in _RECOVERED_DATABASES:
            conn.execute("UPDATE journal_tasks SET status='failed',error='Server restarted before completion. Your request is saved; retry to generate a new candidate.' WHERE status IN ('queued','running')")
            _RECOVERED_DATABASES.add(DB_PATH)


# ── Password hashing ─────────────────────────────────
def hash_password(password: str, salt: Optional[str] = None):
    if salt is None:
        salt = secrets.token_hex(32)
    h = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 260_000)
    return salt, h.hex()


def verify_password(password: str, salt: str, stored: str) -> bool:
    _, h = hash_password(password, salt)
    return hmac.compare_digest(h, stored)


# ── Sessions ─────────────────────────────────────────
def create_session(user_id: int) -> str:
    token = secrets.token_hex(32)
    with _db_lock, get_db() as conn:
        conn.execute(
            "INSERT INTO sessions (token, user_id, created_at) VALUES (?,?,?)",
            (token, user_id, now_iso()),
        )
    return token


def get_session_user(token: str) -> Optional[sqlite3.Row]:
    if not token:
        return None
    with get_db() as conn:
        return conn.execute(
            "SELECT u.id, u.username FROM users u "
            "JOIN sessions s ON s.user_id=u.id WHERE s.token=?",
            (token,),
        ).fetchone()


def delete_session(token: str):
    with _db_lock, get_db() as conn:
        conn.execute("DELETE FROM sessions WHERE token=?", (token,))


# ── Validation ───────────────────────────────────────
USERNAME_RE = re.compile(r"^[A-Za-z0-9_\u4e00-\u9fff]{2,32}$")


def validate_username(v: str) -> Optional[str]:
    if not v or not USERNAME_RE.match(v):
        return "Username: 2–32 characters, letters/digits/underscores/Chinese only"
    return None


def validate_password(v: str) -> Optional[str]:
    if not v or len(v) < 6:
        return "Password must be at least 6 characters"
    if len(v) > 128:
        return "Password too long"
    return None


def validate_title(v: str) -> Optional[str]:
    v = v.strip()
    if not v:
        return "Title cannot be empty"
    if len(v) > 200:
        return "Title too long (max 200 characters)"
    return None


# ── Utilities ────────────────────────────────────────
def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def gen_id(prefix: str = "") -> str:
    return prefix + secrets.token_hex(8)


def image_mime(data):
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return "image/webp"
    return None


def parse_cookie(handler) -> dict:
    raw = handler.headers.get("Cookie", "")
    c = SimpleCookie(raw)
    return {k: m.value for k, m in c.items()}


def parse_body_json(handler) -> dict:
    length = int(handler.headers.get("Content-Length", 0))
    if length == 0:
        return {}
    raw = handler.rfile.read(length).decode("utf-8")
    ct = handler.headers.get("Content-Type", "")
    if "application/json" in ct:
        try:
            return json.loads(raw)
        except Exception:
            return {}
    return dict(urllib.parse.parse_qsl(raw))


def send_json(handler, status: int, data: dict, set_cookie: str = ""):
    body = json.dumps(data, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("Cache-Control", "no-store")
    handler.send_header("X-Content-Type-Options", "nosniff")
    if set_cookie:
        handler.send_header("Set-Cookie", set_cookie)
    handler.end_headers()
    handler.wfile.write(body)


def session_cookie_header(token: str, delete: bool = False) -> str:
    if delete:
        return f"{SESSION_COOKIE}=; HttpOnly; SameSite=Strict; Path=/; Max-Age=0"
    return f"{SESSION_COOKIE}={token}; HttpOnly; SameSite=Strict; Path=/"


# ── Multipart parser (stdlib only) ───────────────────
def parse_multipart(handler):
    """
    Minimal multipart/form-data parser.
    Returns list of dicts: {name, filename, content_type, data (bytes)}.
    Rejects requests whose Content-Length exceeds MAX_MULTIPART_BYTES.
    """
    ct = handler.headers.get("Content-Type", "")
    boundary_match = re.search(r"boundary=([^\s;]+)", ct)
    if not boundary_match:
        return []
    boundary = boundary_match.group(1).encode()
    length = int(handler.headers.get("Content-Length", 0))
    if length == 0:
        return []
    if length > MAX_MULTIPART_BYTES:
        # Drain the socket so the connection stays clean, then refuse
        handler.rfile.read(min(length, 65536))
        raise ValueError(f"Multipart body too large ({length} bytes, max {MAX_MULTIPART_BYTES})")
    raw = handler.rfile.read(length)
    parts = []
    delimiter = b"--" + boundary
    segments = raw.split(delimiter)
    for seg in segments[1:]:
        if seg.strip() in (b"--", b"--\r\n", b""):
            continue
        # split headers from body
        if b"\r\n\r\n" in seg:
            hdr_raw, body = seg.split(b"\r\n\r\n", 1)
        elif b"\n\n" in seg:
            hdr_raw, body = seg.split(b"\n\n", 1)
        else:
            continue
        # strip trailing boundary marker
        if body.endswith(b"\r\n"):
            body = body[:-2]
        # parse headers
        hdrs = {}
        for line in hdr_raw.decode("utf-8", errors="replace").splitlines():
            if ":" in line:
                k, _, v = line.partition(":")
                hdrs[k.strip().lower()] = v.strip()
        disp = hdrs.get("content-disposition", "")
        name_m = re.search(r'name="([^"]*)"', disp)
        file_m = re.search(r'filename="([^"]*)"', disp)
        parts.append({
            "name": name_m.group(1) if name_m else "",
            "filename": file_m.group(1) if file_m else None,
            "content_type": hdrs.get("content-type", "application/octet-stream"),
            "data": body,
        })
    return parts


# ── OpenAI transport ─────────────────────────────────
def _openai_post(url: str, payload: dict) -> dict:
    return openai_transport.post(url, payload, _OPENAI_KEY, _AI_TIMEOUT)


def ai_chat(system_prompt: str, user_message: str, history=None, max_tokens=1800, structured=False) -> str:
    global _AI_VERIFIED
    if _AI_PROVIDER == 'gemini':
        reply = gemini_transport.chat(_TEXT_MODEL, _OPENAI_KEY, system_prompt,
                                     user_message, _AI_TIMEOUT, history, max_tokens, structured)
    else:
        reply = openai_transport.chat(_OPENAI_CHAT_URL, _TEXT_MODEL, _OPENAI_KEY,
                                     system_prompt, user_message, _AI_TIMEOUT, history, max_tokens, structured)
    _AI_VERIFIED = True
    return reply


def ai_generate_image(prompt: str) -> bytes:
    if _AI_PROVIDER == 'gemini':
        raise RuntimeError('Gemini text-only mode: upload an image instead. Paid image generation is disabled.')
    return openai_transport.image(_OPENAI_IMAGE_URL, _IMAGE_MODEL, _OPENAI_KEY, prompt, _AI_TIMEOUT)


# ── Request handler ──────────────────────────────────
class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print(f"  {self.address_string()} {fmt % args}")

    # dispatch POST
    def do_POST(self):
        path = self.path.split("?")[0]
        if journal_core.dispatch(self, "POST", path, globals()): return
        if path == "/api/register":
            self._api_register()
        elif path == "/api/login":
            self._api_login()
        elif path == "/api/logout":
            self._api_logout()
        elif path == "/api/notebooks":
            self._api_notebook_create()
        elif re.match(r"^/api/notebooks/[a-f0-9]+$", path):
            self._api_notebook_save(path.rsplit("/", 1)[-1])
        elif re.match(r"^/api/notebooks/[a-f0-9]+/delete$", path):
            self._api_notebook_delete(path.split("/")[3])
        elif re.match(r"^/api/notebooks/[a-f0-9]+/imports$", path):
            self._api_import_upload(path.split("/")[3])
        elif re.match(r"^/api/notebooks/[a-f0-9]+/imports/[a-f0-9]+/delete$", path):
            parts = path.split("/")
            self._api_import_delete(parts[3], parts[5])
        elif re.match(r"^/api/characters/[a-f0-9]+/portrait$", path):
            self._api_portrait_upload(path.split("/")[3])
        elif path == "/api/ai/chat":
            self._api_ai_chat()
        elif path == "/api/ai/image":
            self._api_ai_image()
        else:
            self.send_error(404)

    def do_GET_import_download(self, path):
        # /api/imports/<id>/download
        pass

    # extend GET dispatch for downloads
    def _extended_get(self, path):
        m = re.match(r"^/api/imports/([a-f0-9]+)/download$", path)
        if m:
            self._api_import_download(m.group(1))
            return True
        m = re.match(r"^/api/characters/([a-f0-9]+)/portrait$", path)
        if m:
            self._api_portrait_get(m.group(1))
            return True
        return False

    def do_GET(self):
        path = self.path.split("?")[0]
        if journal_core.dispatch(self, "GET", path, globals()): return
        if self._extended_get(path):
            return
        if path == "/journal-workspace.js":
            self._serve_static("journal-workspace.js")
        elif path in ("/", "/index.html"):
            self._serve_static("index.html")
        elif path == "/api/health":
            send_json(self, 200, {"ok": True, "service": "otherworld-journal", "workflow_protocol": WORKFLOW_PROTOCOL})
        elif path == "/api/me":
            self._api_me()
        elif path == "/api/ai/status":
            self._api_ai_status()
        elif path.startswith("/api/notebooks"):
            self._api_notebooks_get(path)
        else:
            self.send_error(404)

    # ── static ──
    def _serve_static(self, filename: str):
        fp = os.path.join(STATIC_DIR, filename)
        if not os.path.exists(fp):
            self.send_error(404)
            return
        with open(fp, "rb") as f:
            data = f.read()
        self.send_response(200)
        self.send_header("Content-Type", "text/javascript; charset=utf-8" if filename.endswith(".js") else "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    # ── auth ──
    def _current_user(self):
        cookies = parse_cookie(self)
        token = cookies.get(SESSION_COOKIE, "")
        return token, get_session_user(token)

    def _api_me(self):
        _, user = self._current_user()
        if user:
            send_json(self, 200, {"ok": True, "username": user["username"], "id": user["id"]})
        else:
            send_json(self, 401, {"ok": False, "error": "Not signed in"})

    def _api_register(self):
        body = parse_body_json(self)
        username = (body.get("username") or "").strip()
        password = body.get("password") or ""
        err = validate_username(username) or validate_password(password)
        if err:
            send_json(self, 400, {"ok": False, "error": err})
            return
        salt, h = hash_password(password)
        try:
            with _db_lock, get_db() as conn:
                conn.execute(
                    "INSERT INTO users (username, salt, hash, created_at) VALUES (?,?,?,?)",
                    (username, salt, h, now_iso()),
                )
                user_id = conn.execute(
                    "SELECT id FROM users WHERE username=?", (username,)
                ).fetchone()["id"]
        except sqlite3.IntegrityError:
            send_json(self, 409, {"ok": False, "error": "Username already taken"})
            return
        token = create_session(user_id)
        send_json(self, 200, {"ok": True, "username": username},
                  set_cookie=session_cookie_header(token))

    def _api_login(self):
        body = parse_body_json(self)
        username = (body.get("username") or "").strip()
        password = body.get("password") or ""
        if not username or not password:
            send_json(self, 400, {"ok": False, "error": "Username and password required"})
            return
        with get_db() as conn:
            row = conn.execute(
                "SELECT id, salt, hash FROM users WHERE username=? COLLATE NOCASE",
                (username,),
            ).fetchone()
        if not row or not verify_password(password, row["salt"], row["hash"]):
            send_json(self, 401, {"ok": False, "error": "Incorrect username or password"})
            return
        token = create_session(row["id"])
        send_json(self, 200, {"ok": True, "username": username},
                  set_cookie=session_cookie_header(token))

    def _api_logout(self):
        token, _ = self._current_user()
        if token:
            delete_session(token)
        send_json(self, 200, {"ok": True},
                  set_cookie=session_cookie_header("", delete=True))

    # ── notebooks ──
    def _api_notebooks_get(self, path: str):
        _, user = self._current_user()
        if not user:
            send_json(self, 401, {"ok": False, "error": "Not signed in"})
            return
        uid = user["id"]

        if path == "/api/notebooks":
            with get_db() as conn:
                rows = conn.execute(
                    "SELECT id, title, created_at, updated_at FROM notebooks "
                    "WHERE user_id=? ORDER BY updated_at DESC",
                    (uid,),
                ).fetchall()
            send_json(self, 200, {"ok": True, "notebooks": [dict(r) for r in rows]})
            return

        m = re.match(r"^/api/notebooks/([a-f0-9]+)$", path)
        if m:
            nb_id = m.group(1)
            with get_db() as conn:
                nb = conn.execute(
                    "SELECT * FROM notebooks WHERE id=? AND user_id=?",
                    (nb_id, uid),
                ).fetchone()
                if not nb:
                    send_json(self, 404, {"ok": False, "error": "Notebook not found"})
                    return
                chars = conn.execute(
                    "SELECT id, name, description, portrait_mime FROM characters "
                    "WHERE notebook_id=? ORDER BY sort_order",
                    (nb_id,),
                ).fetchall()
                worlds = conn.execute(
                    "SELECT id, name, description, is_origin FROM worlds "
                    "WHERE notebook_id=? ORDER BY sort_order",
                    (nb_id,),
                ).fetchall()
                # Origin files only; IF-owned files appear in their own line.
                origin_line = journal_core.resolve_line(conn, nb_id)
                imports = journal_core.line_imports_listing(conn, nb_id, origin_line)
                wl_rows = conn.execute(
                    "SELECT id,name,entry_point,source_worldline_id,created_at,is_origin,branch_note "
                    "FROM worldlines WHERE notebook_id=? ORDER BY is_origin DESC,rowid",
                    (nb_id,),
                ).fetchall()
            # add has_portrait flag instead of sending blob over list
            char_list = []
            for c in chars:
                d = dict(c)
                d["has_portrait"] = d.pop("portrait_mime") is not None
                char_list.append(d)
            send_json(self, 200, {
                "ok": True,
                "notebook": {
                    **dict(nb),
                    "characters": char_list,
                    "worlds": [dict(w) for w in worlds],
                    "imports": [dict(i) for i in imports],
                    "worldlines": [dict(r) for r in wl_rows],
                },
            })
            return

        # /api/notebooks/<id>/imports listing
        m2 = re.match(r"^/api/notebooks/([a-f0-9]+)/imports$", path)
        if m2:
            nb_id = m2.group(1)
            with get_db() as conn:
                if not conn.execute("SELECT 1 FROM notebooks WHERE id=? AND user_id=?", (nb_id, uid)).fetchone():
                    send_json(self, 404, {"ok": False, "error": "Notebook not found"})
                    return
                try:
                    line = journal_core.resolve_line(conn, nb_id, journal_core.query_param(self, "worldline_id"))
                except journal_core.Problem as error:
                    send_json(self, error.status, {"ok": False, "error": error.message})
                    return
                rows = journal_core.line_imports_listing(conn, nb_id, line)
            send_json(self, 200, {"ok": True, "imports": rows})
            return

        self.send_error(404)

    def _api_notebook_create(self):
        _, user = self._current_user()
        if not user:
            send_json(self, 401, {"ok": False, "error": "Not signed in"})
            return
        body = parse_body_json(self)
        title = (body.get("title") or "").strip()
        err = validate_title(title)
        if err:
            send_json(self, 400, {"ok": False, "error": err})
            return
        nb_id = gen_id()
        origin_id = gen_id("w")
        wl_id = "wl" + secrets.token_hex(8)
        ts = now_iso()
        with _db_lock, get_db() as conn:
            conn.execute(
                "INSERT INTO notebooks (id,user_id,title,synopsis,body,created_at,updated_at) "
                "VALUES (?,?,?,?,?,?,?)",
                (nb_id, user["id"], title, "", "", ts, ts),
            )
            conn.execute(
                "INSERT INTO worlds (id,notebook_id,name,description,sort_order,is_origin) "
                "VALUES (?,?,?,?,?,?)",
                (origin_id, nb_id, "Origin World", "", 0, 1),
            )
            # Origin worldline row. Origin text stays in notebooks; no wl_body copy.
            conn.execute(
                "INSERT INTO worldlines(id,notebook_id,name,entry_point,source_worldline_id,created_at,is_origin) "
                "VALUES(?,?,'Origin World','origin',NULL,?,1)",
                (wl_id, nb_id, ts),
            )
        send_json(self, 200, {"ok": True, "id": nb_id})

    def _api_notebook_save(self, nb_id: str):
        _, user = self._current_user()
        if not user:
            send_json(self, 401, {"ok": False, "error": "Not signed in"})
            return
        body = parse_body_json(self)
        with get_db() as conn:
            nb = conn.execute(
                "SELECT id FROM notebooks WHERE id=? AND user_id=?",
                (nb_id, user["id"]),
            ).fetchone()
        if not nb:
            send_json(self, 404, {"ok": False, "error": "Notebook not found"})
            return
        ts = now_iso()
        with _db_lock, get_db() as conn:
            # Validate the entire write before changing any records. Returning
            # normally from a connection context commits its transaction.
            for key in ("title", "synopsis", "body"):
                if key in body and not isinstance(body[key], str):
                    send_json(self, 400, {"ok": False, "error": f"{key} must be text"})
                    return
            if "title" in body and validate_title(body["title"]):
                send_json(self, 400, {"ok": False, "error": validate_title(body["title"])})
                return
            for key, table in (("characters", "characters"), ("worlds", "worlds")):
                if key not in body:
                    continue
                entries = body[key]
                if not isinstance(entries, list) or not all(isinstance(e, dict) for e in entries):
                    send_json(self, 400, {"ok": False, "error": f"{key} must be a list of objects"})
                    return
                ids = [str(e["id"]) for e in entries if e.get("id")]
                if len(ids) != len(set(ids)):
                    send_json(self, 400, {"ok": False, "error": f"Duplicate IDs in {key}"})
                    return
                if ids:
                    placeholders = ",".join("?" * len(ids))
                    conflict = conn.execute(
                        f"SELECT id FROM {table} WHERE id IN ({placeholders}) AND notebook_id != ?",
                        ids + [nb_id],
                    ).fetchone()
                    if conflict:
                        send_json(self, 409, {"ok": False, "error": f"{key} ID belongs to another notebook"})
                        return
                    if conn.execute(f"SELECT 1 FROM wl_{table} WHERE id IN ({placeholders})", ids).fetchone():
                        send_json(self, 409, {"ok": False, "error": f"{key} ID belongs to an independent IF; switch to that IF to edit it"})
                        return
            if any(k in body for k in ("title", "synopsis", "body")):
                fields, vals = [], []
                for k in ("title", "synopsis", "body"):
                    if k in body:
                        fields.append(f"{k}=?")
                        vals.append(body[k])
                fields.append("updated_at=?")
                vals.extend([ts, nb_id])
                conn.execute(f"UPDATE notebooks SET {', '.join(fields)} WHERE id=?", vals)
            if "characters" in body:
                incoming = body["characters"]
                # Collect all incoming IDs that look like persisted rows
                incoming_ids = [
                    str(ch["id"]) for ch in incoming if ch.get("id")
                ]
                # Guard: reject any ID that is already owned by a different notebook
                if incoming_ids:
                    placeholders = ",".join("?" * len(incoming_ids))
                    conflicts = conn.execute(
                        f"SELECT id FROM characters WHERE id IN ({placeholders}) AND notebook_id != ?",
                        incoming_ids + [nb_id],
                    ).fetchall()
                    if conflicts:
                        conflict_ids = ", ".join(r["id"] for r in conflicts)
                        send_json(self, 409, {"ok": False,
                            "error": f"Character ID conflict: {conflict_ids} belongs to another notebook"})
                        return
                # Delete rows no longer in the list (keeps portraits for retained rows)
                if incoming_ids:
                    placeholders = ",".join("?" * len(incoming_ids))
                    conn.execute(
                        f"DELETE FROM characters WHERE notebook_id=? AND id NOT IN ({placeholders})",
                        [nb_id] + incoming_ids,
                    )
                else:
                    conn.execute("DELETE FROM characters WHERE notebook_id=?", (nb_id,))
                for i, ch in enumerate(incoming):
                    cid = str(ch.get("id") or gen_id("c"))
                    name = str(ch.get("name") or "")[:200]
                    desc = str(ch.get("description") or "")
                    # Scope the existence check to this notebook to preserve portrait bytes
                    existing = conn.execute(
                        "SELECT id FROM characters WHERE id=? AND notebook_id=?",
                        (cid, nb_id),
                    ).fetchone()
                    if existing:
                        conn.execute(
                            "UPDATE characters SET name=?, description=?, sort_order=? "
                            "WHERE id=? AND notebook_id=?",
                            (name, desc, i, cid, nb_id),
                        )
                    else:
                        conn.execute(
                            "INSERT INTO characters (id,notebook_id,name,description,sort_order) "
                            "VALUES (?,?,?,?,?)",
                            (cid, nb_id, name, desc, i),
                        )
            if "worlds" in body:
                conn.execute("DELETE FROM worlds WHERE notebook_id=?", (nb_id,))
                for i, w in enumerate(body["worlds"]):
                    wid = w.get("id") or gen_id("w")
                    conn.execute(
                        "INSERT INTO worlds (id,notebook_id,name,description,sort_order,is_origin) "
                        "VALUES (?,?,?,?,?,?)",
                        (wid, nb_id,
                         str(w.get("name") or "")[:200],
                         str(w.get("description") or ""),
                         i,
                         1 if w.get("is_origin") else 0),
                    )
            conn.execute("UPDATE notebooks SET updated_at=? WHERE id=?", (ts, nb_id))
        send_json(self, 200, {"ok": True})

    def _api_notebook_delete(self, nb_id: str):
        _, user = self._current_user()
        if not user:
            send_json(self, 401, {"ok": False, "error": "Not signed in"})
            return
        with _db_lock, get_db() as conn:
            nb = conn.execute(
                "SELECT id FROM notebooks WHERE id=? AND user_id=?",
                (nb_id, user["id"]),
            ).fetchone()
            if not nb:
                send_json(self, 404, {"ok": False, "error": "Notebook not found"})
                return
            conn.execute("DELETE FROM notebooks WHERE id=?", (nb_id,))
        send_json(self, 200, {"ok": True})

    # ── file imports ──
    def _api_import_upload(self, nb_id: str):
        _, user = self._current_user()
        if not user:
            send_json(self, 401, {"ok": False, "error": "Not signed in"})
            return
        with get_db() as conn:
            nb = conn.execute(
                "SELECT id FROM notebooks WHERE id=? AND user_id=?",
                (nb_id, user["id"]),
            ).fetchone()
        if not nb:
            send_json(self, 404, {"ok": False, "error": "Notebook not found"})
            return
        # check existing count
        with get_db() as conn:
            existing = conn.execute(
                "SELECT COUNT(*) as n FROM imports WHERE notebook_id=?", (nb_id,)
            ).fetchone()["n"]
        try:
            parts = parse_multipart(self)
        except ValueError as e:
            send_json(self, 413, {"ok": False, "error": str(e)})
            return
        # Extract character_id and worldline_id from non-file form fields
        character_id = None
        worldline_field = None
        for p in parts:
            if p["filename"] is None and p["name"] in ("character_id", "worldline_id"):
                value = p["data"].decode("utf-8", errors="replace").strip()
                if value and p["name"] == "character_id":
                    character_id = value
                elif value:
                    worldline_field = value
        # The upload belongs to the line it was sent from; its character must be in that line.
        with get_db() as conn:
            try:
                upload_line = journal_core.resolve_line(conn, nb_id, worldline_field)
            except journal_core.Problem as error:
                send_json(self, error.status, {"ok": False, "error": error.message})
                return
            if character_id and not journal_core.line_character_exists(conn, nb_id, upload_line, character_id):
                send_json(self, 400, {"ok": False, "error": "character_id does not belong to this notebook worldline"})
                return
        file_parts = [p for p in parts if p["filename"]]
        if not file_parts:
            send_json(self, 400, {"ok": False, "error": "No files received"})
            return
        if existing + len(file_parts) > MAX_IMPORT_FILES:
            send_json(self, 400, {"ok": False,
                "error": f"Too many files (max {MAX_IMPORT_FILES} per notebook)"})
            return
        saved = []
        errors = []
        for p in file_parts:
            fname = p["filename"]
            ext = os.path.splitext(fname)[1].lower()
            if ext not in ALLOWED_IMPORT_EXTS:
                errors.append(f"{fname}: unsupported format (use .txt .md .png .jpg .jpeg .webp)")
                continue
            data = p["data"]
            if len(data) > MAX_IMPORT_BYTES:
                errors.append(f"{fname}: file too large (max 20 MB)")
                continue
            # Validate declared vs expected content type
            ct_declared = (p["content_type"] or "").split(";")[0].strip().lower()
            if ext in ALLOWED_TEXT_EXTS:
                # validate UTF-8
                try:
                    data.decode("utf-8")
                except UnicodeDecodeError:
                    errors.append(f"{fname}: file is not valid UTF-8 text")
                    continue
                mime = "text/plain; charset=utf-8"
            else:
                # image — use declared or guess
                guessed = mimetypes.guess_type(fname)[0] or "application/octet-stream"
                mime = ct_declared if ct_declared.startswith("image/") else guessed
                # Reject non-image declared types for image extensions
                if ct_declared and not ct_declared.startswith("image/") and ct_declared != "application/octet-stream":
                    errors.append(f"{fname}: content type mismatch")
                    continue
            fid = gen_id()
            with _db_lock, get_db() as conn:
                conn.execute(
                    "INSERT INTO imports (id,notebook_id,user_id,filename,mime,size,data,uploaded_at,character_id) "
                    "VALUES (?,?,?,?,?,?,?,?,?)",
                    (fid, nb_id, user["id"], fname, mime, len(data), data, now_iso(),
                     character_id if upload_line["origin"] else None),
                )
                journal_core.attach_import(conn, nb_id, upload_line, fid, character_id)
            saved.append({"id": fid, "filename": fname, "mime": mime, "size": len(data),
                          "character_id": character_id})
        send_json(self, 200, {"ok": True, "saved": saved, "errors": errors})

    def _api_import_delete(self, nb_id: str, file_id: str):
        _, user = self._current_user()
        if not user:
            send_json(self, 401, {"ok": False, "error": "Not signed in"})
            return
        with _db_lock, get_db() as conn:
            row = conn.execute(
                "SELECT id FROM imports WHERE id=? AND notebook_id=? AND user_id=?",
                (file_id, nb_id, user["id"]),
            ).fetchone()
            if not row:
                send_json(self, 404, {"ok": False, "error": "File not found"})
                return
            # Removing a file from one line keeps the bytes for any line still using them.
            try:
                line = journal_core.resolve_line(conn, nb_id, journal_core.query_param(self, "worldline_id"))
                outcome = journal_core.release_import(conn, nb_id, line, file_id)
            except journal_core.Problem as error:
                send_json(self, error.status, {"ok": False, "error": error.message})
                return
        send_json(self, 200, {"ok": True, "file": outcome})

    def _api_import_download(self, file_id: str):
        _, user = self._current_user()
        if not user:
            send_json(self, 401, {"ok": False, "error": "Not signed in"})
            return
        # Without worldline_id (older links) only the account is checked. A request that
        # names a line must be for a line that actually uses this file.
        claimed_line = journal_core.query_param(self, "worldline_id")
        with get_db() as conn:
            row = conn.execute(
                "SELECT notebook_id, filename, mime, data FROM imports WHERE id=? AND user_id=?",
                (file_id, user["id"]),
            ).fetchone()
            if row and claimed_line is not None:
                try:
                    line = journal_core.resolve_line(conn, row["notebook_id"], claimed_line)
                except journal_core.Problem as error:
                    send_json(self, error.status, {"ok": False, "error": error.message})
                    return
                if file_id not in journal_core.line_import_ids(conn, row["notebook_id"], line):
                    send_json(self, 409, {"ok": False, "error": "This file belongs to another worldline. Switch to that worldline to download it."})
                    return
        if not row:
            self.send_error(404)
            return
        data = bytes(row["data"])
        self.send_response(200)
        self.send_header("Content-Type", row["mime"])
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        # RFC 5987 Unicode filename
        encoded = urllib.parse.quote(row["filename"], safe="")
        ascii_fallback = row["filename"].encode("ascii", "replace").decode()
        self.send_header(
            "Content-Disposition",
            f'attachment; filename="{ascii_fallback}"; filename*=UTF-8\'\'{encoded}'
        )
        self.end_headers()
        self.wfile.write(data)

    # ── character portrait ──
    def _api_portrait_upload(self, char_id: str):
        _, user = self._current_user()
        if not user:
            send_json(self, 401, {"ok": False, "error": "Not signed in"})
            return
        with get_db() as conn:
            ch = conn.execute(
                "SELECT c.id, c.notebook_id FROM characters c "
                "JOIN notebooks n ON n.id=c.notebook_id "
                "WHERE c.id=? AND n.user_id=?",
                (char_id, user["id"]),
            ).fetchone()
        if not ch:
            send_json(self, 404, {"ok": False, "error": "Character not found"})
            return
        try:
            parts = parse_multipart(self)
        except ValueError as e:
            send_json(self, 413, {"ok": False, "error": str(e)})
            return
        file_parts = [p for p in parts if p["filename"]]
        if not file_parts:
            send_json(self, 400, {"ok": False, "error": "No image received"})
            return
        p = file_parts[0]
        ext = os.path.splitext(p["filename"])[1].lower()
        if ext not in ALLOWED_IMAGE_EXTS:
            send_json(self, 400, {"ok": False, "error": "Only PNG, JPEG, or WebP images accepted"})
            return
        data = p["data"]
        if len(data) > MAX_PORTRAIT_BYTES:
            send_json(self, 400, {"ok": False, "error": "Image too large (max 10 MB)"})
            return
        mime = image_mime(data)
        if not mime:
            send_json(self, 400, {"ok": False, "error": "File is not a recognized PNG, JPEG, or WebP image"})
            return
        with _db_lock, get_db() as conn:
            conn.execute(
                "UPDATE characters SET portrait=?, portrait_mime=? WHERE id=?",
                (data, mime, char_id),
            )
        send_json(self, 200, {"ok": True, "mime": mime})

    def _api_portrait_get(self, char_id: str):
        _, user = self._current_user()
        if not user:
            self.send_error(401)
            return
        with get_db() as conn:
            row = conn.execute(
                "SELECT c.portrait, c.portrait_mime FROM characters c "
                "JOIN notebooks n ON n.id=c.notebook_id "
                "WHERE c.id=? AND n.user_id=?",
                (char_id, user["id"]),
            ).fetchone()
        if not row or not row["portrait"]:
            self.send_error(404)
            return
        data = bytes(row["portrait"])
        self.send_response(200)
        self.send_header("Content-Type", row["portrait_mime"] or "image/jpeg")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    # ── AI endpoints ──
    def _api_ai_status(self):
        send_json(self, 200, {
            "ok": True,
            "configured": bool(_OPENAI_KEY),
            "provider": _AI_PROVIDER,
            "text_verified": bool(_OPENAI_KEY) and _AI_VERIFIED,
            "text_model": _TEXT_MODEL if _OPENAI_KEY else None,
            "image_model": _IMAGE_MODEL if _OPENAI_KEY and _AI_PROVIDER == 'openai' else None,
        })

    def _api_ai_chat(self):
        _, user = self._current_user()
        if not user:
            send_json(self, 401, {"ok": False, "error": "Not signed in"})
            return
        if not _OPENAI_KEY:
            send_json(self, 503, {"ok": False, "error": "AI not configured. Start with start-with-ai.cmd."})
            return
        body = parse_body_json(self)
        message = body.get("message")
        if not isinstance(message, str) or not message.strip() or len(message) > 12000:
            send_json(self, 400, {"ok": False, "error": "Message must contain 1–12000 characters"})
            return
        if re.search(r'只(?:看|检查|审阅|阅读|改|修改|改写)|\bonly\s+(?:read|review|check|change|rewrite|edit)\b',message,re.I):
            send_json(self,400,{"ok":False,"error":"Use the review panel to select the exact story node and reading/writing limits before sending this request."})
            return
        nb_id = body.get("notebook_id")
        if not isinstance(nb_id, str) or not nb_id:
            send_json(self, 400, {"ok": False, "error": "Open a notebook before sending a message"})
            return
        # The chat reads only the line the message was sent from. A malformed
        # line ID is refused before any notebook material is read.
        requested_line = body.get("worldline_id")
        if requested_line is not None and (not isinstance(requested_line, str) or
                                           not re.fullmatch(r"origin|wl[a-f0-9]{16}", requested_line)):
            send_json(self, 400, {"ok": False, "error": "Invalid worldline"})
            return
        with get_db() as conn:
            nb = conn.execute("SELECT * FROM notebooks WHERE id=? AND user_id=?",
                              (nb_id, user["id"])).fetchone()
            if not nb:
                send_json(self, 403, {"ok": False, "error": "Notebook access denied"})
                return
            try:
                chat_line = journal_core.resolve_line(conn, nb_id, requested_line)
            except journal_core.Problem as error:
                send_json(self, error.status, {"ok": False, "error": error.message})
                return
            saved = journal_core.snapshot(conn, nb_id, chat_line["id"])
            characters = [{"id": c["id"], "name": c["name"], "description": c["description"]} for c in saved["characters"]]
            worlds = [{"id": w["id"], "name": w["name"], "description": w["description"]} for w in saved["worlds"]]
            imports = []
            for entry in sorted(saved["assets"], key=lambda a: a["id"])[:20]:
                asset = {k: v for k, v in entry.items() if k not in ("mime", "character_id", "inherited_from")}
                if entry["mime"].startswith("text/"):
                    row = conn.execute("SELECT data FROM imports WHERE id=? AND notebook_id=?", (entry["id"], nb_id)).fetchone()
                    if row:
                        asset["text"] = bytes(row["data"]).decode("utf-8", errors="replace")[:6000]
                imports.append(asset)
            nodes = saved["nodes"]
            line_name = saved.get("worldline_name") or "Origin World"
            history_clause, history_params = journal_core.journal_scope(chat_line)
        system_prompt, snapshot = creative_agent.build_context(dict(nb),
            {"id": chat_line["id"], "name": line_name, "synopsis": saved["synopsis"], "body": saved["body"]},
            characters, worlds, imports, nodes)
        history = body.get("history", [])
        if not isinstance(history, list):
            send_json(self, 400, {"ok": False, "error": "Conversation history must be a list"})
            return
        try:
            with get_db() as conn:
                history = [dict(r) for r in conn.execute(f'SELECT role,content FROM journal_messages WHERE notebook_id=? AND {history_clause} ORDER BY rowid DESC LIMIT 12', [nb_id]+history_params)][::-1]
            reply = ai_chat(system_prompt, message.strip(), history)
            # A late reply is stored with the line it was asked from, never the line now open.
            with _db_lock, get_db() as conn:
                if conn.execute("SELECT 1 FROM worldlines WHERE id=? AND notebook_id=?", (chat_line["id"], nb_id)).fetchone():
                    journal_core.record_message(conn, nb_id, 'user', message.strip(), chat_line["id"])
                    journal_core.record_message(conn, nb_id, 'assistant', reply, chat_line["id"])
            send_json(self, 200, {"ok": True, "reply": reply, "model": _TEXT_MODEL,
                "context_sent": snapshot["target"],
                "sources": [{k: v for k, v in source.items() if k != "content"} for source in snapshot["sources"]],
                "omitted_counts": snapshot["omitted_counts"]})
        except RuntimeError as error:
            send_json(self, 502, {"ok": False, "error": str(error)})

    def _api_ai_image(self):
        _, user = self._current_user()
        if not user:
            send_json(self, 401, {"ok": False, "error": "Not signed in"})
            return
        if not _OPENAI_KEY:
            send_json(self, 503, {"ok": False,
                "error": "AI not configured. Set OPENAI_API_KEY on the server."})
            return
        body = parse_body_json(self)
        prompt  = (body.get("prompt") or "").strip()
        nb_id   = body.get("notebook_id") or ""
        char_id = body.get("character_id") or ""
        if not prompt:
            send_json(self, 400, {"ok": False, "error": "prompt is required"})
            return
        if len(prompt) > 1000:
            send_json(self, 400, {"ok": False, "error": "Prompt too long (max 1000 chars)"})
            return
        # verify ownership
        if nb_id:
            with get_db() as conn:
                nb = conn.execute(
                    "SELECT id FROM notebooks WHERE id=? AND user_id=?",
                    (nb_id, user["id"]),
                ).fetchone()
            if not nb:
                send_json(self, 403, {"ok": False, "error": "Notebook access denied"})
                return
        try:
            png_bytes = ai_generate_image(prompt)
            b64 = base64.b64encode(png_bytes).decode("ascii")
            send_json(self, 200, {"ok": True, "b64": b64,
                                  "model": _IMAGE_MODEL,
                                  "prompt_used": prompt})
        except RuntimeError as error:
            # The adapter supplies a redacted, actionable error; no raw provider
            # payload or credential is exposed to the client.
            send_json(self, 502, {"ok": False, "error": str(error)})



# ── Entry point ──────────────────────────────────────
if __name__ == "__main__":
    init_db()
    key_status = "configured" if _OPENAI_KEY else "NOT SET (AI features disabled)"
    server = http.server.ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"""
╔═══════════════════════════════════════════════╗
║  Otherworld Journal — local server            ║
║  http://{HOST}:{PORT}                         ║
║  OpenAI key: {key_status:<31} ║
║  Press Ctrl+C to stop                         ║
╚═══════════════════════════════════════════════╝
""")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
