# Otherworld Journal · Kiroween

[Public repository](https://github.com/EMMoQi/otherworld-journal) · [Download the tested source ZIP](https://github.com/EMMoQi/otherworld-journal/releases/download/v0.1.0-preview/otherworld-journal-local-preview.zip) · [Release and SHA-256](https://github.com/EMMoQi/otherworld-journal/releases/tag/v0.1.0-preview)

Published December 3, 2026. Unauthenticated download and all 42 tagged source files were verified against the reviewed archive. The immutable `v0.1.0-preview` tag points to commit `7eabc81a6cd819f5840ede64208d1e59f16d5874`; `release-manifest.json` describes that frozen archive. Current README/PLAN publication notes were updated afterward. The 2:56.3 English-captioned demo is complete locally; public YouTube upload and Devpost submission remain pending. The December 4 UI and bounded Gemini launcher belong to the new v0.2.0-preview candidate, not this frozen download. Until the new release is verified, the links above continue to serve v0.1.0-preview.

A local writing workspace for original characters and connected stories. Keep character profiles, worldbuilding, synopses, scenes, and source artwork together. Ask a story agent to trace the effects of a creative decision, review proposed edits with sources, and apply only the changes you approve.

The application interface is in English. Authors can write stories and chat in their preferred language; existing content is preserved.

## Run locally

Keep all project files in the same folder. Use Python 3.10 or newer (validated with 3.13), with its standard library; no Python package installation is required. Node.js is needed only for frontend checks.

1. Double-click `start-notebook.cmd` to use the editor without AI.
2. Register or sign in, then create your first notebook from the empty shelf.
3. Keep the server window open and use the URL it prints. Do not open `index.html` directly: authentication, storage, and AI require the local server.

If port 5000 is busy, run `python launch-notebook.py --port 8765`.

### Gemini text mode (current choice)

Create a key in [Google AI Studio](https://aistudio.google.com/api-keys) using a free-tier project without paid billing enabled. Close the previous server, then double-click `start-with-gemini.cmd`.

Enter the key at the hidden terminal prompt. Press Enter to use the default text model, `gemini-3.5-flash-lite`. The launcher performs one small real text request before opening the app. Chat, category suggestions, and structured proposals use Gemini. There is no automatic fallback to OpenAI.

This mode supports image uploads; image generation and editing are disabled. Free-tier quotas apply, and submitted content may be used to improve Google products. Start with fictional test material. The app cannot enforce your Google project's billing settings; confirm its free-tier status in AI Studio.

### Bounded fictional Gemini test (local source)

For the current local acceptance session, use `start-gemini-test.cmd` instead of the normal launcher. It opens a blank, separate test database at the printed address (normally port 8765). Enter the key privately in the terminal, register a new local account and use fictional material. Startup sends no model request. All AI routes and format corrections share a five-attempt session limit; each attempt first counts input tokens (10K per request, 50K total). Output ceilings are 600 for chat and 3600 for proposals, with 15K reserved overall. These ceilings are not actual usage. Numeric provider usage is written to the session's `usage.json`; missing usage remains unknown. Keys, prompts and replies are excluded from that report. Saved test writing stays in the separate `output/live-session-*` folder. This new entry point is local source only and is not in the frozen v0.1.0-preview download.

### Optional OpenAI mode

Close the previous server, then double-click `start-with-ai.cmd`. Enter an API key privately and press Enter to accept the default text and image models (`gpt-4.1-mini` and `gpt-image-1.5`), or enter models your account supports. OpenAI API usage requires separate API funding. Startup makes one small text request and does not generate an image automatically.

Keys entered through either launcher stay in the current server process. They are not written to files or sent to the browser. Never paste a key into chat or source files.

## Writing workflow

| Area | What you can do |
|---|---|
| Bookshelf | Search titles and tags; create, rename, and order categories; move books manually. Removing a category keeps its books. |
| Category suggestions | Preview AI suggestions based only on selected titles, tags, and synopsis excerpts. Confirm moves and undo them; manual placement is protected by default. |
| Notebook | Edit characters, worlds, synopsis, and story. Autosave, retries, save ordering, and unsaved-exit protection help preserve work. |
| Continue creating | Return to a character, linked moments, stage-specific notes, relevant world rules and original materials. Start a scene or relationship fragment from that context. |
| Nodes & Sources | Record chapters, scenes, character stages, and open ideas. Link sources and download original files. |
| Chat | Discuss the current worldline with source references. Conversation history is saved per line; replies do not automatically edit your story. |
| Discussion to proposal | Choose **Prepare changes from this discussion** to carry the saved conversation into a review request. Assistant suggestions remain unapproved options. |
| Review Changes | Request a proposal within a chosen reading and writing scope. Inspect sources, before/after text, dependencies, questions, and unresolved items. |
| Answer questions | Reply directly beneath each question or add feedback. Answers autosave separately from your story. Submit them to generate a revised proposal within the original review scope; review and confirm its edits separately. |
| Resolve or defer an issue | Work on one item at a time. Resolve with AI checks current saved records, cites evidence for satisfied items, or asks one focused question before proposing missing profile details. Later keeps an item aside until you resume it. Applied fixes finish the item; undo reopens it. |
| Create characters with AI | In Review Changes, request a new character using a whole-worldline scope. Preview and edit the proposed name and profile, then confirm creation. It appears in Characters and can be undone while later work is protected. |
| New rules and scenes | Request world notes or linked scenes, events, relationships and character stages. Review editable drafts and dependencies; approval creates the records. Earlier states remain available. |
| Source coverage | Inspect which records were supplied, omitted or excerpted. A review cannot replace a story field supplied only as an excerpt. Coverage does not certify the model found every consequence. |
| Apply changes | Edit or reject candidates; apply selected changes or a full batch. The server checks versions, sources, and dependencies and prevents duplicate application. |
| Images & Covers | Upload image candidates and confirm their use. OpenAI mode also provides generation and reference-image editing. |
| History & Recovery | Track tasks, cancel generation, retry failed requests, inspect batches, and undo without overwriting later edits. |
| Export & Restore | Export Markdown or a complete project ZIP with original artwork, sources, candidates, nodes, and history. Restore creates a new notebook and keeps the original. |

Generated images do not automatically establish story facts. Image metadata is not pixel analysis. Preview each generated edit: character features may change. Use Nodes & Sources to mark an artwork's purpose and story stage.

Restored archives retain original ID mappings and history as read-only provenance. Earlier undo operations are not replayed onto a restored notebook.

Local data is stored in `data.db`. Schema upgrades add structures while preserving existing accounts and stories. `NOTEBOOK_DB_PATH` can select an isolated database for testing; normal use does not require it.

## Current limitations and implementation provenance

- Kiro implemented IF creation, snapshots, switching, journal routing, portraits and multi-line archives, with specifications in `.kiro/specs/independent-if/`. The original 204-check implementation checkpoint passed; the current full regression count is 219, as detailed below. The extended real-browser fixture also passed on December 3, 2026: both creation modes, inheritance, portraits, switching, approval/undo, reopening, 390px layout, late replies, comparison/borrowing and an unchanged original world. **Compare IFs** reads two author-selected lines; borrowing prepares a target-only proposal for approval. Explicit file-download worldlines are checked; older links retain account-only checks. One real Gemini IF scenario and its offline replay passed; broader creative quality remains unverified. Borrowing does not copy portraits or files, and the book cover is notebook-wide.
- Codex implemented the current local workflow extensions and Gemini integration. Contributions are recorded separately; Codex code is not presented as Kiro output.
- Two real Gemini fictional scenarios passed: the rescue-cost revision and the later reunion preserving three character stages. Approval and undo were also verified by offline replay. The core browser scenario passed on December 3, 2026: empty start, preview, approval, return, reopen, 390px layout and undo. A December 4 fictional Gemini case additionally produced five linked candidates across profile, rule, synopsis, story and a scene. Human review restored omitted original profile sentences before approval; apply, persistence, early-state preservation and undo passed. It used two generations including one correction (9,513 reported total tokens). The video replays this captured result with zero new calls. The refreshed interface and category controls also received desktop/narrow-screen review. Broader provider quality and untested browser workflows remain pending. Automated inference fixtures are separate from real-provider evidence.
- AI character creation is supported through Review Changes and requires explicit confirmation. Chat remains discussion-only. Node-restricted reviews cannot create characters outside their scope. Unspecified details can remain undecided; no image is generated automatically.
- Map generation, precise pixel-mask tools, real-time collaboration, advanced alternate-universe templates, and audiovisual features remain exploratory. Public deployment and competition submission materials are unfinished.

## Validation

The December 4 local source run passed **219 automated tests** (43 server, 50 journal, 33 IF, 14 provider, 26 creative journeys, 9 bounded-session and 44 frontend), plus Python/JS syntax checks, recorded in `output/validation.json`. The earlier 204-test run remains historical evidence; prior browser and live-provider results are retained separately. Starting the application does not require rerunning acceptance or spending model quota.

```text
python -W error::ResourceWarning test_server.py
python -W error::ResourceWarning test_journal.py
python -W error::ResourceWarning test_worldlines.py
python test_ai.py
python -W error::ResourceWarning test_journeys.py
node --test test_frontend.cjs
node --check journal-workspace.js
```

Run `python verify-project.py` for all isolated checks and a report in `output/validation.json`. It records untested browser and real-provider acceptance separately from passing mocked checks.

Actual browser checks: run `python test-browser.py`. This launcher first finds installed Node.js and Playwright; on Windows it can reuse the installed ChatGPT primary runtime without requiring npm or changing PATH. `python test-browser.py --probe` checks dependencies without starting a browser. The test uses an isolated browser, disposable data and a clearly labeled deterministic inference fixture; it never calls a live model. If no compatible dependencies are installed, the launcher stops with an explanation rather than downloading software automatically. Developers with npm may alternatively use `npm install` followed by `npm run test:browser`. Set `BROWSER_EXECUTABLE` to an installed Chromium executable when Edge is unavailable.

For one real Gemini acceptance case, run `python verify-live-ai.py` in an interactive terminal and enter a key privately. It uses fictional data, makes at most two real text requests, checks linked rule/synopsis/story/stage changes, and tests approval and undo. It does not open the author's database. Its semantic checks are intentionally strict; a failed check needs review, not automatic repeated model calls.

If a real response was received but a check needs investigation, use `python verify-live-ai.py --replay output/live-ai-acceptance.json`. Replay uses the recorded response in a fresh disposable database, makes **zero model requests**, and writes a separate `output/live-ai-replay.json` tied to the original report by SHA-256. It never overwrites the original evidence. The earlier-state check permits explicitly labeled later-stage additions that retain the earlier facts; it still rejects overwriting the earlier scene, losing the original profile facts, or adding unscoped states. This fixture check is not a general semantic equivalence guarantee.

For deeper offline integration acceptance, run `python verify-live-ai.py --replay output/live-ai-acceptance.json --stress`. This reprocesses the recorded real reply through the task pipeline, then checks missing dependencies, partial approval, duplicate submission, rejection, stale proposals and undo conflicts. It also tests a clearly labeled synthetic third stage and two successive undos. Results go to `output/complex-ai-validation.json`; no additional provider calls are made. Fixture-specific English checks additionally inspect the chosen cost, retained memories and mistaken dialogue. These checks do not prove arbitrary story consistency.

For a separate real Gemini test of three stages, run `python verify-live-ai.py --scenario later-stage --output-tokens 2800`. Enter the key privately. The fictional saved world has blue eyes before rescue and a gold left eye after rescue; the author requests a new reunion seven days later where an apology returns the eye to blue. The test requires the earlier passages and both existing scenes to remain, with a new linked scene and updated profile/rule/synopsis/story. It makes at most two text requests including any repair, with at most 2800 output tokens per request; results go to `output/live-ai-later-stage.json`, preserving the original live report. This scenario passed on December 3, 2026 with two requests. Existing evidence can be checked without further calls using `python verify-live-ai.py --replay output/live-ai-later-stage.json --report output/live-ai-later-stage-replay.json`.

New scenes that reference existing characters, rules, nodes or sources revised in the same proposal require approval of those referenced revisions. The server derives these dependencies even if the model omits them and rechecks old pending proposals before applying. This protects that specific link; it does not infer every semantic dependency in prose. Partial approval can still leave other unselected writing unchanged.

For a separate live IF case, run `python verify-live-ai.py --scenario independent-if --output-tokens 2400` in your ordinary interactive terminal. Enter the key privately, then press Enter for the default model. It creates a disposable modern-station IF, an original world and a sibling IF with distinct exclusion markers. Before each provider request it refuses context containing another line's marker. It requests five linked text edits about a missed train, Wei waiting until morning and a silver ticket; it checks preview, target-only approval, protected earlier scene and undo, with the original and sibling unchanged. At most two real text requests are allowed, each capped at 2400 output tokens; these ceilings are not actual token usage. The report is `output/live-ai-if.json`; earlier copies are preserved by hash when repeated. No image request, paid-provider fallback or author database is used. This case passed on December 3, 2026 with two requests and all 16 checks; a subsequent offline application replay also passed. These are conservative English fixture checks, not a general semantic guarantee. A failed check needs inspection before another live run.

Replay that IF reply without a key or further model calls using `python verify-live-ai.py --replay output/live-ai-if.json`. It remaps the recorded fixture's IDs into a fresh disposable notebook and writes `output/live-ai-if-replay.json`, leaving the live report unchanged. Replay verifies application behaviour; it does not rerun the provider-context check from the original live request.

`python build-release.py` creates a clean **local preview** source ZIP with Kiro specs and a hash manifest. It excludes the author's database, keys and live-provider reports. A packaged preview is not a declaration of submission readiness. Complete the remaining acceptance listed in PLAN.md before publishing.

Run `python verify-release.py` after building to check archive hashes, included license/specs, common credential patterns, and a real clean-extraction start/register/save/restart/login cycle. It uses a temporary database, clears inherited provider keys, makes no AI requests and writes `output/release-validation.json`. The report is bound to the tested ZIP by SHA-256. Pattern scanning cannot prove that all private information is absent; review the exact allowlisted files before publication.

## How Kiro was used

The author supplied the product direction in SOFTWARE.md and the implementation constraints in KIRO_TEMPLATE.md. In Kiro IDE, independent IF was developed through [requirements](.kiro/specs/independent-if/requirements.md), [design](.kiro/specs/independent-if/design.md) and [tasks](.kiro/specs/independent-if/tasks.md), followed by substantive implementation rather than a cosmetic change.

The original `.config.kiro` files are retained: independent IF records `workflowType: fast-task`, while the earlier worldline-text-proposal Spec records `requirements-first`. We describe the saved requirements/design/tasks and substantive work without relabeling the independent IF session as Requirements-First. The [validation summary](.kiro/evidence/validation-summary.json) is a Codex-generated index of measured local reports and their hashes, not an original Kiro chat or screenshot. Raw live-provider reports remain private and are excluded from source downloads.

Kiro implemented both IF entry points and inheritance preview, per-line snapshots and saves, journal/chat/task/proposal routing, portrait and file ownership, switching and late-result isolation, multi-line export/restore, comparison and target-only borrowing. Implementation is in `journal_core.py`, `server.py`, `index.html` and `journal-workspace.js`; associated checks are in `test_worldlines.py`, `test_frontend.cjs` and `test_browser.cjs`.

Codex independently ran regression checks and additional HTTP probes. Those probes found explicit wrong-line operations that could return early, and missing draft/reading-position restoration. Kiro then added caller-line checks, restored/remapped draft and reading-position references, and added counter-examples. A later Kiro round added comparison/borrowing, explicit download boundaries and complete IF browser steps. The author ran the real browser fixture; its recorded run ID is `c83c866314a440f1ad5bc63bd5c92583`. Chronological evidence and boundaries remain in PLAN.md. Task-file phrases such as “written, not run” describe the original writing stage; later dated verification entries record execution.

Codex implemented the existing local workflow extensions, Gemini integration, context selection, validation/replay and release tooling, and delivery documentation. These are not attributed to Kiro. The runtime writing agent calls Gemini directly through the local backend; Kiro is the development tool, not the model serving story requests. We do not claim Kiro hooks, MCP, custom agents, Crew, powers or property-based testing that have no preserved evidence. Example-based unit/integration checks are not described as PBT.

The repository was still uncommitted and had no remote at the delivery audit on December 3, 2026. No historical Git commits were reconstructed. Specs and dated project records provide the current trace; original Kiro chats/screenshots remain author-held evidence to curate and redact before sharing.

## Judge access and license

This is a local desktop test build. Download and extract the source ZIP, run `python launch-notebook.py --no-browser`, and open the printed loopback URL on the same computer. Register a new local account; no shared login is needed. The editor, IF creation, manual edits, comparison, borrowing, approval/undo and project export work without a model key. AI generation requires a separately configured provider and available quota. Recorded real-model results do not make that provider available on a judge's computer. See QUICKSTART.md for restart, backup and error handling.

The public repository and test-build download are linked at the top. Unauthenticated download, exact tagged source contents, MIT detection and original Kiro Spec/metadata presence passed all twelve publication checks on December 3, 2026. The release also includes its SHA-256-bound clean-start verification report. This remains a local preview and `submission_ready=false` while the actual video and Devpost submission are pending. The selected category is **Costume Contest**; the recording must demonstrate the actual interface and interaction. Planning and historical Chinese records have their current product, usage and contribution summary in this English README.

Project source is licensed under the [MIT License](LICENSE). Provider services have their own terms. The source license does not grant rights to an author's uploaded stories or artwork, which are excluded from the release.

Tests use disposable databases or mocked providers, preserve the author's work, and do not spend API credits. Frontend checks cover save behavior, English interface rendering, and preservation of multilingual story text.

### AI context and request budget

Reviews prioritize named objects and saved references in both directions, including downstream scenes. Full source values are supplied once; writable targets are listed as paths rather than duplicated text. Large work uses a bounded source budget with a visible inventory and coverage report. Unread records cannot authorize writes. Source selection runs locally and makes no extra model request. Format/source repair shares one additional request budget; cancelled work does not start a repair after its first reply arrives. These limits reduce redundant input, but do not promise a fixed token saving or complete semantic understanding.

### Handling an earlier unresolved item

Open Review Changes and choose **Resolve with AI** for the current item. The agent checks saved records, so a character you created manually can satisfy an earlier question. If details are missing, it asks whether to add them and prepares edits after your answer. Review **Currently saved** and **Proposed text**, then click the primary **Apply to [character name]** button (or **Apply selected changes**) to save the edits into the notebook. Applying also saves any edits you made to the proposed text. **Save draft only** keeps the proposal for later and does not change the notebook. Choose **Next issue** when ready, or **Later** to defer a decision without more automatic questions. Earlier proposals remain in a collapsed history section.

### Developing a character you already added

Select the saved character in **Character to develop**, then request the profile or connected story changes you want. Confirmed author answers from the same earlier request are carried forward separately from saved story facts. Earlier AI claims about unavailable features are not treated as current restrictions.

If an older proposal offers an Unnamed or duplicate character, choose the existing person in that proposal and click **Prepare edits for this character**. The result is an editable update proposal, not another character. Changes to a profile, synopsis, and story can be reviewed and accepted together with dependency checks. Existing profiles and later manual edits remain protected by version checks.

A character-creation-only draft can be edited and accepted after unrelated notebook changes: the server rechecks its name, sources, and dependencies against the current notebook before creating anything. Editing the draft name updates the create button immediately. Proposals that modify existing text still require a matching source version.

## Development notes

The following internal planning documents are maintained in Chinese:

- [Product definition](SOFTWARE.md)
- [Implementation plan and verification status](PLAN.md)
- [Kiro input and interface constraints](KIRO_TEMPLATE.md)

Competitor research, historical prototypes, author databases/uploads and raw provider reports are retained locally and excluded from this public source release.

Provider references: [Gemini pricing](https://ai.google.dev/gemini-api/docs/pricing), [Gemini text generation](https://ai.google.dev/gemini-api/docs/text-generation), [OpenAI text model](https://developers.openai.com/api/docs/models/gpt-4.1-mini), and [OpenAI image editing](https://developers.openai.com/api/reference/resources/images/methods/edit).
