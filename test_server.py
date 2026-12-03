"""
Otherworld Journal — automated smoke tests
Run:  python test_server.py
No network calls, no live API keys, no user data touched.
Uses a temporary SQLite database destroyed after the run.
"""

import hashlib
import http.client
import io
import json
import os
import sys
import tempfile
import threading
import time
import unittest
import urllib.request
import subprocess
import queue
import re
from unittest.mock import patch

# ── Point the app at a temp DB before importing server ──────────────────
_tmp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_tmp_db.close()
os.environ["_YW_TEST_DB"] = _tmp_db.name  # server.py checks this below

# Patch DB_PATH before the module loads
import importlib
import types

# We load server.py as a module; patch DB_PATH in its namespace
sys.path.insert(0, os.path.dirname(__file__))

# Temporarily redirect DB_PATH
import server as srv
srv.DB_PATH = _tmp_db.name
srv.init_db()

PORT = 0


def _start_test_server():
    s = http.server.ThreadingHTTPServer = __import__("http.server", fromlist=["ThreadingHTTPServer"]).ThreadingHTTPServer
    srv_inst = s(("127.0.0.1", PORT), srv.Handler)
    t = threading.Thread(target=srv_inst.serve_forever, daemon=True)
    t.start()
    time.sleep(0.3)
    return srv_inst


import http.server as _hs

_server_inst = _start_test_server()


# ── Test helpers ─────────────────────────────────────────────────────────
BASE = f"http://127.0.0.1:{_server_inst.server_port}"


def req(method, path, body=None, cookie=""):
    url = BASE + path
    data = json.dumps(body).encode() if body is not None else None
    headers = {"Content-Type": "application/json"} if data else {}
    if cookie:
        headers["Cookie"] = cookie
    r = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(r, timeout=5) as resp:
            raw = resp.read()
            sc  = resp.status
    except urllib.error.HTTPError as e:
        raw = e.read()
        sc  = e.code
    try:
        return sc, json.loads(raw)
    except Exception:
        return sc, {}


def get_session(username="testuser", password="testpass1"):
    """Register (or login if exists) and return cookie string."""
    sc, data = req("POST", "/api/register",
                   {"username": username, "password": password})
    if sc == 409:
        sc, data = req("POST", "/api/login",
                       {"username": username, "password": password})
    assert data.get("ok"), f"auth failed: {data}"
    # extract Set-Cookie
    return f"yw_session=FAKED"   # real cookie comes from urllib; we use direct calls


def get_real_cookie(username, password):
    url = BASE + "/api/register"
    body = json.dumps({"username": username, "password": password}).encode()
    rq = urllib.request.Request(url, data=body,
                                headers={"Content-Type": "application/json"},
                                method="POST")
    try:
        with urllib.request.urlopen(rq, timeout=5) as resp:
            cookie = resp.headers.get("Set-Cookie", "")
            data   = json.loads(resp.read())
    except urllib.error.HTTPError as e:
        # already exists — login
        url2 = BASE + "/api/login"
        rq2 = urllib.request.Request(url2, data=body,
                                     headers={"Content-Type": "application/json"},
                                     method="POST")
        with urllib.request.urlopen(rq2, timeout=5) as resp2:
            cookie = resp2.headers.get("Set-Cookie", "")
            data   = json.loads(resp2.read())
    # cookie is like "yw_session=TOKEN; HttpOnly; ..."
    token_part = cookie.split(";")[0]
    return token_part


# ── Tests ────────────────────────────────────────────────────────────────
class TestLauncher(unittest.TestCase):
    def test_real_launcher_serves_page_and_health(self):
        with tempfile.TemporaryDirectory() as folder:
            env = dict(os.environ, NOTEBOOK_DB_PATH=os.path.join(folder, "isolated.db"), PYTHONUTF8="1")
            proc = subprocess.Popen(
                [sys.executable, "-u", "launch-notebook.py", "--no-browser", "--port", "0"],
                cwd=os.path.dirname(os.path.abspath(__file__)), env=env,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8",
            )
            lines = queue.Queue()
            reader = threading.Thread(target=lambda: lines.put(proc.stdout.readline()), daemon=True)
            reader.start()
            try:
                line = lines.get(timeout=10)
                match = re.search(r"http://127\.0\.0\.1:\d+/", line)
                self.assertIsNotNone(match, line)
                opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
                with opener.open(match[0] + "api/health", timeout=5) as response:
                    self.assertTrue(json.load(response)["ok"])
                with opener.open(match[0], timeout=5) as response:
                    self.assertEqual(response.status, 200)
                    self.assertIn(b'id="auth-screen"', response.read())
                with opener.open(match[0]+"journal-workspace.js",timeout=5) as response:
                    self.assertEqual(response.status,200)
                    self.assertIn('javascript',response.headers['Content-Type'])
                    self.assertIn(b'boot();',response.read())
            finally:
                proc.terminate()
                proc.communicate(timeout=5)
                reader.join(timeout=1)


class TestAuth(unittest.TestCase):

    def setUp(self):
        import secrets
        self.u = "u" + secrets.token_hex(4)
        self.p = "pass123"

    def test_register_ok(self):
        sc, d = req("POST", "/api/register", {"username": self.u, "password": self.p})
        self.assertEqual(sc, 200)
        self.assertTrue(d["ok"])

    def test_register_duplicate(self):
        req("POST", "/api/register", {"username": self.u, "password": self.p})
        sc, d = req("POST", "/api/register", {"username": self.u, "password": self.p})
        self.assertEqual(sc, 409)
        self.assertFalse(d["ok"])

    def test_login_wrong_password(self):
        req("POST", "/api/register", {"username": self.u, "password": self.p})
        sc, d = req("POST", "/api/login", {"username": self.u, "password": "wrong"})
        self.assertEqual(sc, 401)
        self.assertFalse(d["ok"])

    def test_me_unauthenticated(self):
        sc, d = req("GET", "/api/me")
        self.assertEqual(sc, 401)
        self.assertFalse(d["ok"])

    def test_register_short_password(self):
        sc, d = req("POST", "/api/register", {"username": self.u, "password": "abc"})
        self.assertEqual(sc, 400)

    def test_register_bad_username(self):
        sc, d = req("POST", "/api/register", {"username": "a", "password": self.p})
        self.assertEqual(sc, 400)


class TestNotebooks(unittest.TestCase):

    def setUp(self):
        import secrets
        self.u = "nb" + secrets.token_hex(4)
        self.p = "pass456"
        self.cookie = get_real_cookie(self.u, self.p)

    def _req(self, method, path, body=None):
        return req(method, path, body, cookie=self.cookie)

    def test_empty_shelf(self):
        sc, d = self._req("GET", "/api/notebooks")
        self.assertEqual(sc, 200)
        self.assertTrue(d["ok"])
        self.assertEqual(d["notebooks"], [])

    def test_create_and_retrieve(self):
        sc, d = self._req("POST", "/api/notebooks", {"title": "Test Book"})
        self.assertEqual(sc, 200)
        nb_id = d["id"]

        sc2, d2 = self._req("GET", f"/api/notebooks/{nb_id}")
        self.assertEqual(sc2, 200)
        nb = d2["notebook"]
        self.assertEqual(nb["title"], "Test Book")
        # origin world exists
        self.assertTrue(any(w["is_origin"] for w in nb["worlds"]))
        # imports list present
        self.assertIn("imports", nb)

    def test_save_text(self):
        _, d = self._req("POST", "/api/notebooks", {"title": "Save Test"})
        nb_id = d["id"]
        self._req("POST", f"/api/notebooks/{nb_id}",
                  {"synopsis": "Once upon a time…", "body": "Chapter 1"})
        sc2, d2 = self._req("GET", f"/api/notebooks/{nb_id}")
        self.assertEqual(d2["notebook"]["synopsis"], "Once upon a time…")
        self.assertEqual(d2["notebook"]["body"], "Chapter 1")

    def test_conflicting_character_does_not_partially_save_text(self):
        _, first = self._req("POST", "/api/notebooks", {"title": "First"})
        _, second = self._req("POST", "/api/notebooks", {"title": "Second"})
        char = {"id": "c-conflict-" + first["id"], "name": "Original"}
        self.assertEqual(self._req("POST", f'/api/notebooks/{first["id"]}', {"characters": [char]})[0], 200)
        sc, _ = self._req("POST", f'/api/notebooks/{second["id"]}', {
            "body": "Must not be committed", "characters": [char],
        })
        self.assertEqual(sc, 409)
        _, result = self._req("GET", f'/api/notebooks/{second["id"]}')
        self.assertEqual(result["notebook"]["body"], "")

    def test_world_conflict_preserves_existing_content(self):
        _, first = self._req("POST", "/api/notebooks", {"title": "First"})
        _, second = self._req("POST", "/api/notebooks", {"title": "Second"})
        _, source = self._req("GET", f'/api/notebooks/{first["id"]}')
        _, before = self._req("GET", f'/api/notebooks/{second["id"]}')
        sc, _ = self._req("POST", f'/api/notebooks/{second["id"]}', {
            "synopsis": "Must not be committed", "worlds": source["notebook"]["worlds"],
        })
        self.assertEqual(sc, 409)
        _, after = self._req("GET", f'/api/notebooks/{second["id"]}')
        self.assertEqual(after["notebook"], before["notebook"])

    def test_invalid_save_preserves_notebook(self):
        _, nb = self._req("POST", "/api/notebooks", {"title": "Keep title"})
        for payload in ({"title": " "}, {"body": []}, {"characters": [None]},
                        {"characters": [{"id": "duplicate"}, {"id": "duplicate"}]}):
            with self.subTest(payload=payload):
                self.assertEqual(self._req("POST", f'/api/notebooks/{nb["id"]}', payload)[0], 400)
        _, result = self._req("GET", f'/api/notebooks/{nb["id"]}')
        self.assertEqual(result["notebook"]["title"], "Keep title")

    def test_logout_invalidates_session(self):
        self.assertEqual(self._req("POST", "/api/logout")[0], 200)
        self.assertEqual(self._req("GET", "/api/notebooks")[0], 401)

    def test_delete(self):
        _, d = self._req("POST", "/api/notebooks", {"title": "ToDelete"})
        nb_id = d["id"]
        sc, _ = self._req("POST", f"/api/notebooks/{nb_id}/delete")
        self.assertEqual(sc, 200)
        sc2, _ = self._req("GET", f"/api/notebooks/{nb_id}")
        self.assertEqual(sc2, 404)

    def test_isolation(self):
        """Another user cannot access this notebook."""
        import secrets
        u2 = "iso" + secrets.token_hex(4)
        cookie2 = get_real_cookie(u2, "pass789")
        _, d = self._req("POST", "/api/notebooks", {"title": "Private"})
        nb_id = d["id"]
        sc, _ = req("GET", f"/api/notebooks/{nb_id}", cookie=cookie2)
        self.assertEqual(sc, 404)


class TestFileImport(unittest.TestCase):

    def setUp(self):
        import secrets
        self.u = "fi" + secrets.token_hex(4)
        self.cookie = get_real_cookie(self.u, "pass789")
        _, d = req("POST", "/api/notebooks", {"title": "Import NB"},
                   cookie=self.cookie)
        # wait — req() helper doesn't forward cookie properly for multipart
        # use direct urllib here
        url = BASE + "/api/notebooks"
        body = json.dumps({"title": "Import NB2"}).encode()
        rq = urllib.request.Request(url, data=body,
                                    headers={"Content-Type": "application/json",
                                             "Cookie": self.cookie},
                                    method="POST")
        with urllib.request.urlopen(rq, timeout=5) as r:
            self.nb_id = json.loads(r.read())["id"]

    def _multipart_upload(self, path, filename, content, mime):
        boundary = b"testboundary1234"
        body = (
            b"--" + boundary + b"\r\n"
            b'Content-Disposition: form-data; name="file"; filename="' +
            filename.encode() + b'"\r\n'
            b"Content-Type: " + mime.encode() + b"\r\n\r\n" +
            content + b"\r\n"
            b"--" + boundary + b"--\r\n"
        )
        url = BASE + path
        rq = urllib.request.Request(
            url, data=body,
            headers={
                "Content-Type": f"multipart/form-data; boundary={boundary.decode()}",
                "Content-Length": str(len(body)),
                "Cookie": self.cookie,
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(rq, timeout=5) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def test_upload_text(self):
        sc, d = self._multipart_upload(
            f"/api/notebooks/{self.nb_id}/imports",
            "notes.txt", b"hello world", "text/plain"
        )
        self.assertEqual(sc, 200)
        self.assertTrue(d["ok"])
        self.assertEqual(len(d["saved"]), 1)
        self.assertEqual(d["saved"][0]["filename"], "notes.txt")

    def test_upload_rejected_extension(self):
        sc, d = self._multipart_upload(
            f"/api/notebooks/{self.nb_id}/imports",
            "evil.exe", b"\x00\x01\x02", "application/octet-stream"
        )
        self.assertEqual(sc, 200)
        self.assertEqual(len(d.get("saved", [])), 0)
        self.assertTrue(len(d.get("errors", [])) > 0)

    def test_download_roundtrip(self):
        content = b"draft content xyz"
        sc, d = self._multipart_upload(
            f"/api/notebooks/{self.nb_id}/imports",
            "draft.md", content, "text/markdown"
        )
        self.assertEqual(sc, 200)
        fid = d["saved"][0]["id"]
        # download
        url = BASE + f"/api/imports/{fid}/download"
        rq = urllib.request.Request(url, headers={"Cookie": self.cookie})
        with urllib.request.urlopen(rq, timeout=5) as r:
            self.assertEqual(r.read(), content)

    def test_portrait_survives_text_autosave_and_has_no_stale_cache(self):
        import secrets
        import base64
        cid = "c" + secrets.token_hex(8)
        character = {"id": cid, "name": "Mira", "description": "Original"}
        self.assertEqual(req("POST", f"/api/notebooks/{self.nb_id}", {"characters": [character]}, self.cookie)[0], 200)
        png = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAusB9Y9Zl1sAAAAASUVORK5CYII=")
        status, _ = self._multipart_upload(f"/api/characters/{cid}/portrait", "portrait.png", png, "image/png")
        self.assertEqual(status, 200)
        req("POST", f"/api/notebooks/{self.nb_id}", {"characters": [character], "body": "New chapter"}, self.cookie)
        rq = urllib.request.Request(BASE + f"/api/characters/{cid}/portrait", headers={"Cookie": self.cookie})
        with urllib.request.urlopen(rq, timeout=5) as response:
            self.assertEqual(response.read(), png)
            self.assertEqual(response.headers["Cache-Control"], "no-store")

    def test_fake_portrait_is_rejected_without_overwriting_data(self):
        import secrets
        cid = "c" + secrets.token_hex(8)
        req("POST", f"/api/notebooks/{self.nb_id}", {"characters": [{"id": cid, "name": "Mira"}]}, self.cookie)
        status, _ = self._multipart_upload(f"/api/characters/{cid}/portrait", "fake.png", b"not an image", "image/png")
        self.assertEqual(status, 400)


class TestAiStatus(unittest.TestCase):
    """Mock transport test — no live API calls."""

    def test_status_unconfigured(self):
        import server as s
        orig = s._OPENAI_KEY
        s._OPENAI_KEY = ""
        sc, d = req("GET", "/api/ai/status")
        self.assertEqual(sc, 200)
        self.assertFalse(d["configured"])
        s._OPENAI_KEY = orig

    def test_chat_unconfigured_returns_503(self):
        import server as s
        import secrets
        u = "ai" + secrets.token_hex(4)
        cookie = get_real_cookie(u, "pass000")
        orig = s._OPENAI_KEY
        s._OPENAI_KEY = ""
        sc, d = req("POST", "/api/ai/chat",
                    {"message": "hello", "notebook_id": "", "context": {}},
                    cookie=cookie)
        self.assertEqual(sc, 503)
        self.assertFalse(d["ok"])
        s._OPENAI_KEY = orig

    def test_image_unconfigured_returns_503(self):
        import server as s
        import secrets
        u = "aig" + secrets.token_hex(4)
        cookie = get_real_cookie(u, "pass001")
        orig = s._OPENAI_KEY
        s._OPENAI_KEY = ""
        sc, d = req("POST", "/api/ai/image",
                    {"prompt": "a portrait", "notebook_id": ""},
                    cookie=cookie)
        self.assertEqual(sc, 503)
        s._OPENAI_KEY = orig

    def test_mock_openai_transport(self):
        """
        Verifies the _openai_post contract with a mock server.
        No real key is used; the mock returns a canned response.
        """
        import server as s
        import http.server as hs
        import threading, json

        canned = {"choices": [{"message": {"content": "Mock reply"}}]}

        class MockHandler(hs.BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def do_POST(self):
                # Consume the request before closing, avoiding a TCP reset on Windows.
                self.rfile.read(int(self.headers.get('Content-Length', '0')))
                body = json.dumps(canned).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        mock_srv = hs.HTTPServer(("127.0.0.1", 0), MockHandler)
        mock_port = mock_srv.server_address[1]
        t = threading.Thread(target=mock_srv.handle_request, daemon=True)
        t.start()

        orig_url = s._OPENAI_CHAT_URL
        orig_key = s._OPENAI_KEY
        s._OPENAI_CHAT_URL = f"http://127.0.0.1:{mock_port}/v1/chat/completions"
        s._OPENAI_KEY = "sk-test-mock"

        try:
            reply = s.ai_chat("system", "user message")
            self.assertEqual(reply, "Mock reply")
        finally:
            s._OPENAI_CHAT_URL = orig_url
            s._OPENAI_KEY = orig_key
            mock_srv.server_close()

    def test_chat_uses_saved_sources_and_ignores_forged_browser_context(self):
        import secrets
        cookie = get_real_cookie("ground" + secrets.token_hex(4), "pass000")
        _, nb = req("POST", "/api/notebooks", {"title": "Saved Book"}, cookie)
        req("POST", f'/api/notebooks/{nb["id"]}', {
            "synopsis": "Saved synopsis", "body": "Saved chapter text",
            "characters": [{"id": "c" + secrets.token_hex(8), "name": "Mira", "description": "Saved character"}],
        }, cookie)
        with patch.object(srv, "_OPENAI_KEY", "test-only"), patch.object(srv, "ai_chat", return_value="Suggestion") as chat:
            status, result = req("POST", "/api/ai/chat", {"message": "Check this story", "notebook_id": nb["id"],
                "context": {"synopsis": "FORGED CLIENT CONTEXT"}}, cookie)
        self.assertEqual(status, 200)
        prompt = chat.call_args.args[0]
        self.assertIn("Saved chapter text", prompt)
        self.assertIn("Saved character", prompt)
        self.assertNotIn("FORGED CLIENT CONTEXT", prompt)
        self.assertEqual(result["context_sent"]["notebook_id"], nb["id"])
        _, loaded = req("GET", f'/api/notebooks/{nb["id"]}', cookie=cookie)
        self.assertEqual(loaded["notebook"]["body"], "Saved chapter text")

    def test_chat_denies_other_account_without_calling_provider(self):
        import secrets
        owner = get_real_cookie("owner" + secrets.token_hex(4), "pass000")
        other = get_real_cookie("other" + secrets.token_hex(4), "pass000")
        _, nb = req("POST", "/api/notebooks", {"title": "Private"}, owner)
        with patch.object(srv, "_OPENAI_KEY", "test-only"), patch.object(srv, "ai_chat") as chat:
            status, _ = req("POST", "/api/ai/chat", {"message": "Read it", "notebook_id": nb["id"]}, other)
        self.assertEqual(status, 403)
        chat.assert_not_called()

    def test_chat_rejects_unsupported_if_without_reading_origin(self):
        import secrets
        cookie = get_real_cookie("line" + secrets.token_hex(4), "pass000")
        with patch.object(srv, "_OPENAI_KEY", "test-only"), patch.object(srv, "ai_chat") as chat:
            status, _ = req("POST", "/api/ai/chat", {"message": "Read IF", "notebook_id": "test", "worldline_id": "if-test"}, cookie)
        self.assertEqual(status, 400)
        chat.assert_not_called()


class TestWorldlines(unittest.TestCase):
    """Independent IF isolation and authorization tests."""

    def setUp(self):
        import secrets as _s
        self.user = "wl" + _s.token_hex(4)
        self.other = "wo" + _s.token_hex(4)
        self.cookie = get_real_cookie(self.user, "pass-wl-01")
        self.other_cookie = get_real_cookie(self.other, "pass-wl-02")
        sc, d = req("POST", "/api/notebooks", {"title": "IF Test NB"}, cookie=self.cookie)
        self.assertEqual(sc, 200)
        self.nb_id = d["id"]

    def _r(self, method, path, body=None, cookie=None):
        return req(method, path, body, cookie=cookie or self.cookie)

    def _get_worldlines(self):
        sc, d = self._r("GET", f"/api/notebooks/{self.nb_id}/worldlines")
        self.assertEqual(sc, 200, d)
        return d["worldlines"]

    def _get_wl(self, wl_id):
        sc, d = self._r("GET", f"/api/notebooks/{self.nb_id}/worldlines/{wl_id}")
        self.assertEqual(sc, 200, d)
        return d

    def test_origin_worldline_created_with_notebook(self):
        wls = self._get_worldlines()
        self.assertEqual(len(wls), 1)
        self.assertEqual(wls[0]["is_origin"], 1)
        self.assertEqual(wls[0]["entry_point"], "origin")

    def test_migration_idempotent_no_duplicate_origin(self):
        """Running init_db / migrate_worldlines a second time must not create a second origin."""
        import journal_core
        with srv.get_db() as conn:
            journal_core.migrate_worldlines(conn)
        wls = self._get_worldlines()
        origins = [w for w in wls if w["is_origin"]]
        self.assertEqual(len(origins), 1)

    def test_create_if_switch_world(self):
        wls = self._get_worldlines()
        origin_id = wls[0]["id"]
        # Seed origin with a character
        self._r("POST", f"/api/notebooks/{self.nb_id}",
                {"characters": [{"id": "c" + "a"*16, "name": "Aria", "description": "Blue eyes"}]})
        sc, d = self._r("POST", f"/api/notebooks/{self.nb_id}/worldlines", {
            "entry_point": "switch_world",
            "source_worldline_id": origin_id,
            "name": "Modern AU",
            "inherit_character_ids": ["c" + "a"*16],
            "inherit_worldview_ids": [],
        })
        self.assertEqual(sc, 200, d)
        new_id = d["id"]
        self.assertEqual(d["name"], "Modern AU")
        self.assertEqual(d["entry_point"], "switch_world")
        # Verify it appears in list
        wls2 = self._get_worldlines()
        self.assertEqual(len(wls2), 2)
        self.assertTrue(any(w["id"] == new_id for w in wls2))

    def test_if_snapshot_isolation_source_edit_not_propagated(self):
        """Edit origin character after IF creation; IF's copy must stay unchanged."""
        wls = self._get_worldlines()
        origin_id = wls[0]["id"]
        self._r("POST", f"/api/notebooks/{self.nb_id}",
                {"characters": [{"id": "c" + "b"*16, "name": "Bea", "description": "Original desc"}]})
        sc, d = self._r("POST", f"/api/notebooks/{self.nb_id}/worldlines", {
            "entry_point": "switch_world",
            "source_worldline_id": origin_id,
            "name": "Alt",
            "inherit_character_ids": ["c" + "b"*16],
            "inherit_worldview_ids": [],
        })
        self.assertEqual(sc, 200, d)
        if_id = d["id"]
        # Edit origin character
        self._r("POST", f"/api/notebooks/{self.nb_id}",
                {"characters": [{"id": "c" + "b"*16, "name": "Bea", "description": "Changed in origin"}]})
        # Read IF — should still have original snapshot
        wl_data = self._get_wl(if_id)
        snap = wl_data["snapshot"]
        self.assertTrue(any(c["description"] == "Original desc" for c in snap["characters"]))
        self.assertFalse(any(c["description"] == "Changed in origin" for c in snap["characters"]))

    def test_two_ifs_do_not_affect_each_other(self):
        """Edit a character on IF-A; IF-B must be unaffected."""
        wls = self._get_worldlines()
        origin_id = wls[0]["id"]
        self._r("POST", f"/api/notebooks/{self.nb_id}",
                {"characters": [{"id": "c" + "c"*16, "name": "Chen", "description": "Shared"}]})
        _, da = self._r("POST", f"/api/notebooks/{self.nb_id}/worldlines", {
            "entry_point": "switch_world", "source_worldline_id": origin_id,
            "name": "IF-A", "inherit_character_ids": ["c" + "c"*16], "inherit_worldview_ids": [],
        })
        _, db = self._r("POST", f"/api/notebooks/{self.nb_id}/worldlines", {
            "entry_point": "switch_world", "source_worldline_id": origin_id,
            "name": "IF-B", "inherit_character_ids": ["c" + "c"*16], "inherit_worldview_ids": [],
        })
        # Save to IF-A
        sc, _ = self._r("POST", f"/api/notebooks/{self.nb_id}/worldlines/{da['id']}", {
            "characters": [{"id": c["id"], "name": c["name"], "description": "Changed only in IF-A"}
                           for c in self._get_wl(da["id"])["snapshot"]["characters"]],
        })
        self.assertEqual(sc, 200)
        # IF-B should still have "Shared"
        b_snap = self._get_wl(db["id"])["snapshot"]
        self.assertTrue(any(c["description"] == "Shared" for c in b_snap["characters"]))

    def test_preview_shows_plan_and_writes_nothing(self):
        """The confirmation page is built from a server preview; previewing (then cancelling) creates no rows."""
        origin_id = self._get_worldlines()[0]["id"]
        self._r("POST", f"/api/notebooks/{self.nb_id}",
                {"characters": [{"id": "c" + "e"*16, "name": "Eve", "description": "Origin"}]})
        with srv.get_db() as conn:
            counts = {t: conn.execute(f"SELECT COUNT(*) FROM {t} WHERE notebook_id=?", (self.nb_id,)).fetchone()[0]
                      for t in ("worldlines", "wl_characters", "wl_worlds", "wl_body", "wl_nodes", "wl_asset_links")}
        sc, d = self._r("POST", f"/api/notebooks/{self.nb_id}/worldlines",
                        {"preview": True, "entry_point": "switch_world", "source_worldline_id": origin_id})
        self.assertEqual(sc, 200, d)
        plan = d["preview"]
        self.assertEqual(plan["source"]["id"], origin_id)
        self.assertEqual([c["title"] for c in plan["inherit"]["characters"]], ["Eve"])
        self.assertIn("Story text", plan["redevelop"])
        self.assertNotIn("_snapshot", plan)
        with srv.get_db() as conn:
            after = {t: conn.execute(f"SELECT COUNT(*) FROM {t} WHERE notebook_id=?", (self.nb_id,)).fetchone()[0]
                     for t in counts}
        self.assertEqual(after, counts)

    def test_cross_account_worldline_read_rejected(self):
        wls = self._get_worldlines()
        origin_id = wls[0]["id"]
        # Other user tries to read this worldline
        sc, d = req("GET", f"/api/notebooks/{self.nb_id}/worldlines/{origin_id}",
                    cookie=self.other_cookie)
        self.assertIn(sc, (403, 404))

    def test_cross_account_worldline_write_rejected(self):
        wls = self._get_worldlines()
        origin_id = wls[0]["id"]
        sc, d = req("POST", f"/api/notebooks/{self.nb_id}/worldlines/{origin_id}",
                    {"synopsis": "Injected"}, cookie=self.other_cookie)
        self.assertIn(sc, (403, 404))

    def test_cross_account_if_creation_rejected(self):
        wls = self._get_worldlines()
        origin_id = wls[0]["id"]
        sc, d = req("POST", f"/api/notebooks/{self.nb_id}/worldlines", {
            "entry_point": "switch_world", "source_worldline_id": origin_id,
            "name": "Stolen IF", "inherit_character_ids": [], "inherit_worldview_ids": [],
        }, cookie=self.other_cookie)
        self.assertIn(sc, (403, 404))

    def test_cannot_delete_origin_worldline(self):
        wls = self._get_worldlines()
        origin_id = wls[0]["id"]
        sc, d = self._r("POST", f"/api/notebooks/{self.nb_id}/worldlines/{origin_id}/delete")
        self.assertEqual(sc, 400, d)
        # Still exists
        self.assertEqual(len(self._get_worldlines()), 1)

    def test_delete_if_removes_only_that_line(self):
        wls = self._get_worldlines()
        origin_id = wls[0]["id"]
        _, d = self._r("POST", f"/api/notebooks/{self.nb_id}/worldlines", {
            "entry_point": "change_decision", "source_worldline_id": origin_id,
            "name": "Decision IF", "inherit_character_ids": [], "inherit_worldview_ids": [],
        })
        if_id = d["id"]
        sc, _ = self._r("POST", f"/api/notebooks/{self.nb_id}/worldlines/{if_id}/delete")
        self.assertEqual(sc, 200)
        wls2 = self._get_worldlines()
        self.assertEqual(len(wls2), 1)
        self.assertEqual(wls2[0]["is_origin"], 1)

    def test_if_body_save_does_not_affect_origin(self):
        wls = self._get_worldlines()
        origin_id = wls[0]["id"]
        # Set origin body
        self._r("POST", f"/api/notebooks/{self.nb_id}", {"body": "Origin story", "synopsis": "Origin synopsis"})
        _, d = self._r("POST", f"/api/notebooks/{self.nb_id}/worldlines", {
            "entry_point": "change_decision", "source_worldline_id": origin_id,
            "name": "Alt Decision", "inherit_character_ids": [], "inherit_worldview_ids": [],
        })
        if_id = d["id"]
        # Write different body/synopsis to IF
        self._r("POST", f"/api/notebooks/{self.nb_id}/worldlines/{if_id}",
                {"body": "IF story", "synopsis": "IF synopsis"})
        # Origin notebook must still have original
        sc, nb_data = self._r("GET", f"/api/notebooks/{self.nb_id}")
        self.assertEqual(sc, 200)
        self.assertEqual(nb_data["notebook"]["body"], "Origin story")
        self.assertEqual(nb_data["notebook"]["synopsis"], "Origin synopsis")
        # IF must have IF values
        if_data = self._get_wl(if_id)
        self.assertEqual(if_data["snapshot"]["body"], "IF story")
        self.assertEqual(if_data["snapshot"]["synopsis"], "IF synopsis")

    def test_cross_worldline_source_id_attack_rejected(self):
        """Create a second notebook for another user and try to use its worldline as source."""
        sc2, d2 = req("POST", "/api/notebooks", {"title": "Other NB"}, cookie=self.other_cookie)
        self.assertEqual(sc2, 200)
        other_nb_id = d2["id"]
        sc3, d3 = req("GET", f"/api/notebooks/{other_nb_id}/worldlines", cookie=self.other_cookie)
        other_wl_id = d3["worldlines"][0]["id"]
        # Try to create an IF in self's notebook using the other user's worldline as source
        sc, d = self._r("POST", f"/api/notebooks/{self.nb_id}/worldlines", {
            "entry_point": "switch_world",
            "source_worldline_id": other_wl_id,  # belongs to other_nb_id, not self.nb_id
            "name": "Attack IF",
            "inherit_character_ids": [],
            "inherit_worldview_ids": [],
        })
        self.assertIn(sc, (400, 403, 404), d)

    def test_worldline_read_scoped_to_its_own_data(self):
        """Read from two IFs; each returns only its own characters."""
        wls = self._get_worldlines()
        origin_id = wls[0]["id"]
        self._r("POST", f"/api/notebooks/{self.nb_id}",
                {"characters": [{"id": "c" + "d"*16, "name": "Dana", "description": "Origin"}]})
        _, da = self._r("POST", f"/api/notebooks/{self.nb_id}/worldlines", {
            "entry_point": "switch_world", "source_worldline_id": origin_id,
            "name": "Line-A", "inherit_character_ids": ["c" + "d"*16], "inherit_worldview_ids": [],
        })
        _, db = self._r("POST", f"/api/notebooks/{self.nb_id}/worldlines", {
            "entry_point": "switch_world", "source_worldline_id": origin_id,
            "name": "Line-B", "inherit_character_ids": [], "inherit_worldview_ids": [],
        })
        snap_a = self._get_wl(da["id"])["snapshot"]
        snap_b = self._get_wl(db["id"])["snapshot"]
        # Line-A has the character, Line-B does not
        self.assertEqual(len(snap_a["characters"]), 1)
        self.assertEqual(len(snap_b["characters"]), 0)

    def test_notebook_response_includes_worldlines(self):
        sc, d = self._r("GET", f"/api/notebooks/{self.nb_id}")
        self.assertEqual(sc, 200)
        self.assertIn("worldlines", d["notebook"])
        self.assertGreaterEqual(len(d["notebook"]["worldlines"]), 1)


# ── Cleanup ──────────────────────────────────────────────────────────────
def teardown():
    _server_inst.shutdown()
    _server_inst.server_close()
    try:
        os.unlink(_tmp_db.name)
    except Exception:
        pass


if __name__ == "__main__":
    try:
        result = unittest.main(exit=False, verbosity=2)
        passed = result.result.wasSuccessful()
    finally:
        teardown()
    sys.exit(0 if passed else 1)
