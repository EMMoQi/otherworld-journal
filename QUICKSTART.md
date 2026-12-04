# Local quick start

Keep all project files in one directory. See README.md for the current feature list and PLAN.md for verification status.

## Start

- Double-click `start-notebook.cmd` for editing without AI.
- Current choice: create a key at https://aistudio.google.com/api-keys using a free-tier project without billing. Close the old server and double-click `start-with-gemini.cmd`. Enter the Gemini key privately and press Enter for the text model. One small text call checks the connection. Images can be uploaded; generation/editing is disabled in Gemini mode. No fallback to paid OpenAI. Free-tier quotas and Google data-use terms apply; the app cannot enforce your Google project's billing settings.
- Close an old running server, then double-click `start-with-ai.cmd` to enable OpenAI. Enter the API key at the hidden terminal prompt; it is held only in the server process. Do not put keys into chat or source files.
- Press Enter to keep default model names, or choose models your account supports. Startup performs one small real text request using your API account; no image is generated automatically.
- Keep the server window open and use the printed URL. For an occupied port: `python launch-notebook.py --port 8765`. Add `--configure-ai --check-ai` for AI setup.

## Review workflow

For bounded real-Gemini acceptance, double-click `start-gemini-test.cmd`, enter the key at the hidden terminal prompt, and use its printed URL (normally `http://127.0.0.1:8765`). Register a new local account and create a notebook with fictional material. This entry point uses a separate blank database, makes no startup API request, and shares a maximum of five attempts across chat, proposals, category suggestions and automatic corrections. Each attempt counts input first; output is capped at 600 chat / 3600 proposal and 15K overall. See the printed session folder's `usage.json` for actual reported token usage, separate from reserved ceilings. Keep the terminal open. The old port-19760 visual sandbox has fixed replies and cannot demonstrate real Gemini. The new launcher has not been added to the frozen public v0.1.0-preview archive.

1. Create a notebook from the empty bookshelf. Continue creating opens your character, linked moments and source materials; the four editing modules remain available.
2. Import original draft files/artwork through Files. In Nodes & Sources, add scenes/stages and traceable references, label asset status and applicable stage.
3. In Chat, discuss ideas; history is saved. Choose Prepare changes from this discussion to carry context into Review Changes. Select scope and generate a proposal for existing edits, new characters, world notes or scenes.
4. Inspect source links, old/new differences, dependencies, questions and unresolved items. Candidate edits do not change formal writing. Select changes and optional image candidates, then confirm.
5. Rejected/cancelled/failed requests do not change formal writing. Applied batches are idempotent. History & Recovery supports undo while rejecting overwrites of newer edits.
6. Images & Covers stores uploaded/generated/edited candidates until explicit use. Image edits use a reference image and prompt; inspect identity and details before acceptance. A precise pixel-mask editor is not implemented.
7. Shelf categories and AI organization suggestions have a preview/confirm boundary and undo. AI classification uses names, tags and short synopsis excerpts only and protects manual positions by default.
8. Export Markdown or a full project ZIP. Restore creates a separate notebook. Historical operations are retained read-only, including the complete original ZIP with old images, rather than replayed onto new IDs.

Independent IF is implemented by Kiro. Use Switch World or Change a Decision, inspect the inheritance preview, then confirm. Each line has its own writing, journal, chat, proposals and reading position. Compare IFs is read-only; borrowing prepares a target-only proposal that requires approval. Borrowing does not copy files or portraits; the book cover is shared. The complete recorded IF browser flow passed at 1440px and 390px on December 3, 2026. Three fictional Gemini scenarios, including independent IF, have recorded acceptance evidence; broader creative quality remains unverified. Existing evidence does not require another live-model run.

## Restart, backup and troubleshooting

- Stop the server with Ctrl+C or close its terminal before starting a different mode. Reload the browser after restarting. If the app asks for a backend restart, close the older server first.
- Keep the extracted folder to preserve `data.db`. Back it up with the server stopped, or export a project ZIP from the app. Restore creates a separate notebook. Moving just the source files does not move your saved work.
- Offline editing needs no API key. AI tools report an error until a provider is configured. Gemini quota/authentication errors require checking the selected project/model in AI Studio; retry deliberately rather than repeatedly. Restart and re-enter the key to change configuration.
- Use Python 3.10 or newer (validated with 3.13). No Python packages are required. Node.js and Playwright are optional developer tools, not application dependencies.
- This is a loopback desktop test build. The printed `127.0.0.1` address works on your own computer; it is not a public application URL.

## Automated checks

```text
python verify-project.py
```

Disposable test databases and mocked AI responses are used. Tests do not access the author's data.db or spend real API credits. JS syntax and script-level tests do not constitute full browser DOM or visual verification.

Existing live-model and browser evidence is summarized in README.md and PLAN.md. There is no need to repeat these tests to start or review the build. Optional future live acceptance is explicitly opt-in and consumes provider quota. `python test-browser.py` uses disposable data and deterministic inference; see README.md for dependency setup.

Build a clean source preview with `python build-release.py`; it excludes your database and keys. This package is not yet a completed competition submission.
