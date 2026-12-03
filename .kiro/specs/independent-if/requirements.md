# Requirements Document

> Revision 2026-12-03: Assumptions A-2/A-3 and Requirement 1.6 are superseded. The origin line keeps
> its single legacy store and gets no `wl_body` copy; only IFs use per-line tables. Scope now also
> covers scenes, files, chat, tasks, proposals, answers, Resolve/Later, batches, undo, image
> candidates, drafts, positions and export/restore per line (previously listed as out of scope).
> See design.md "Current design" and tasks.md.

## Introduction

The Independent IF feature adds worldline branching to Otherworld Journal (异世界手账). Each notebook
contains one origin worldline and zero or more independent IF worldlines. Every worldline owns its
own characters, worldview entries, story synopsis, story body text, and asset attributions. Creating
an IF takes a one-time snapshot of the source worldline; subsequent changes to the source do not
propagate automatically. Authors can switch between worldlines; each switch waits for any pending
save to complete before changing context. The backend enforces account, notebook, and worldline
ownership on every request.

This spec covers the structural IF system only: data model, IF creation, line switching,
per-line data isolation, backend authorization, additive schema migration, test coverage, and
preservation of all features already implemented by Codex. Agent/AI proposal generation is out of
scope for this sprint.

---

## Glossary

- **System**: The Otherworld Journal server and single-page frontend application running locally.
- **Worldline**: One branch of a notebook — either the origin worldline or an independent IF. Each
  worldline owns its own character records, worldview entries, synopsis, body text, and import
  attributions.
- **Origin Worldline**: The first worldline created with a notebook. Exactly one origin worldline
  exists per notebook. Identified by `is_origin = 1` in the `worldlines` table.
- **Independent IF (IF)**: Any worldline that is not the origin worldline. Created by an author from
  an existing source worldline using one of the two creation entry points.
- **Source Worldline**: The worldline selected as the basis when creating an IF. The snapshot is
  taken from the source worldline at creation time.
- **Snapshot**: A copied set of records written to the new IF's own rows at creation time. The
  snapshot reflects the source worldline's data as it exists at that moment. No historical node
  versioning is implied or claimed.
- **Switch World (换世界)**: IF creation entry point for a setting change — for example, moving from
  an ancient to a modern setting. The author selects which character identities and core traits to
  inherit; worldview entries, synopsis, and body text are marked for re-development by default.
- **Change Key Decision (改变关键选择)**: IF creation entry point for an event-branch change. The
  author reviews and confirms which character state and worldview records to inherit up to the
  branching point; post-branch events, synopsis, and body text are marked for re-development by
  default.
- **Confirmation Page**: The UI screen shown between the author initiating IF creation and the IF
  being written to the database. Displays source worldline, branch goal, items to be inherited, and
  items to be re-developed. The author may cancel from this screen.
- **Pending Save**: A save operation that has been submitted to the save queue but whose server
  response has not yet been received.
- **Save Queue**: The ordered, immutable-snapshot save queue already implemented by Codex.
- **worldlines Table**: New database table introduced by this feature. Stores one row per worldline
  per notebook.
- **worldline_characters Table**: New join/data table storing per-worldline character records,
  replacing direct notebook-scoped character rows for IF purposes.
- **worldline_worlds Table**: New join/data table storing per-worldline worldview entries.
- **worldline_body Table**: New table storing per-worldline synopsis and body text.
- **worldline_imports Table**: New table storing per-worldline import/asset attributions.
- **Codex Features**: Save queue, failed-save editor retention, pre-transaction validation,
  `get_db()` context manager, `--port` argument in `launch-notebook.py`, and all 23 existing
  backend tests and 4 existing frontend tests.
- **403**: HTTP 403 Forbidden response.
- **404**: HTTP 404 Not Found response.

---

## Requirements

### Requirement 1: Worldline Data Model

**User Story:** As an author, I want each worldline to store its own characters, worldview entries,
synopsis, body text, and asset attributions independently, so that changes to one worldline never
silently alter another.

#### Acceptance Criteria

1. THE System SHALL maintain a `worldlines` table with columns: `id` (TEXT PRIMARY KEY),
   `notebook_id` (TEXT NOT NULL REFERENCES notebooks(id) ON DELETE CASCADE), `name` (TEXT NOT NULL
   DEFAULT ''), `entry_point` (TEXT NOT NULL DEFAULT 'origin', constrained to 'origin',
   'switch_world', 'change_decision'), `source_worldline_id` (TEXT DEFAULT NULL), `created_at`
   (TEXT NOT NULL), and `is_origin` (INTEGER NOT NULL DEFAULT 0).

2. THE System SHALL maintain a `worldline_characters` table with columns: `id` (TEXT PRIMARY KEY),
   `worldline_id` (TEXT NOT NULL REFERENCES worldlines(id) ON DELETE CASCADE), `notebook_id` (TEXT
   NOT NULL REFERENCES notebooks(id) ON DELETE CASCADE), `name` (TEXT NOT NULL DEFAULT ''),
   `description` (TEXT NOT NULL DEFAULT ''), `portrait` (BLOB DEFAULT NULL), `portrait_mime` (TEXT
   DEFAULT NULL), and `sort_order` (INTEGER NOT NULL DEFAULT 0).

3. THE System SHALL maintain a `worldline_worlds` table with columns: `id` (TEXT PRIMARY KEY),
   `worldline_id` (TEXT NOT NULL REFERENCES worldlines(id) ON DELETE CASCADE), `notebook_id` (TEXT
   NOT NULL REFERENCES notebooks(id) ON DELETE CASCADE), `name` (TEXT NOT NULL DEFAULT ''),
   `description` (TEXT NOT NULL DEFAULT ''), and `sort_order` (INTEGER NOT NULL DEFAULT 0).

4. THE System SHALL maintain a `worldline_body` table with columns: `worldline_id` (TEXT PRIMARY KEY
   REFERENCES worldlines(id) ON DELETE CASCADE), `synopsis` (TEXT NOT NULL DEFAULT ''), and `body`
   (TEXT NOT NULL DEFAULT '').

5. THE System SHALL maintain a `worldline_imports` table with columns: `id` (TEXT PRIMARY KEY),
   `worldline_id` (TEXT NOT NULL REFERENCES worldlines(id) ON DELETE CASCADE), `import_id` (TEXT
   NOT NULL REFERENCES imports(id) ON DELETE CASCADE), and `attribution` (TEXT NOT NULL DEFAULT '').

6. WHEN a notebook is created, THE System SHALL create exactly one `worldlines` row with
   `is_origin = 1` for that notebook and insert a corresponding `worldline_body` row with empty
   synopsis and body.

7. THE System SHALL enforce a database constraint such that each notebook has at most one
   `worldlines` row where `is_origin = 1`.

---

### Requirement 2: IF Creation: Switch World Entry Point

**User Story:** As an author, I want to create an IF by switching the world setting so that I can
explore the same characters in a different era or context while keeping selected identities and
traits.

#### Acceptance Criteria

1. WHEN an author selects the Switch World entry point for a source worldline, THE System SHALL
   display a Confirmation Page showing: the source worldline name, the creation entry point label
   "换世界", the list of character records the author has selected to inherit, the list of worldview
   entries the author has selected to inherit, and labels indicating that worldview entries, synopsis,
   and body text will be re-developed.

2. WHEN an author selects the Switch World entry point, THE System SHALL present each character in
   the source worldline as individually selectable for inheritance, with no character pre-selected
   by default.

3. WHEN an author confirms IF creation from the Switch World Confirmation Page, THE System SHALL
   create one new `worldlines` row with `entry_point = 'switch_world'` and `source_worldline_id`
   set to the source worldline's id.

4. WHEN an author confirms IF creation from the Switch World Confirmation Page, THE System SHALL
   copy each author-selected source character's `name`, `description`, `portrait`, `portrait_mime`,
   and `sort_order` into new `worldline_characters` rows owned by the new IF worldline, assigning
   new unique ids.

5. WHEN an author confirms IF creation from the Switch World Confirmation Page, THE System SHALL
   copy each author-selected source worldview entry's `name`, `description`, and `sort_order` into
   new `worldline_worlds` rows owned by the new IF worldline, assigning new unique ids.

6. WHEN an author confirms IF creation from the Switch World Confirmation Page, THE System SHALL
   insert a `worldline_body` row for the new IF with empty `synopsis` and empty `body`.

7. WHEN an author confirms IF creation from the Switch World Confirmation Page, THE System SHALL
   NOT copy body text or synopsis from the source worldline into the new IF.

8. WHEN an author confirms IF creation from the Switch World Confirmation Page, THE System SHALL
   NOT copy `worldline_imports` rows from the source worldline into the new IF.

---

### Requirement 3: IF Creation: Change Key Decision Entry Point

**User Story:** As an author, I want to create an IF by changing a key decision so that I can
explore what would have happened had a specific event gone differently, while retaining the
world rules and character state that existed before the branching point.

#### Acceptance Criteria

1. WHEN an author selects the Change Key Decision entry point for a source worldline, THE System
   SHALL display a Confirmation Page showing: the source worldline name, the entry point label
   "改变关键选择", a text field for the author to describe the branch goal, the list of all source
   worldview entries presented as individually selectable for inheritance, the list of all source
   characters presented as individually selectable for inheritance, and a label indicating that
   post-branch events, synopsis, and body text will be re-developed.

2. WHEN an author confirms IF creation from the Change Key Decision Confirmation Page, THE System
   SHALL create one new `worldlines` row with `entry_point = 'change_decision'` and
   `source_worldline_id` set to the source worldline's id.

3. WHEN an author confirms IF creation from the Change Key Decision Confirmation Page, THE System
   SHALL copy each author-selected source character's `name`, `description`, `portrait`,
   `portrait_mime`, and `sort_order` into new `worldline_characters` rows owned by the new IF
   worldline, assigning new unique ids.

4. WHEN an author confirms IF creation from the Change Key Decision Confirmation Page, THE System
   SHALL copy each author-selected source worldview entry's `name`, `description`, and `sort_order`
   into new `worldline_worlds` rows owned by the new IF worldline, assigning new unique ids.

5. WHEN an author confirms IF creation from the Change Key Decision Confirmation Page, THE System
   SHALL insert a `worldline_body` row for the new IF with empty `synopsis` and empty `body`.

6. WHEN an author confirms IF creation from the Change Key Decision Confirmation Page, THE System
   SHALL NOT copy body text or synopsis from the source worldline into the new IF.

7. WHEN an author confirms IF creation from the Change Key Decision Confirmation Page and the
   source worldline has no historical node versioning, THE System SHALL NOT claim that the snapshot
   represents the state of the source worldline prior to any specific event.

---

### Requirement 4: IF Creation: Snapshot Semantics

**User Story:** As an author, I want the IF to be initialized from a snapshot of the source
worldline at creation time so that I have a stable starting point that does not change when I later
edit the source.

#### Acceptance Criteria

1. WHEN an IF is created, THE System SHALL record the copied rows as a snapshot of the source
   worldline's data at the moment the author confirms creation, not at any earlier or future time.

2. WHEN the source worldline's character records are subsequently modified after an IF has been
   created, THE System SHALL NOT propagate those modifications to the IF's `worldline_characters`
   rows.

3. WHEN the source worldline's worldview entries are subsequently modified after an IF has been
   created, THE System SHALL NOT propagate those modifications to the IF's `worldline_worlds` rows.

4. WHEN the source worldline's body or synopsis is subsequently modified after an IF has been
   created, THE System SHALL NOT propagate those modifications to the IF's `worldline_body` row.

---

### Requirement 5: IF Creation: Confirmation and Cancel

**User Story:** As an author, I want to review what will be inherited and re-developed before
committing, and I want to be able to cancel without any IF being created.

#### Acceptance Criteria

1. WHEN an author initiates IF creation using either entry point, THE System SHALL display the
   Confirmation Page before writing any new worldline rows to the database.

2. WHEN an author cancels from the Confirmation Page, THE System SHALL NOT create a `worldlines`
   row, any `worldline_characters` rows, any `worldline_worlds` rows, any `worldline_body` row, or
   any `worldline_imports` rows for the cancelled IF.

3. WHEN an author cancels from the Confirmation Page, THE System SHALL return the author to the
   view they were in before initiating IF creation, with no data changed.

4. WHEN the Confirmation Page is displayed, THE System SHALL show a summary of materials from the
   source worldline that may no longer apply to the new IF (such as era-specific asset attributions
   for a Switch World IF).

---

### Requirement 6: Line Switching: Save-First Semantics

**User Story:** As an author, I want to switch worldlines safely so that I never lose an in-progress
edit when changing context.

#### Acceptance Criteria

1. WHEN an author requests a worldline switch while a Pending Save exists, THE System SHALL wait for
   the Pending Save to complete before executing the switch.

2. WHEN a Pending Save completes successfully and a worldline switch was deferred waiting for it,
   THE System SHALL then execute the worldline switch.

3. WHEN a Pending Save fails and a worldline switch was deferred waiting for it, THE System SHALL
   cancel the worldline switch, keep the author on the current worldline, display an error message
   describing the save failure, and leave the editor open with its unsaved content intact.

4. WHEN a worldline switch executes, THE System SHALL load the target worldline's own
   `worldline_characters`, `worldline_worlds`, `worldline_body`, and `worldline_imports` records
   into the editor context.

5. WHEN a worldline switch executes, THE System SHALL display the target worldline's name in the
   persistent worldline indicator visible in the UI.

---

### Requirement 7: Per-Line Data Isolation

**User Story:** As an author, I want edits to one worldline to be completely isolated from all
other worldlines so that I can develop each branch independently without accidental cross-
contamination.

#### Acceptance Criteria

1. WHEN an author saves a character edit on an IF worldline, THE System SHALL write the change only
   to the `worldline_characters` row belonging to that IF's `worldline_id`, and SHALL NOT modify any
   row belonging to any other worldline.

2. WHEN an author saves a worldview entry edit on an IF worldline, THE System SHALL write the change
   only to the `worldline_worlds` row belonging to that IF's `worldline_id`, and SHALL NOT modify
   any row belonging to any other worldline.

3. WHEN an author saves body text or synopsis on an IF worldline, THE System SHALL write the change
   only to the `worldline_body` row for that IF's `worldline_id`, and SHALL NOT modify the
   `worldline_body` row for any other worldline.

4. WHEN an author saves a character edit on the origin worldline, THE System SHALL write the change
   only to the `worldline_characters` row belonging to the origin worldline's `worldline_id`, and
   SHALL NOT modify any IF's `worldline_characters` rows.

5. WHEN an author saves body text or synopsis on the origin worldline, THE System SHALL write the
   change only to the `worldline_body` row for the origin worldline's `worldline_id`, and SHALL NOT
   modify the `worldline_body` row for any IF worldline.

6. THE System SHALL provide read endpoints that return character, worldview, body, and import data
   scoped to exactly the requested `worldline_id`, with no data from other worldlines included in
   the response.

---

### Requirement 8: Backend Authorization

**User Story:** As an author, I want the backend to enforce that I can only read and write data
belonging to my own account, notebooks, and worldlines, so that no cross-account or cross-line
data access is possible even if the client sends incorrect identifiers.

#### Acceptance Criteria

1. WHEN the backend receives a request to read or write any worldline resource, THE System SHALL
   verify that the authenticated session belongs to the user who owns the notebook that owns the
   worldline, before returning any data or applying any change.

2. WHEN the authenticated session does not own the notebook containing the requested worldline, THE
   System SHALL respond with 403.

3. WHEN the requested worldline does not exist in the database, THE System SHALL respond with 404.

4. WHEN the backend receives a request to create an IF, THE System SHALL verify that the source
   worldline belongs to the same notebook and the same user as the target notebook before copying
   any data.

5. WHEN the authenticated session does not own the source worldline or the source worldline belongs
   to a different notebook than the target, THE System SHALL respond with 403 and SHALL NOT create
   any new worldline rows.

6. WHEN the backend receives a request that includes a `worldline_id` that belongs to a different
   notebook than the notebook_id supplied in the same request, THE System SHALL respond with 403.

7. THE System SHALL NOT rely on the frontend to filter worldline access; all ownership checks SHALL
   be performed server-side.

---

### Requirement 9: Additive Schema Migration

**User Story:** As an operator running an existing installation, I want the schema migration to be
additive so that all existing user accounts, character portraits, worldview entries, imported files,
and notebook body text are preserved after upgrading.

#### Acceptance Criteria

1. WHEN `init_db()` runs on a database that already contains `users`, `sessions`, `notebooks`,
   `characters`, `worlds`, and `imports` rows, THE System SHALL preserve all existing rows in those
   tables without modification.

2. THE System SHALL create the `worldlines`, `worldline_characters`, `worldline_worlds`,
   `worldline_body`, and `worldline_imports` tables using `CREATE TABLE IF NOT EXISTS` so that
   re-running `init_db()` on a database where these tables already exist does not raise an error.

3. THE System SHALL NOT execute any `DROP TABLE`, `DROP COLUMN`, or `DELETE FROM` statement during
   migration.

4. WHEN new `ALTER TABLE` migration steps are added for new columns, THE System SHALL wrap each
   statement in a try/except that catches `sqlite3.OperationalError` and continues, following the
   pattern already established in `init_db()`.

5. THE System SHALL NOT rename or repurpose any existing column in `users`, `sessions`, `notebooks`,
   `characters`, `worlds`, or `imports`.

6. WHILE existing `worlds` rows are present in the database, THE System SHALL treat them as
   worldview/lore entries within the per-notebook global scope they currently occupy, and SHALL NOT
   reassign their `notebook_id` or `is_origin` semantics.

---

### Requirement 10: Test Coverage

**User Story:** As a developer, I want automated tests covering isolation, cross-account rejection,
snapshot semantics, cancel behaviour, and line-switching so that regressions in IF correctness are
caught by the test suite.

#### Acceptance Criteria

1. THE System's test suite SHALL include a test that creates two IF worldlines from the same source,
   edits a character on one IF, and asserts that the other IF's character record is unchanged.

2. THE System's test suite SHALL include a test that creates an IF, edits the source worldline's
   character records after IF creation, and asserts that the IF's character records remain equal to
   the snapshot values recorded at creation time.

3. THE System's test suite SHALL include a test that sends a request to read a worldline using a
   session authenticated as user A, where the worldline belongs to user B's notebook, and asserts
   that the response status is 403 or 404.

4. THE System's test suite SHALL include a test that initiates the IF creation flow and cancels
   before confirmation, then asserts that no new `worldlines` row was inserted.

5. THE System's test suite SHALL include a test that simulates a worldline switch with a Pending
   Save in flight, confirms the save completes before the switch executes, and asserts that the
   editor remains on the original worldline when the save fails.

6. THE System's test suite SHALL include a test that sends a request referencing a `worldline_id`
   that belongs to a notebook owned by a different account than the authenticated session, and
   asserts the response is 403.

7. THE System's test suite SHALL include a test that reads character data from a worldline, asserts
   that only records with the matching `worldline_id` are returned, and asserts that records from
   other worldlines in the same notebook are absent.

8. THE System's test suite SHALL run all new tests using Python's standard `unittest` module,
   consistent with the existing `test_server.py` test runner.

---

### Requirement 11: Preservation of Existing Codex Features

**User Story:** As a developer, I want all features already implemented by Codex to continue
working after the independent IF system is introduced, so that no regression is introduced.

#### Acceptance Criteria

1. THE System SHALL continue to operate the save queue with ordered requests and immutable
   snapshots as already implemented.

2. WHEN a save fails, THE System SHALL keep the editor open with its unsaved content intact and
   SHALL NOT navigate away from the current view, as already implemented.

3. THE System SHALL continue to perform pre-transaction validation — including conflicting ID checks
   and format checks — before any database write, as already implemented.

4. THE System SHALL continue to close each database connection after each transaction using the
   `get_db()` context manager, as already implemented.

5. THE System SHALL continue to accept a `--port` command-line argument in `launch-notebook.py`,
   as already implemented.

6. WHEN the full test suite is run after the independent IF implementation is complete, all 23
   existing backend tests in `test_server.py` and all 4 existing frontend tests in
   `test_frontend.cjs` SHALL pass without modification to those existing test files.

---

## Open Questions and Assumptions

### Requirement 12: Cross-IF Comparison and Borrowing (added 2026-12-03, SOFTWARE.md §4.1)

**User Story:** As an author, I want to compare two worldlines I choose and borrow selected material
from one into the other, so that I can reuse an idea without merging lines or changing the source.

#### Acceptance Criteria

1. THE System SHALL compare only two worldlines that the author names explicitly; a request that omits
   either line or names the same line twice SHALL be refused (400), and a line from another notebook
   SHALL be refused (403).
2. WHEN two worldlines are compared, THE System SHALL NOT write to either line, and SHALL NOT create
   tasks, proposals or batches.
3. THE comparison SHALL label each record as same, different, only in source or only in target, and
   SHALL state how records were matched (shared inheritance history, otherwise identical name).
   Differences SHALL NOT be presented as errors.
4. WHEN the author borrows selected items, THE System SHALL create exactly one pending proposal on the
   target line and SHALL NOT write to the source line or to the target line before approval.
5. Borrowed scene links SHALL point at target-line records (matched, or created in the same proposal
   with a dependency). Links with no counterpart SHALL be left out and listed as unresolved.
6. A borrow request SHALL be refused (409) when the source or target changed after the comparison the
   author reviewed. The resulting proposal SHALL follow the normal rules: version check against the
   target, dependency checks, refusal from another line, and undo that protects later edits.
7. Portraits and source files SHALL NOT be copied by borrowing; the proposal SHALL say so.

### Requirement 13: Line Boundary for File Downloads (added 2026-12-03)

1. WHEN a download request names a worldline, THE System SHALL serve the file only if that line uses it
   (409 otherwise), and SHALL refuse a line of another notebook (403).
2. WHEN a download request names no worldline (older links), THE System SHALL keep the previous
   account-only check for compatibility.
3. THE frontend SHALL include the open line in the download links it renders.

---

### Open Questions

**OQ-1 Origin worldline migration for existing notebooks.**
Existing `notebooks` rows do not have a corresponding `worldlines` row. The migration must decide
how to backfill: either create an origin `worldlines` row for each existing notebook during
`init_db()`, or lazily on first access. The strategy must be specified before design begins.

**OQ-2 worldline_characters vs. characters scope.**
The existing `characters` table is scoped to `notebook_id`. After this feature, new per-line
character data lives in `worldline_characters`. It is unresolved whether the existing `characters`
table is used for the origin worldline (mapping `characters` to the origin `worldlines` row), or
whether origin worldline character data also moves to `worldline_characters`. The design must pick
one strategy and handle the UI's current character API endpoints accordingly.

**OQ-3 Notebook-level synopsis and body migration.**
The existing `notebooks` table has `synopsis` and `body` columns. After this feature, body and
synopsis are per worldline in `worldline_body`. The design must specify whether the existing
`notebooks.body` and `notebooks.synopsis` values are copied to the origin worldline's
`worldline_body` row during migration, and whether the `notebooks` columns are retired or kept for
backward compatibility.

**OQ-4 worldline_imports attribution granularity.**
This spec requires per-worldline import attribution rows in `worldline_imports`. It is unresolved
whether a single import file (a row in `imports`) can be attributed to multiple worldlines
simultaneously, or whether each worldline must hold its own copy of the import file bytes. The
assumption below applies for this sprint; the question remains open for the design phase.

**OQ-5 IF naming.**
The spec does not prescribe how the author names a new IF at creation time. It is unresolved whether
the name is required on the Confirmation Page, auto-generated from the branch goal text, or editable
after creation.

**OQ-6 Maximum number of IFs per notebook.**
No upper limit is currently specified. The design may impose a practical limit for performance
reasons, but the requirement is silent on this.

### Assumptions for This Sprint

**A-1** Import files (rows in `imports`) are shared by reference across worldlines. The
`worldline_imports` table stores attribution metadata only; it does not duplicate the `data` BLOB.
An `imports` row may be attributed to more than one worldline.

**A-2** For the purpose of backfilling existing notebooks, `init_db()` will create an origin
`worldlines` row for each existing `notebooks` row that does not yet have one, copying the
`notebooks.synopsis` and `notebooks.body` values into the new `worldline_body` row. This assumption
will be validated and potentially revised in the design phase.

**A-3** The existing `characters` table rows continue to serve as origin-worldline character records
for notebooks migrated under assumption A-2. New characters created after migration and all IF
characters live in `worldline_characters`. This keeps existing API endpoints functional without
rewriting them in this sprint.

**A-4** The source worldline for IF creation is not restricted to the origin worldline; any
worldline in the same notebook may serve as a source, consistent with SOFTWARE.md §5.

**A-5** No historical node versioning exists in this sprint. The snapshot is the current state of
the source worldline at the moment the author clicks confirm. The UI and backend must not claim
the snapshot represents any prior-to-branch state.

**A-6** Agent/AI task isolation (async requests bound to a worldline at creation time) is an
existing architectural principle to preserve, but new Agent task routing endpoints are not
implemented in this sprint. The requirement that in-flight Agent requests are not transferred to a
new worldline when the author switches lines is covered by the line-switching save-first semantics
and is documented here as a constraint on future Agent work.
