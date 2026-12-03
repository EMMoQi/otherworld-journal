# Design Document: Independent IF

## Current design (2026-12-03, supersedes the table and endpoint sections below)

The earlier sections describe `worldline_characters` / `worldline_body` for every line, including a
backfilled origin copy. That created two unsynchronised origin stores and is replaced by:

- **Origin keeps one canonical store**: `notebooks.synopsis/body`, `characters`, `worlds`,
  `journal_nodes`, `journal_asset_meta`, and every `imports` row not listed in `wl_import_owner`.
- **Each IF owns** `wl_body`, `wl_characters`, `wl_worlds`, `wl_nodes`, `wl_drafts`, `wl_positions`,
  and `wl_asset_links` (per-line file metadata over shared import bytes).
- **Files**: an IF upload is recorded in `wl_import_owner`. Removing a file from a line deletes the
  bytes only when no other line references them; otherwise ownership moves to a remaining user.
- **Journal rows** (`journal_tasks/proposals/batches/messages/images`) carry `worldline_id`. NULL,
  `origin` and the origin ID mean origin; IF rows match exactly. Tasks, proposals and batches act on
  their stored line, so a late result or a later UI switch cannot retarget them.
- **Creation** is preview-then-confirm on the server (`POST /worldlines {preview:true}`, then the same
  body plus `name` and `expected_source_version`). The snapshot is the source's current saved state;
  no earlier version is claimed. Source text can only be kept as a labelled reference scene.
  Provenance is recorded in `wl_inheritance`.
- **Saves**: origin uses `POST /api/notebooks/<id>`; an IF uses `POST /api/notebooks/<id>/worldlines/<wl>`
  with title and modules in one validated transaction.
- **Frontend**: each line switch creates a new `currentNb` object, so existing identity checks drop
  late replies from the previous line. Journal requests carry the line captured when the request (or
  its debounce) was created.
- **File downloads** (`GET /api/imports/<id>/download`): with `?worldline_id=` the file must be in
  `line_import_ids` of that line (409 otherwise; 403 for a line of another notebook). Without it, the
  old account-only check stays for older links. Rendered links use `importDownloadUrl`, which adds the
  open line.
- **Compare** (`GET /api/notebooks/<id>/worldlines/compare?source_worldline_id=&target_worldline_id=`):
  read-only. Records are paired by `record_root` (follow `wl_inheritance` to the oldest ancestor, so
  siblings match through the record they both inherited), then by identical normalised name. Each
  item is same / different / only_in_source / only_in_target with differing fields; texts are clipped
  to 4000 characters for display. Both line versions are returned.
- **Borrow** (`POST /api/notebooks/<id>/worldlines/borrow`): body names both lines, the items
  (`kind`, `source_id`, optional `target_id` / `as_new` / `fields`) and the versions seen in the
  comparison. Matched records become `update` changes; unmatched records become `create_character`,
  `create_world` or `create_node`; synopsis/body become `update`. Scene refs are remapped to target
  records; refs to records created in the same proposal add a dependency; refs with no counterpart are
  dropped and listed in `unresolved`. Each change carries `borrowed_from`; the proposal carries
  `_borrow` (both lines, names, versions, items). It is validated with `validate_proposal` against the
  target and stored as one pending proposal on the target line, so approval, partial-selection
  dependencies, wrong-line refusal and undo use the existing path. Portraits and files are not
  copied. Follow-up requests on a borrowed proposal are not offered (they need an original review
  task); the author compares again instead.

## Overview

The Independent IF feature adds worldline branching to Otherworld Journal. Each notebook holds one
origin worldline and zero or more IF worldlines. Every worldline is a fully isolated container: its
own characters, worldview entries, synopsis, body text, and import attributions. Creating an IF
takes a one-time snapshot of the source worldline. Subsequent edits on either side do not affect the
other.

The implementation is entirely additive. No existing table, column, or API endpoint is removed or
renamed. The existing `characters`, `worlds`, `imports`, and `notebooks` tables and their API
endpoints remain operative. Per-line data for new and migrated notebooks flows through four new
tables (`worldlines`, `worldline_characters`, `worldline_worlds`, `worldline_body`) plus a
lightweight attribution table (`worldline_imports`).

---

## Architecture

```
┌─────────────────────────────────────────────────────┐
│  index.html (vanilla JS SPA)                        │
│  ┌────────────────┐  ┌──────────────────────────┐   │
│  │ Worldline Bar  │  │ Confirmation Page (inline)│   │
│  │ currentWl      │  │ (no DB write until confirm│   │
│  └────────────────┘  └──────────────────────────┘   │
│        │ switchWorldline()   │ confirmCreateIF()     │
└────────│────────────────────│─────────────────────-─┘
         │ HTTP               │ HTTP
┌────────▼────────────────────▼──────────────────────┐
│  server.py (Python stdlib HTTPServer)               │
│  do_GET / do_POST  route dispatch (re.match)        │
│  ┌──────────────────────────────────────────────┐   │
│  │  Worldline handlers  (_api_worldlines_*)     │   │
│  │  Auth chain: session → notebook → worldline  │   │
│  └──────────────────────────────────────────────┘   │
│        │ get_db() / _db_lock                        │
└────────│───────────────────────────────────────────┘
         │
┌────────▼───────────────────────────────────────────┐
│  SQLite (data.db, WAL mode, FK ON)                  │
│  Existing: notebooks, characters, worlds, imports   │
│  New:      worldlines, worldline_characters,        │
│            worldline_worlds, worldline_body,        │
│            worldline_imports                        │
└────────────────────────────────────────────────────┘
```

**Key architectural decisions:**

- **Assumption A-3 (from requirements)**: The existing `characters` table rows continue to serve as
  origin-worldline character data. All IF characters and all characters created post-migration live
  in `worldline_characters`. This keeps existing `/api/notebooks/<nb_id>` save and load endpoints
  unchanged.
- **Assumption A-2**: During `init_db()`, each `notebooks` row that has no `worldlines` row gets an
  origin worldline backfilled, with `notebooks.synopsis` and `notebooks.body` copied to
  `worldline_body`.
- **Assumption A-1**: `worldline_imports` stores attribution metadata only; the binary data remains
  in `imports`. No BLOB duplication.

---

## Components and Interfaces

### Backend components

| Component | Location | Responsibility |
|---|---|---|
| `init_db()` | `server.py` | Creates new tables and backfills origin worldlines for existing notebooks |
| `Handler._api_worldlines_list` | `server.py` | `GET /api/notebooks/<nb_id>/worldlines` |
| `Handler._api_worldline_get` | `server.py` | `GET /api/notebooks/<nb_id>/worldlines/<wl_id>` |
| `Handler._api_worldline_create` | `server.py` | `POST /api/notebooks/<nb_id>/worldlines` |
| `Handler._api_worldline_save` | `server.py` | `POST /api/notebooks/<nb_id>/worldlines/<wl_id>` |
| `Handler._api_worldline_delete` | `server.py` | `POST /api/notebooks/<nb_id>/worldlines/<wl_id>/delete` |
| `Handler._api_wl_portrait_upload` | `server.py` | `POST /api/worldline-characters/<wc_id>/portrait` |
| `Handler._api_wl_portrait_get` | `server.py` | `GET /api/worldline-characters/<wc_id>/portrait` |
| `Handler._require_worldline` | `server.py` | Shared auth chain: session → notebook → worldline |

### Frontend components

| Component | Location | Responsibility |
|---|---|---|
| Worldline bar | `index.html` `#wl-bar` | Shows current worldline name, switch dropdown, "+ IF" button |
| Worldline selector dropdown | `index.html` `#wl-selector` | Lists all worldlines; click triggers `switchWorldline()` |
| Confirmation panel | `index.html` `#if-confirm-panel` | Inline panel for IF creation review and confirm/cancel |
| `switchWorldline(targetWlId)` | `index.html` JS | Flushes pending save, then loads and activates target worldline |
| `flushSave()` | `index.html` JS | Modified to POST to worldline endpoint for per-line data |
| `renderNbForWorldline()` | `index.html` JS | Populates editor fields from `currentWl` |
| `openCreateIFModal(entryPoint)` | `index.html` JS | Populates confirmation panel from `currentWl`, shows it |
| `confirmCreateIF()` | `index.html` JS | POSTs creation request, switches to new worldline |
| `cancelCreateIF()` | `index.html` JS | Hides confirmation panel, no API call |
| `loadWorldlines()` | `index.html` JS | GETs worldline list, updates `worldlines` array and selector |

### Interfaces between components

- The confirmation panel reads character and worldview data exclusively from `currentWl` (already
  loaded in memory). It does not make a separate API call to fetch source data.
- `flushSave()` reads `currentWl.id` at call time (captured in a local variable) so a concurrent
  worldline switch cannot corrupt the in-flight save payload.
- `_require_worldline()` is a pure helper returning `(uid, nb_row, wl_row)` or `None`. Every
  worldline handler calls it first and returns immediately on `None`.

---

## Data Models

### `worldlines` table

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | TEXT | PRIMARY KEY | `gen_id("wl")` hex ID |
| `notebook_id` | TEXT | NOT NULL, FK → notebooks | |
| `name` | TEXT | NOT NULL DEFAULT '' | Author-supplied name |
| `entry_point` | TEXT | NOT NULL DEFAULT 'origin', CHECK IN ('origin','switch_world','change_decision') | |
| `source_worldline_id` | TEXT | DEFAULT NULL | NULL for origin worldlines |
| `is_origin` | INTEGER | NOT NULL DEFAULT 0 | 1 for exactly one row per notebook |
| `created_at` | TEXT | NOT NULL | ISO 8601 UTC |

Partial unique index `uq_worldlines_origin ON worldlines(notebook_id) WHERE is_origin = 1` enforces
the one-origin-per-notebook constraint.

### `worldline_characters` table

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | TEXT | PRIMARY KEY | `gen_id("wc")` |
| `worldline_id` | TEXT | NOT NULL, FK → worldlines ON DELETE CASCADE | |
| `notebook_id` | TEXT | NOT NULL, FK → notebooks ON DELETE CASCADE | Denormalized for query convenience |
| `name` | TEXT | NOT NULL DEFAULT '' | |
| `description` | TEXT | NOT NULL DEFAULT '' | |
| `portrait` | BLOB | DEFAULT NULL | Binary image data |
| `portrait_mime` | TEXT | DEFAULT NULL | MIME type string |
| `sort_order` | INTEGER | NOT NULL DEFAULT 0 | Display order |

### `worldline_worlds` table

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | TEXT | PRIMARY KEY | `gen_id("ww")` |
| `worldline_id` | TEXT | NOT NULL, FK → worldlines ON DELETE CASCADE | |
| `notebook_id` | TEXT | NOT NULL, FK → notebooks ON DELETE CASCADE | |
| `name` | TEXT | NOT NULL DEFAULT '' | |
| `description` | TEXT | NOT NULL DEFAULT '' | |
| `sort_order` | INTEGER | NOT NULL DEFAULT 0 | |

### `worldline_body` table

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `worldline_id` | TEXT | PRIMARY KEY, FK → worldlines ON DELETE CASCADE | One row per worldline |
| `notebook_id` | TEXT | NOT NULL, FK → notebooks ON DELETE CASCADE | |
| `synopsis` | TEXT | NOT NULL DEFAULT '' | |
| `body` | TEXT | NOT NULL DEFAULT '' | |
| `updated_at` | TEXT | NOT NULL DEFAULT '' | ISO 8601 UTC |

### `worldline_imports` table

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | TEXT | PRIMARY KEY | `gen_id("wi")` |
| `worldline_id` | TEXT | NOT NULL, FK → worldlines ON DELETE CASCADE | |
| `notebook_id` | TEXT | NOT NULL, FK → notebooks ON DELETE CASCADE | |
| `import_id` | TEXT | NOT NULL, FK → imports ON DELETE CASCADE | References binary in `imports` table |
| `attribution` | TEXT | NOT NULL DEFAULT '' | Author note about this asset's role in this line |

Binary data is **not** duplicated. `worldline_imports` is a lightweight attribution join: multiple
worldlines can reference the same `imports` row.

### Frontend state

| Variable | Type | Description |
|---|---|---|
| `currentWl` | object \| null | Full worldline detail: `{ id, name, entry_point, is_origin, synopsis, body, characters[], worlds[], imports[] }` |
| `worldlines` | array | Summary list from `GET .../worldlines`: `[{ id, name, entry_point, is_origin }]` |
| `pendingSwitch` | object \| null | `{ targetWlId }` when a switch is queued behind a pending save; `null` otherwise |

---

## 1. Database Schema (complete DDL)

### 1.1 New tables

```sql
CREATE TABLE IF NOT EXISTS worldlines (
    id                  TEXT    PRIMARY KEY,
    notebook_id         TEXT    NOT NULL REFERENCES notebooks(id) ON DELETE CASCADE,
    name                TEXT    NOT NULL DEFAULT '',
    entry_point         TEXT    NOT NULL DEFAULT 'origin'
                                CHECK(entry_point IN ('origin','switch_world','change_decision')),
    source_worldline_id TEXT    DEFAULT NULL,
    is_origin           INTEGER NOT NULL DEFAULT 0,
    created_at          TEXT    NOT NULL,
    UNIQUE(notebook_id, is_origin) -- partial uniqueness enforced by application for is_origin=1
);

CREATE TABLE IF NOT EXISTS worldline_characters (
    id            TEXT    PRIMARY KEY,
    worldline_id  TEXT    NOT NULL REFERENCES worldlines(id) ON DELETE CASCADE,
    notebook_id   TEXT    NOT NULL REFERENCES notebooks(id) ON DELETE CASCADE,
    name          TEXT    NOT NULL DEFAULT '',
    description   TEXT    NOT NULL DEFAULT '',
    portrait      BLOB    DEFAULT NULL,
    portrait_mime TEXT    DEFAULT NULL,
    sort_order    INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS worldline_worlds (
    id            TEXT    PRIMARY KEY,
    worldline_id  TEXT    NOT NULL REFERENCES worldlines(id) ON DELETE CASCADE,
    notebook_id   TEXT    NOT NULL REFERENCES notebooks(id) ON DELETE CASCADE,
    name          TEXT    NOT NULL DEFAULT '',
    description   TEXT    NOT NULL DEFAULT '',
    sort_order    INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS worldline_body (
    worldline_id  TEXT    PRIMARY KEY REFERENCES worldlines(id) ON DELETE CASCADE,
    notebook_id   TEXT    NOT NULL REFERENCES notebooks(id) ON DELETE CASCADE,
    synopsis      TEXT    NOT NULL DEFAULT '',
    body          TEXT    NOT NULL DEFAULT '',
    updated_at    TEXT    NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS worldline_imports (
    id               TEXT    PRIMARY KEY,
    worldline_id     TEXT    NOT NULL REFERENCES worldlines(id) ON DELETE CASCADE,
    notebook_id      TEXT    NOT NULL REFERENCES notebooks(id) ON DELETE CASCADE,
    import_id        TEXT    NOT NULL REFERENCES imports(id) ON DELETE CASCADE,
    attribution      TEXT    NOT NULL DEFAULT ''
);
```

**Notes on `UNIQUE(notebook_id, is_origin)` enforcement**: SQLite's `UNIQUE` constraint on two
columns makes it impossible to have two rows with the same `(notebook_id, is_origin)` pair, but
this would prevent having more than one IF row per notebook because they all share the same
`notebook_id` with `is_origin = 0`. The constraint is therefore enforced at the application layer:
before inserting an origin worldline, check that none exists. The `UNIQUE` clause above should be
omitted from the actual DDL — the application-layer guard is the enforcement mechanism. The correct
DDL for `worldlines` is:

```sql
CREATE TABLE IF NOT EXISTS worldlines (
    id                  TEXT    PRIMARY KEY,
    notebook_id         TEXT    NOT NULL REFERENCES notebooks(id) ON DELETE CASCADE,
    name                TEXT    NOT NULL DEFAULT '',
    entry_point         TEXT    NOT NULL DEFAULT 'origin'
                                CHECK(entry_point IN ('origin','switch_world','change_decision')),
    source_worldline_id TEXT    DEFAULT NULL,
    is_origin           INTEGER NOT NULL DEFAULT 0,
    created_at          TEXT    NOT NULL
);
```

A unique partial index enforces the one-origin-per-notebook constraint:

```sql
CREATE UNIQUE INDEX IF NOT EXISTS uq_worldlines_origin
    ON worldlines(notebook_id)
    WHERE is_origin = 1;
```

### 1.2 Indexes

```sql
CREATE INDEX IF NOT EXISTS idx_worldlines_notebook
    ON worldlines(notebook_id);

CREATE INDEX IF NOT EXISTS idx_wl_chars_worldline
    ON worldline_characters(worldline_id);

CREATE INDEX IF NOT EXISTS idx_wl_worlds_worldline
    ON worldline_worlds(worldline_id);

CREATE INDEX IF NOT EXISTS idx_wl_imports_worldline
    ON worldline_imports(worldline_id);
```

---

## 2. Migration Steps (in order, inside `init_db()`)

Execute after all existing `CREATE TABLE IF NOT EXISTS` statements. Each step is safe to re-run.

```python
# Step 1: Create new tables
conn.executescript("""
    CREATE TABLE IF NOT EXISTS worldlines ( ... );  -- see §1.1
    CREATE UNIQUE INDEX IF NOT EXISTS uq_worldlines_origin
        ON worldlines(notebook_id) WHERE is_origin = 1;
    CREATE TABLE IF NOT EXISTS worldline_characters ( ... );
    CREATE TABLE IF NOT EXISTS worldline_worlds ( ... );
    CREATE TABLE IF NOT EXISTS worldline_body ( ... );
    CREATE TABLE IF NOT EXISTS worldline_imports ( ... );
    CREATE INDEX IF NOT EXISTS idx_worldlines_notebook ON worldlines(notebook_id);
    CREATE INDEX IF NOT EXISTS idx_wl_chars_worldline ON worldline_characters(worldline_id);
    CREATE INDEX IF NOT EXISTS idx_wl_worlds_worldline ON worldline_worlds(worldline_id);
    CREATE INDEX IF NOT EXISTS idx_wl_imports_worldline ON worldline_imports(worldline_id);
""")

# Step 2: Backfill origin worldlines for existing notebooks
# For each notebook that has no worldlines row, create one.
existing_nbs = conn.execute(
    "SELECT id, synopsis, body FROM notebooks "
    "WHERE id NOT IN (SELECT notebook_id FROM worldlines WHERE is_origin=1)"
).fetchall()
ts = now_iso()
for nb in existing_nbs:
    wl_id = gen_id("wl")
    conn.execute(
        "INSERT INTO worldlines (id, notebook_id, name, entry_point, is_origin, created_at) "
        "VALUES (?, ?, 'Origin', 'origin', 1, ?)",
        (wl_id, nb["id"], ts),
    )
    conn.execute(
        "INSERT INTO worldline_body (worldline_id, notebook_id, synopsis, body, updated_at) "
        "VALUES (?, ?, ?, ?, ?)",
        (wl_id, nb["id"], nb["synopsis"] or "", nb["body"] or "", ts),
    )

# Step 3: New notebooks (created after migration) get their origin worldline
# in _api_notebook_create() — see §3.4 below.
```

**What is NOT done:**
- No `DROP TABLE`, `DROP COLUMN`, or `DELETE FROM` on any existing table.
- No reassignment of `notebooks.synopsis`/`notebooks.body` — they remain in place for backward
  compatibility with the existing save endpoint.
- Existing `characters`, `worlds`, and `imports` rows are untouched.

---

## 3. API Endpoints

All new endpoints require an authenticated session. Every handler follows the authorization chain:
session → notebook → worldline (see §4).

### 3.1 List worldlines

```
GET /api/notebooks/<nb_id>/worldlines
```

**Response 200:**
```json
{
  "ok": true,
  "worldlines": [
    {
      "id": "wl1a2b3c4d",
      "name": "Origin",
      "entry_point": "origin",
      "source_worldline_id": null,
      "is_origin": 1,
      "created_at": "2024-01-01T00:00:00+00:00"
    },
    {
      "id": "wl5e6f7a8b",
      "name": "Modern Tokyo IF",
      "entry_point": "switch_world",
      "source_worldline_id": "wl1a2b3c4d",
      "is_origin": 0,
      "created_at": "2024-01-02T00:00:00+00:00"
    }
  ]
}
```

**Errors:** 401 (not signed in), 404 (notebook not found or not owned).

### 3.2 Get worldline data

```
GET /api/notebooks/<nb_id>/worldlines/<wl_id>
```

Returns full per-line data for the editor.

**Response 200:**
```json
{
  "ok": true,
  "worldline": {
    "id": "wl5e6f7a8b",
    "name": "Modern Tokyo IF",
    "entry_point": "switch_world",
    "source_worldline_id": "wl1a2b3c4d",
    "is_origin": 0,
    "created_at": "...",
    "synopsis": "",
    "body": "",
    "characters": [
      {
        "id": "wc1a2b3c",
        "name": "Yuki",
        "description": "A quiet librarian",
        "has_portrait": false,
        "sort_order": 0
      }
    ],
    "worlds": [
      {
        "id": "ww1a2b3c",
        "name": "Contemporary Japan",
        "description": "Modern-day Tokyo setting",
        "sort_order": 0
      }
    ],
    "imports": [
      {
        "id": "wi1a2b3c",
        "import_id": "abc123",
        "filename": "reference.png",
        "mime": "image/png",
        "size": 204800,
        "attribution": "Character concept art",
        "uploaded_at": "..."
      }
    ]
  }
}
```

**Errors:** 401, 403 (worldline not in this notebook), 404 (notebook or worldline not found).

### 3.3 Create IF (new worldline)

```
POST /api/notebooks/<nb_id>/worldlines
```

**Request body:**
```json
{
  "name": "Modern Tokyo IF",
  "entry_point": "switch_world",
  "source_worldline_id": "wl1a2b3c4d",
  "inherit_character_ids": ["wc1a2b3c", "wc2b3c4d"],
  "inherit_worldview_ids": ["ww1a2b3c"]
}
```

- `entry_point`: one of `"switch_world"` or `"change_decision"`.
- `inherit_character_ids`: array of `worldline_characters.id` values from the source worldline to
  copy. The server validates each id belongs to the source worldline.
- `inherit_worldview_ids`: array of `worldline_worlds.id` values from the source worldline to copy.
- For `switch_world`, characters are opt-in (empty array is valid, copies none).
- For `change_decision`, both arrays are opt-in; can include all or any subset.

**Response 200:**
```json
{
  "ok": true,
  "worldline": {
    "id": "wl9f0a1b2c",
    "name": "Modern Tokyo IF",
    "entry_point": "switch_world",
    "source_worldline_id": "wl1a2b3c4d",
    "is_origin": 0,
    "created_at": "..."
  }
}
```

**Errors:** 401, 403 (source worldline not owned or cross-notebook), 404, 400 (invalid `entry_point`
or missing required fields).

**Server-side creation logic:**
```python
# 1. Auth chain (see §4)
# 2. Validate entry_point in ('switch_world', 'change_decision')
# 3. Validate source_worldline_id exists, belongs to nb_id, owned by uid
# 4. Validate each inherit_character_id belongs to source worldline
# 5. Validate each inherit_worldview_id belongs to source worldline
# 6. Within _db_lock, get_db():
wl_id = gen_id("wl")
ts = now_iso()
conn.execute(
    "INSERT INTO worldlines (id, notebook_id, name, entry_point, source_worldline_id, is_origin, created_at) "
    "VALUES (?, ?, ?, ?, ?, 0, ?)",
    (wl_id, nb_id, name, entry_point, source_worldline_id, ts),
)
# Copy selected characters (new IDs, same name/desc/portrait/sort_order)
for src_char_id in inherit_character_ids:
    src = conn.execute(
        "SELECT name, description, portrait, portrait_mime, sort_order "
        "FROM worldline_characters WHERE id=? AND worldline_id=?",
        (src_char_id, source_worldline_id),
    ).fetchone()
    if src:
        conn.execute(
            "INSERT INTO worldline_characters (id, worldline_id, notebook_id, name, description, "
            "portrait, portrait_mime, sort_order) VALUES (?,?,?,?,?,?,?,?)",
            (gen_id("wc"), wl_id, nb_id, src["name"], src["description"],
             src["portrait"], src["portrait_mime"], src["sort_order"]),
        )
# Copy selected worldview entries (new IDs)
for src_wv_id in inherit_worldview_ids:
    src = conn.execute(
        "SELECT name, description, sort_order FROM worldline_worlds "
        "WHERE id=? AND worldline_id=?",
        (src_wv_id, source_worldline_id),
    ).fetchone()
    if src:
        conn.execute(
            "INSERT INTO worldline_worlds (id, worldline_id, notebook_id, name, description, sort_order) "
            "VALUES (?,?,?,?,?,?)",
            (gen_id("ww"), wl_id, nb_id, src["name"], src["description"], src["sort_order"]),
        )
# Always create empty body
conn.execute(
    "INSERT INTO worldline_body (worldline_id, notebook_id, synopsis, body, updated_at) "
    "VALUES (?, ?, '', '', ?)",
    (wl_id, nb_id, ts),
)
# worldline_imports: not copied
```

### 3.4 Save worldline data

```
POST /api/notebooks/<nb_id>/worldlines/<wl_id>
```

Saves characters, worldview entries, synopsis, and body for the specified worldline. Follows the
same pre-transaction validation pattern as `_api_notebook_save`.

**Request body:**
```json
{
  "synopsis": "After the singularity...",
  "body": "Chapter 1...",
  "characters": [
    { "id": "wc1a2b3c", "name": "Yuki", "description": "Updated desc", "sort_order": 0 }
  ],
  "worlds": [
    { "id": "ww1a2b3c", "name": "Contemporary Japan", "description": "Updated desc", "sort_order": 0 }
  ]
}
```

All keys are optional. Only the keys present in the body are updated.

**Response 200:**
```json
{ "ok": true }
```

**Errors:** 401, 403, 404, 400 (invalid data), 409 (ID conflict — ID belongs to different worldline).

**Server-side save logic:**
```python
# Pre-validation (before any write):
# - All character IDs in body["characters"] must belong to this worldline or be new
# - All worldview IDs in body["worlds"] must belong to this worldline or be new
# - Duplicate IDs within the same list are rejected (409)
# - synopsis and body must be strings

# Within _db_lock, get_db():
ts = now_iso()
if "synopsis" in body or "body" in body:
    conn.execute(
        "UPDATE worldline_body SET synopsis=?, body=?, updated_at=? "
        "WHERE worldline_id=?",
        (body.get("synopsis", existing_synopsis),
         body.get("body", existing_body), ts, wl_id),
    )
if "characters" in body:
    incoming_ids = [str(c["id"]) for c in body["characters"] if c.get("id")]
    # Delete rows not in incoming list
    if incoming_ids:
        conn.execute(
            f"DELETE FROM worldline_characters WHERE worldline_id=? "
            f"AND id NOT IN ({','.join('?'*len(incoming_ids))})",
            [wl_id] + incoming_ids,
        )
    else:
        conn.execute("DELETE FROM worldline_characters WHERE worldline_id=?", (wl_id,))
    for i, ch in enumerate(body["characters"]):
        cid = str(ch.get("id") or gen_id("wc"))
        existing = conn.execute(
            "SELECT id FROM worldline_characters WHERE id=? AND worldline_id=?",
            (cid, wl_id),
        ).fetchone()
        if existing:
            conn.execute(
                "UPDATE worldline_characters SET name=?, description=?, sort_order=? "
                "WHERE id=? AND worldline_id=?",
                (str(ch.get("name",""))[:200], str(ch.get("description","")), i, cid, wl_id),
            )
        else:
            conn.execute(
                "INSERT INTO worldline_characters (id, worldline_id, notebook_id, name, description, sort_order) "
                "VALUES (?,?,?,?,?,?)",
                (cid, wl_id, nb_id, str(ch.get("name",""))[:200], str(ch.get("description","")), i),
            )
# Identical pattern for "worlds" / worldline_worlds
```

### 3.5 Delete IF

```
POST /api/notebooks/<nb_id>/worldlines/<wl_id>/delete
```

Deletes a non-origin IF. Cascades to `worldline_characters`, `worldline_worlds`, `worldline_body`,
and `worldline_imports` via FK `ON DELETE CASCADE`.

**Response 200:**
```json
{ "ok": true }
```

**Errors:** 401, 403, 404, 400 (`{"error": "Cannot delete origin worldline"}`).

```python
if wl["is_origin"]:
    send_json(self, 400, {"ok": False, "error": "Cannot delete origin worldline"})
    return
with _db_lock, get_db() as conn:
    conn.execute("DELETE FROM worldlines WHERE id=?", (wl_id,))
```

### 3.6 Notebook create — origin worldline backfill

Extend `_api_notebook_create` to also insert an origin worldline and body row:

```python
nb_id  = gen_id()
wl_id  = gen_id("wl")
ts     = now_iso()
with _db_lock, get_db() as conn:
    conn.execute(
        "INSERT INTO notebooks (id,user_id,title,synopsis,body,created_at,updated_at) "
        "VALUES (?,?,?,?,?,?,?)",
        (nb_id, user["id"], title, "", "", ts, ts),
    )
    conn.execute(
        "INSERT INTO worlds (id,notebook_id,name,description,sort_order,is_origin) "
        "VALUES (?,?,?,?,?,?)",
        (gen_id("w"), nb_id, "Origin World", "", 0, 1),
    )
    conn.execute(
        "INSERT INTO worldlines (id,notebook_id,name,entry_point,is_origin,created_at) "
        "VALUES (?,?,?,?,1,?)",
        (wl_id, nb_id, "Origin", "origin", ts),
    )
    conn.execute(
        "INSERT INTO worldline_body (worldline_id,notebook_id,synopsis,body,updated_at) "
        "VALUES (?,?,?,?,?)",
        (wl_id, nb_id, "", "", ts),
    )
```

### 3.7 Route registration

Add to `do_GET`:
```python
m = re.match(r"^/api/notebooks/([a-f0-9]+)/worldlines$", path)
if m: self._api_worldlines_list(m.group(1)); return

m = re.match(r"^/api/notebooks/([a-f0-9]+)/worldlines/([a-f0-9]+)$", path)
if m: self._api_worldline_get(m.group(1), m.group(2)); return
```

Add to `do_POST`:
```python
m = re.match(r"^/api/notebooks/([a-f0-9]+)/worldlines$", path)
if m: self._api_worldline_create(m.group(1)); return

m = re.match(r"^/api/notebooks/([a-f0-9]+)/worldlines/([a-f0-9]+)$", path)
if m: self._api_worldline_save(m.group(1), m.group(2)); return

m = re.match(r"^/api/notebooks/([a-f0-9]+)/worldlines/([a-f0-9]+)/delete$", path)
if m: self._api_worldline_delete(m.group(1), m.group(2)); return
```

---

## 4. Authorization Check Sequence

Every worldline handler executes this exact chain before any read or write:

```python
def _require_worldline(self, nb_id, wl_id):
    """
    Returns (uid, nb_row, wl_row) or sends the appropriate error and returns None.
    Caller checks: if result is None, return immediately.
    """
    _, user = self._current_user()
    if not user:
        send_json(self, 401, {"ok": False, "error": "Not signed in"})
        return None
    uid = user["id"]
    with get_db() as conn:
        nb = conn.execute(
            "SELECT id FROM notebooks WHERE id=? AND user_id=?",
            (nb_id, uid),
        ).fetchone()
        if not nb:
            send_json(self, 404, {"ok": False, "error": "Notebook not found"})
            return None
        wl = conn.execute(
            "SELECT id, is_origin FROM worldlines WHERE id=? AND notebook_id=?",
            (wl_id, nb_id),
        ).fetchone()
        if not wl:
            send_json(self, 403, {"ok": False, "error": "Worldline access denied"})
            return None
    return uid, nb, wl
```

For IF creation, additionally verify the source worldline:

```python
src_wl = conn.execute(
    "SELECT id FROM worldlines WHERE id=? AND notebook_id=?",
    (source_worldline_id, nb_id),
).fetchone()
if not src_wl:
    send_json(self, 403, {"ok": False, "error": "Source worldline access denied"})
    return
```

**Ordering guarantee**: session check → notebook ownership check → worldline-in-notebook check →
source worldline check (for creation). No data is read or modified before all checks pass.

---

## 5. Frontend State and Key Functions

### 5.1 State variables

```javascript
// Existing (unchanged)
let currentUser   = null;   // { id, username }
let currentNb     = null;   // full notebook mirror
let editRevision  = 0;
let savedRevision = 0;
let saveTimer     = null;
let saveQueue     = Promise.resolve(true);

// New
let currentWl     = null;   // { id, name, entry_point, is_origin, synopsis, body,
                            //   characters[], worlds[], imports[] }
let worldlines    = [];     // summary list for the selector: [{ id, name, entry_point, is_origin }]
let pendingSwitch = null;   // { targetWlId } — set when a switch is waiting for a pending save
```

### 5.2 Worldline selector UI

The worldline bar lives inside `.nb-topbar`, between the title input and the sync hint:

```html
<div id="wl-bar">
  <span id="wl-current-name" class="wl-name">Origin</span>
  <button class="btn-sm" onclick="toggleWlSelector()">切换 ▾</button>
  <div id="wl-selector" class="wl-dropdown" style="display:none">
    <!-- populated by renderWlSelector() -->
  </div>
  <button class="btn-sm" onclick="openCreateIFModal()">＋ IF</button>
</div>
```

`renderWlSelector()` populates `#wl-selector` with one button per worldline. Clicking a button
calls `switchWorldline(wl.id)`.

### 5.3 `switchWorldline(targetWlId)`

```javascript
async function switchWorldline(targetWlId) {
  if (!currentNb || !currentWl) return;
  if (currentWl.id === targetWlId) return;

  // If there is unsaved work, flush first.
  if (editRevision !== savedRevision) {
    pendingSwitch = { targetWlId };
    const ok = await flushSave();
    pendingSwitch = null;
    if (!ok) {
      // flushSave already shows the error in nb-sync-hint; stay on current line.
      return;
    }
  }

  await _executeSwitch(targetWlId);
}

async function _executeSwitch(targetWlId) {
  const data = await api('GET', `/api/notebooks/${currentNb.id}/worldlines/${targetWlId}`);
  if (!data.ok) {
    document.getElementById('nb-sync-hint').textContent =
      (data.error || 'Failed to load worldline') + ' — still on ' + currentWl.name;
    return;
  }
  currentWl = data.worldline;
  editRevision = savedRevision = 0;
  document.getElementById('wl-current-name').textContent = currentWl.name;
  renderNbForWorldline();  // loads synopsis/body/characters/worlds from currentWl
}
```

**Modified `flushSave`**: The save payload now scopes to `currentWl.id`:

```javascript
async function flushSave() {
  clearTimeout(saveTimer);
  if (!currentNb || !currentWl) return true;
  const notebook = currentNb;
  const wl       = currentWl;
  const nbId     = notebook.id;
  const wlId     = wl.id;
  const revision = editRevision;

  wl.synopsis = document.getElementById('synopsis-text').value;
  wl.body     = document.getElementById('body-text').value;

  const payload = {
    synopsis:   wl.synopsis,
    body:       wl.body,
    characters: wl.characters,
    worlds:     wl.worlds,
  };

  const hint    = document.getElementById('nb-sync-hint');
  const pending = saveQueue.catch(() => false).then(async () => {
    const data = await api('POST', `/api/notebooks/${nbId}/worldlines/${wlId}`, payload);
    if (currentWl !== wl) return data.ok === true;
    if (!data.ok) {
      hint.textContent =
        (data.error || 'Save failed') + ' — edits kept here. Click Save to retry.';
      return false;
    }
    savedRevision = Math.max(savedRevision, revision);
    hint.textContent = editRevision === revision ? 'Saved' : 'Editing…';
    return true;
  });
  saveQueue = pending;
  const ok = await pending;
  if (ok && currentWl === wl && editRevision !== revision) return flushSave();
  return ok;
}
```

**Backward compatibility**: The existing notebook-level save (`POST /api/notebooks/<nb_id>`) is
still called for the notebook title field (which is not per-worldline). The save queue therefore
dispatches to either endpoint depending on what changed:

- Title changes → `POST /api/notebooks/<nb_id>` (unchanged endpoint)
- Synopsis/body/characters/worlds changes → `POST /api/notebooks/<nb_id>/worldlines/<wl_id>`

A simple flag `let saveTarget = 'worldline'` tracks which endpoint to use; `scheduleSave` sets it
based on which field triggered the event.

### 5.4 `renderNbForWorldline()`

Replaces parts of the existing `renderNb()` that show per-worldline data:

```javascript
function renderNbForWorldline() {
  // Title remains notebook-scoped (unchanged)
  document.getElementById('nb-title-input').value = currentNb.title;
  // Per-worldline fields
  document.getElementById('synopsis-text').value = currentWl.synopsis || '';
  document.getElementById('body-text').value     = currentWl.body     || '';
  document.getElementById('nb-sync-hint').textContent = '';
  renderChars();      // reads from currentWl.characters
  renderWorlds();     // reads from currentWl.worlds
  renderImportList(); // reads from currentWl.imports
  updateLeftSummary();
}
```

`renderChars()`, `renderWorlds()`, and `renderImportList()` are updated to read from `currentWl`
instead of `currentNb`.

### 5.5 Confirmation Page (inline)

The confirmation page is an inline `<div>` shown over the right panel, not a separate screen:

```html
<div id="if-confirm-panel" class="panel" style="display:none">
  <h3 id="if-confirm-title"></h3>
  <p id="if-confirm-source"></p>
  <div id="if-inherit-chars">
    <!-- checkboxes for each character in source worldline -->
  </div>
  <div id="if-inherit-worlds">
    <!-- checkboxes for each worldview entry in source worldline -->
  </div>
  <div id="if-redevelop-note"></div>
  <input type="text" id="if-new-name" placeholder="Name for this IF" />
  <div class="modal-row">
    <button class="btn-cancel" onclick="cancelCreateIF()">取消</button>
    <button class="btn-confirm" onclick="confirmCreateIF()">确认创建</button>
  </div>
  <div id="if-confirm-error" class="modal-error"></div>
</div>
```

**`openCreateIFModal(entryPoint)`**: Fetches the source worldline's character and worldview lists
(from `currentWl`), populates the confirmation panel checkboxes, then shows the panel. No DB write
at this point.

**`cancelCreateIF()`**: Hides the confirmation panel, returns to the previous tab. No API call.

**`confirmCreateIF()`**: Collects checked character IDs and worldview IDs, calls
`POST /api/notebooks/<nb_id>/worldlines`, then on success calls `loadWorldlines()` and
`switchWorldline(newWlId)`.

### 5.6 `openNb(id)` changes

After loading the notebook, also load the worldlines list and activate the origin worldline:

```javascript
async function openNb(id) {
  if (currentNb && !(await flushSave())) return;
  const data = await api('GET', `/api/notebooks/${id}`);
  if (!data.ok) { alert(data.error || 'Cannot open notebook'); return; }
  currentNb = data.notebook;
  editRevision = savedRevision = 0;

  // Load worldlines
  const wlData = await api('GET', `/api/notebooks/${id}/worldlines`);
  worldlines = wlData.ok ? wlData.worldlines : [];

  // Activate origin worldline
  const origin = worldlines.find(w => w.is_origin) || worldlines[0];
  if (origin) {
    const wlDetail = await api('GET', `/api/notebooks/${id}/worldlines/${origin.id}`);
    currentWl = wlDetail.ok ? wlDetail.worldline : null;
  }

  document.getElementById('ai-messages').replaceChildren();
  renderWlSelector();
  renderNbForWorldline();
  showScreen('notebook-screen');
}
```

### 5.7 Portrait upload for worldline characters

The existing portrait upload endpoint (`POST /api/characters/<char_id>/portrait`) targets the
`characters` table. Worldline characters use a parallel endpoint:

```
POST /api/worldline-characters/<wc_id>/portrait
GET  /api/worldline-characters/<wc_id>/portrait
```

These follow the identical multipart upload and auth pattern as the existing portrait handlers, but
query `worldline_characters` joined to `worldlines` joined to `notebooks` to verify ownership.

---

## Error Handling

| Scenario | Backend response | Frontend behaviour |
|---|---|---|
| Session expired | 401 | Redirect to auth screen |
| Notebook not owned | 404 | Alert, back to shelf |
| Worldline not in notebook | 403 | Stay on current line, show error in sync hint |
| Cross-user source worldline on IF create | 403 | Show error in confirmation panel |
| Save fails | 200 false / network error | Sync hint shows error, editor retains content |
| Switch while save in flight | — | Deferred until save resolves |
| Switch after save failure | — | Cancelled, error shown, stay on current line |
| Delete origin worldline | 400 | Show error |
| Duplicate ID in character list | 409 | Show error in sync hint |
| `entry_point` not in allowed set | 400 | Show error in confirmation panel |

---

## Testing Strategy

### 7.1 Backend: `TestWorldlines` class in `test_server.py`

Each test method follows the existing pattern: `get_real_cookie()`, direct HTTP calls, shared
temporary DB (no teardown between methods — isolation achieved by using unique usernames).

```python
class TestWorldlines(unittest.TestCase):

    def test_isolation_between_two_ifs(self):
        """Req 10.1 / Req 7: edit char on IF-A, assert IF-B char unchanged."""
        # 1. Register user, create notebook → auto-creates origin worldline
        # 2. Create IF-A and IF-B from origin
        # 3. Save a character edit to IF-A via POST .../worldlines/<wla_id>
        # 4. GET .../worldlines/<wlb_id> and assert character data unchanged

    def test_snapshot_immutability(self):
        """Req 10.2 / Req 4: edit source after IF creation, assert IF unchanged."""
        # 1. Create notebook + origin worldline with one character
        # 2. Create IF inheriting that character
        # 3. Edit character on origin worldline
        # 4. GET IF worldline, assert character name still equals snapshot value

    def test_cross_account_403(self):
        """Req 10.3 / Req 8: user B tries to read user A's worldline → 403 or 404."""
        # 1. User A creates notebook + worldline
        # 2. User B authenticates
        # 3. User B GET .../worldlines/<wl_a_id> with userA's nb_id → 404

    def test_cancel_no_db_write(self):
        """Req 10.4 / Req 5: no POST to /worldlines = no row inserted."""
        # 1. Count worldlines for a notebook
        # 2. Do NOT call POST (simulate cancel by simply not calling it)
        # 3. Assert count unchanged
        # (This tests the invariant that the backend only writes on explicit POST.)

    def test_cross_account_worldline_id_403(self):
        """Req 10.6: worldline_id belonging to different account → 403."""
        # 1. User A creates notebook + origin worldline wl_a
        # 2. User B creates notebook + origin worldline wl_b
        # 3. User B GET /api/notebooks/<nb_a_id>/worldlines/<wl_b_id> → 403

    def test_read_scoped_to_worldline(self):
        """Req 10.7: GET worldline returns only records for that worldline_id."""
        # 1. Create notebook with origin
        # 2. Create IF with one character "Alpha"
        # 3. Origin also has character "Beta" (via existing characters table)
        # 4. GET IF worldline → "Beta" not present; "Alpha" present

    def test_save_fail_abort(self):
        """Req 11.2: save validation rejects bad data before any DB write."""
        # 1. POST .../worldlines/<wl_id> with characters=[{id: "bad-id-other-nb", ...}]
        # 2. Assert 409 and no data changed

    def test_migration_preserves_existing_data(self):
        """Req 9.1: init_db() on existing data preserves all rows."""
        # 1. Insert a notebook row directly
        # 2. Call init_db() again
        # 3. Assert the notebook row still exists

    def test_origin_worldline_created_with_notebook(self):
        """Req 1.6: creating a notebook creates exactly one is_origin=1 worldline."""
        # 1. Create notebook via API
        # 2. GET /api/notebooks/<nb_id>/worldlines
        # 3. Assert exactly one worldline with is_origin=1
```

### 7.2 Frontend: addition to `test_frontend.cjs`

```javascript
// Test: worldline switch deferred when save is pending
// Simulates: editRevision > savedRevision → switch deferred → mock save resolves → switch fires
// Simulates: editRevision > savedRevision → mock save fails → switch cancelled, error shown
```

The test mounts the page, manipulates `editRevision`/`savedRevision` via `window` access,
intercepts the `flushSave` call, and verifies `currentWl.id` does not change until the simulated
save completes.

---

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a
system — essentially, a formal statement about what the system should do. Properties serve as the
bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Origin worldline created with every notebook

*For any* notebook created via the API, there exists exactly one `worldlines` row for that notebook
with `is_origin = 1`, and a corresponding `worldline_body` row with empty synopsis and body.

**Validates: Requirements 1.6, 1.7**

### Property 2: Selected characters copied exactly

*For any* IF creation request (switch_world or change_decision) with an arbitrary subset of source
character IDs selected for inheritance, the new IF's `worldline_characters` rows contain exactly
those characters (by name, description, portrait, sort_order) and no characters from the source
that were not selected, each assigned a new unique ID distinct from the source IDs.

**Validates: Requirements 2.4, 3.3**

### Property 3: Selected worldview entries copied exactly

*For any* IF creation request with an arbitrary subset of source worldview entry IDs selected for
inheritance, the new IF's `worldline_worlds` rows contain exactly those entries and no entries that
were not selected, each assigned a new unique ID.

**Validates: Requirements 2.5, 3.4**

### Property 4: Snapshot immutability

*For any* IF that has been created, subsequent writes to the source worldline's characters,
worldview entries, or body/synopsis SHALL leave the IF's corresponding rows unchanged — the IF rows
retain the values they held at creation time.

**Validates: Requirements 4.2, 4.3, 4.4**

### Property 5: Per-worldline write isolation

*For any* save request scoped to worldline A within a notebook, no row in `worldline_characters`,
`worldline_worlds`, or `worldline_body` belonging to any other worldline B in the same notebook is
modified.

**Validates: Requirements 7.1, 7.2, 7.3, 7.4, 7.5**

### Property 6: Per-worldline read isolation

*For any* GET request for worldline A, the response characters, worlds, body, and imports contain
only records whose `worldline_id` equals A's ID; no records from any other worldline in the same
notebook are included.

**Validates: Requirements 7.6**

### Property 7: Save-first switch semantics

*For any* worldline switch request where `editRevision > savedRevision`, the switch does not execute
until the pending save completes; if the save fails, the switch is cancelled and the editor remains
on the original worldline with its unsaved content intact.

**Validates: Requirements 6.1, 6.2, 6.3**

### Property 8: Ownership enforced on every worldline request

*For any* request to read or write a worldline resource, the backend rejects the request with 403
or 404 unless the authenticated session's user owns the notebook that contains the worldline, and
the worldline's `notebook_id` matches the `nb_id` supplied in the URL.

**Validates: Requirements 8.1, 8.2, 8.3, 8.6**

### Property 9: Cross-notebook source rejected on IF creation

*For any* IF creation request where the `source_worldline_id` belongs to a different notebook than
`nb_id`, or belongs to a notebook owned by a different user, the backend responds with 403 and
creates no new rows in any worldline table.

**Validates: Requirements 8.4, 8.5**
