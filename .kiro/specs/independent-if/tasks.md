# Implementation Plan: Independent IF

Revised 2026-12-03 against the current source (journal workflow, context_policy, create_world /
create_node, 160-test baseline). The design is in design.md, section "Current design".
Status legend: [x] code written by Kiro, **tests not yet run** unless stated; [ ] not done.
Codex runs all checks. Nothing here is recorded as passed.

## Backend

- [x] 1. Schema (additive, idempotent) — `journal_core.init_schema`, `migrate_worldlines`
  - worldlines (+ `branch_note`), partial unique origin index, wl_characters, wl_worlds, wl_body,
    wl_nodes, wl_asset_links, wl_import_owner, wl_drafts, wl_positions, wl_inheritance;
    `worldline_id` column on journal_tasks/proposals/batches/messages/images.
  - No ALTER of `imports` or `journal_nodes`, so existing positional INSERTs keep working.
  - Origin never gets a wl_body copy (migration, notebook create and notebook save no longer write one).
    Older shadow rows are left untouched and never read.
- [x] 2. One line resolver — `resolve_line`, `journal_scope`, `same_line`
  - NULL / `origin` / real origin ID all mean origin; IF IDs must belong to the notebook (403).
  - Legacy NULL journal rows are listed only in the origin.
- [x] 3. Per-line snapshot and writes — `snapshot`, `snapshot_wl`, `write_targets`, `restore_targets`
  - All four modules, scenes and asset metadata; `create_character`, `create_world`, `create_node`
    and undo of each, inside an IF. Removed the IF blocks on create_world / create_node.
- [x] 4. IF creation — `if_plan`, `create_if`, `POST /worldlines {preview:true}`
  - Switch World / Change a Decision defaults; author selection of characters, world notes, scenes, files;
    `keep_source_text` stores source text as a labelled reference scene; `branch_note`;
    `expected_source_version` refuses a stale preview (409); provenance in wl_inheritance;
    portraits copied; scene refs remapped; inherited files marked `reference`.
- [x] 5. IF save — `save_if`: title + modules in one transaction, all validation before writes,
  cross-line / origin ID claims refused (409). Origin save via the IF endpoint refused (400);
  origin save refuses IF IDs (server.py).
- [x] 6. Journal workspace per line: nodes, asset metadata, drafts, positions, proposal/task/
  batch/message/image lists (`API.workspace`).
- [x] 7. Tasks, proposals, answers, Resolve/Later, apply, undo bound to the stored line
  (`API.task`, `API.proposal`, `run_task`); follow-up from another line refused (409);
  discussion handoff and object creation enabled in IFs.
- [x] 8. Image candidates per line: portrait target must exist in the line, apply/undo route to
  wl_characters, actions from another line refused (409), edit source must be same line.
- [x] 9. Files: upload with `worldline_id`, line-owned imports, shared references,
  `release_import` deletes bytes only when no line uses them; listings per line; IF deletion releases files.
- [x] 10. Portraits: IF upload/download routes (existing), exposed `has_portrait` in line GET.
- [x] 11. Chat (`/api/ai/chat`): reads and records only the sending line; history scoped; malformed line refused.
- [x] 12. Export v2 includes every line's tables and portraits; restore remaps lines, source lines,
  characters, worlds, scenes, files, file owners, links, provenance, messages and images; v1 archives
  still restore (origin only). Text export per line.

## Frontend

- [x] 13. `japi` binds notebook journal requests to the current line (body or query); delayed draft and
  position saves bind at schedule time (`lineFields`). Removed the IF guards in `japi` and `refreshJournal`.
- [x] 14. `fetchLineNotebook` + `switchWorldline`: save first, a failed save keeps line and edits;
  switching builds a new notebook object so late replies keyed on `currentNb` are dropped; chat,
  journal, position and running task restored per line; last line remembered per notebook.
- [x] 15. IF dialog: server preview, four selection lists, "may no longer apply", notes, keep-source-text,
  branch note, cancel (no create request), confirm with `expected_source_version`.
- [x] 16. Single atomic IF save request (title + modules). Portrait upload/display, file upload/removal,
  chat and text export use the current line. Removed guards in `sendAiMessage`, `uploadFilesToNb`,
  `applyPendingPortrait`.

## Tests (written, not run)

- [x] 17. `test_worldlines.py` (new, 22 tests): legacy migration twice, single origin text store,
  both entry points, IF-from-IF, stale preview, no partial create, module isolation, save validation,
  origin/IF ID claims, legacy NULL rows, account/notebook/line/object ownership, IF review task
  (update + create_world + create_node + derived dependency, apply, undo), answers/Resolve/Later and
  cross-line follow-up, late origin task, chat per line, IF portrait + candidate use/undo, IF-owned
  upload, shared-file release, IF deletion, export/restore mapping, v1 archive, text export.
- [x] 18. `test_server.py`: placeholder cancel test replaced by preview-writes-nothing.
- [x] 19. `test_frontend.cjs`: removed the guard test; added line binding, debounced line binding,
  atomic IF save, save-failure-keeps-line, late chat reply dropped after switch, preview/cancel/confirm,
  portrait routes, upload line binding.
- [x] 20. Codex ran all suites: 189 passed (2026-12-03). Extra HTTP probes found three gaps (below).
- [x] 21. Fix: explicit wrong-line requests are refused (409) before any read, write or early return,
  via `API.require_caller_line` — task GET/cancel, follow-up request_id dedupe, proposal
  issue/answers/edit/reject/apply (incl. "already applied"), batch undo (incl. "already undone"),
  image GET/discard/use/undo. Requests that name no line keep working on the record's own line.
- [x] 22. Fix: restore brings back origin and IF drafts and reading positions; draft references are
  remapped, missing ones cleared; invalid archived positions reject the restore with no notebook created.
- [x] 23. Tests (written, not run): 6 HTTP counter-examples in test_worldlines.py (now 28 tests).
- [x] 24. Codex ran the unified validator: 195 passed (2026-12-03), including test_worldlines.py (28).

## Round 3 (2026-12-03, Kiro implementation; Codex checks and author browser run passed)

- [x] 25. Browser IF acceptance in `test_browser.cjs` (same fixture, temporary DB, local inference):
  Switch World preview and cancel (no line created), Switch World create (identity + portrait
  inherited, worlds/story re-developed, IF portrait served from the line route), edit then switch
  (save first, origin unchanged), Change a Decision with branch note and reference scene, IF proposal
  approve and undo, reopen to the last line and its reading position, 390px menu / IF dialog /
  compare panel, late origin chat reply after a switch, compare and borrow, origin snapshot and
  portrait unchanged. Fixture: `LATE-RESULT` delays one reply; chat inference now accepts the
  positional history argument. Report records the failing `step`.
- [x] 26. Download line boundary (`server.py _api_import_download`, `importDownloadUrl`).
- [x] 27. Narrow layout: worldline menu opens under the top bar inside the viewport (<=700px).
- [x] 28. Compare / borrow backend (`compare_lines`, `borrow_proposal`, `record_root`, routes).
- [x] 29. Compare IFs tab: author chooses source and target, comparison is read-only, borrow sends
  the selected items and the compared versions; borrowed proposals show their source.
- [x] 30. Tests (written, not run): test_worldlines.py +5 (download boundary, compare read-only and
  matching, borrow end-to-end with apply/undo, refusals incl. stale versions, target-version expiry
  and portrait note); test_frontend.cjs +4 (download links, compare/borrow requests, borrow into a
  closed line, borrowed proposal view).
- [x] 31. Codex ran the unified checks: 204 passed. The author ran `python test-browser.py`:
  passed, run_id=c83c866314a440f1ad5bc63bd5c92583, checked_at=2026-12-03T09:27:02.867Z.
  All 11 IF phases and the origin flow completed at 1440px / 390px using local-fixture inference.

## Not done / not verified

- [x] Real browser IF acceptance: passed for task 25's recorded phases. Mocked inference only;
  this does not certify every visual workflow or real-model behaviour.
- [x] One real Gemini IF case passed on 2026-12-03: two text requests, all 16 checks,
  target-only linked edits, approval/undo and unchanged origin/sibling. Offline application replay
  passed all 15 checks without additional calls. Broader creative quality remains unverified.
- [ ] Borrowing does not copy portraits or files, and does not record wl_inheritance provenance for
  borrowed records (provenance lives in the proposal/batch). Later comparisons match them by name.
- [ ] Book cover is notebook-wide by design; covers set from an IF change the shared cover.
- [ ] Origin history import (proposals/tasks/batches) on restore stays read-only provenance, as before.
