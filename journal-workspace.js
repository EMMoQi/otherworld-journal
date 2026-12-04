/* Persistent creative workflows for the current worldline (origin or independent IF).
   Every notebook journal request carries the worldline it was issued from; the
   server stores results on that line, so a later switch cannot retarget them. */
let journalState = null;
let activeIssueKey = null;
const issueRequestTokens = new Map();
let journalTask = null;
let journalMutationBusy = false;
let nodeDraftDirty = false;
let tagDraftDirty = false;
let shelfData = null;
let shelfPlan = [];
let shelfBatch = null;
let journalRenderedFor = null;
let journalDraftFields = {};
let reviewToken = null;
let reviewStarting = false;
let reviewDraftTimer = null;
let journalOpening = false;
let positionTimer = null;
let discussionHandoff = false;
let focusedJourney = null;
const assetDrafts = new Map();
const shelfSelectedIds = new Set();
const shelfCollapsedByOwner = new Map();
let shelfCollapseQuery = '';
let shelfSearchCollapsed = new Set();
const $j = id => document.getElementById(id);

function withWorldline(path, body) {
  // Notebook journal requests are bound to a line. An explicit worldline_id
  // (captured when a delayed save was scheduled) always wins.
  if (!/^\/api\/notebooks\/[^/]+\/journal(?:[/?]|$)/.test(path)) return {path, body};
  const wlId = currentJournalWlId();
  if (!wlId) return {path, body};
  if (body === undefined) {
    if (/[?&]worldline_id=/.test(path)) return {path, body};
    return {path: `${path}${path.includes('?') ? '&' : '?'}worldline_id=${encodeURIComponent(wlId)}`, body};
  }
  if (typeof FormData !== 'undefined' && body instanceof FormData) return {path, body};
  if (body && typeof body === 'object' && !Object.prototype.hasOwnProperty.call(body, 'worldline_id')) return {path, body: {...body, worldline_id: wlId}};
  return {path, body};
}
async function japi(path, body, method = body === undefined ? 'GET' : 'POST') {
  ({path, body} = withWorldline(path, body));
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 130000);
  try {
    const options = {method, credentials:'include', signal:controller.signal};
    if (body !== undefined) {
      if (typeof FormData !== 'undefined' && body instanceof FormData) options.body = body;
      else { options.headers = {'Content-Type':'application/json'}; options.body = JSON.stringify(body); }
    }
    const response = await fetch(path, options);
    const result = await response.json();
    if (!result.ok) throw new Error(result.error || 'Request failed');
    return result;
  } finally { clearTimeout(timer); }
}
function jstatus(message, bad=false) {
  const el = $j('journal-notice');
  el.textContent = message; el.style.color = bad ? '#9c3333' : '#6a533c';
}
function jpath(resource='') { return `/api/notebooks/${currentNb.id}/journal${resource ? '/'+resource : ''}`; }
// Returns the current worldline_id for use in journal API requests.
// Binds the value at call time — callers snapshot this into their requests
// so that a mid-flight line switch does not retarget in-progress operations.
function currentJournalWlId() {
  if (typeof currentWl === 'undefined' || !currentWl) return null;
  return currentWl.id || null;
}
// Append worldline_id to GET URLs for journal requests
// Line binding captured now, for writes that are sent later (debounced drafts, positions).
function lineFields() {
  const wlId = currentJournalWlId();
  return wlId ? {worldline_id: wlId} : {};
}
function jpathWl(resource='') {
  const base = jpath(resource);
  const wlId = currentJournalWlId();
  return wlId ? `${base}${base.includes('?') ? '&' : '?'}worldline_id=${encodeURIComponent(wlId)}` : base;
}
async function ensureWorkflowServer(){
  const health=await japi('/api/health');
  if(health.workflow_protocol!=='creative-journeys-v3')throw new Error('The app was updated but the server is still running an older version. Close the server window, restart start-with-gemini.cmd, and reload this page.');
}
async function guarded(action) {
  try { await action(); } catch (error) { jstatus(error.message || 'Operation failed', true); if($j('shelf-screen').classList.contains('active'))$j('shelf-plan').textContent=error.message||'Operation failed'; }
}

const journalStyle = document.createElement('style');
journalStyle.textContent = `
 .journal-tools{display:flex;gap:8px;flex-wrap:wrap;margin:8px 0}.journal-tools input,.journal-tools select,.journal-form input,.journal-form select,.journal-form textarea{padding:8px;border:1px solid #cdbb9a;border-radius:5px;background:#fffaf0;color:#493c31;max-width:100%;font:inherit}
 .journal-form{display:grid;gap:9px;padding:12px 0}.journal-form label{display:grid;gap:4px;font-size:13px}.journal-form textarea{min-height:88px;width:100%;box-sizing:border-box}.journal-card{padding:12px;border-bottom:1px solid #d8c7a8;overflow-wrap:anywhere}.journal-card h4{margin:3px 0 9px}.journal-card pre{white-space:pre-wrap;font:inherit;background:#f1e8d8;padding:8px;border-radius:4px;max-height:220px;overflow:auto}.journal-card textarea{width:100%;min-height:70px;box-sizing:border-box}.journal-card small,.journal-muted{font-size:12px;color:#7b6c57}.journal-card img{width:100%;max-height:280px;object-fit:contain;background:#e8dfcf}.journal-ref{color:#71512b;text-decoration:underline;cursor:pointer}.journal-pending{border-left:3px solid #b78b41}.journal-note{padding:8px;background:#f6eedc;white-space:pre-wrap}.journal-list{display:grid;gap:5px}.journal-list label{display:block;padding:5px}.journal-actions{display:flex;gap:7px;flex-wrap:wrap;margin:7px 0}.journal-actions button,.journal-tools button,.journal-card button{padding:6px 9px;border:1px solid #bfa57a;background:#f7efdd;border-radius:5px;color:#55412e;cursor:pointer}.journal-actions button:disabled{opacity:.45;cursor:default}
 #journal-workspace{max-height:72vh;overflow:auto;padding:12px}#journal-notice{white-space:pre-wrap;min-height:18px;font-size:13px;padding:0 12px}#journal-tabs{padding:7px;display:flex;flex-wrap:wrap;gap:5px}#journal-tabs button{border:0;background:transparent;padding:8px;color:#67513b;cursor:pointer}#journal-tabs button.active{background:#e4d1ae;border-radius:5px} .shelf-category-label{position:relative;color:#dfc8a1;padding:8px 20px 0;display:flex;align-items:center;gap:8px}.shelf-category-label button{font-size:11px;background:#ded0af;border:0;border-radius:4px;padding:3px}.books-row{overflow-x:auto;scrollbar-width:thin}.book-cover img{width:100%;height:100%;object-fit:cover;position:absolute;inset:0}.book-cover-title,.book-cover-date{z-index:1;position:relative;text-shadow:0 1px 3px #0008}.book-card .book-select{position:absolute;top:5px;left:5px;z-index:3;width:16px;height:16px}.book-card select{position:absolute;bottom:4px;left:3px;max-width:96%;z-index:3;font-size:10px}.book-card{position:relative}.journal-shelf-toolbar{display:grid;gap:8px;margin:0 auto 16px;max-width:1000px;padding:10px;color:#59432d}.journal-shelf-preview{background:#fff8e9;padding:12px;border-radius:8px;max-height:320px;overflow:auto}.journal-shelf-preview:empty{display:none}.journal-shelf-toolbar input,.journal-shelf-toolbar select{padding:7px;border:1px solid #bca67c;border-radius:4px}.journal-shelf-toolbar button{padding:7px;cursor:pointer}.journal-source-link{border:0;background:none;color:#735022;text-decoration:underline;cursor:pointer}.journal-blank{padding:14px;color:#8a765e}
 @media(min-width:900px){.nb-body{gap:0}.journal-area{flex:1;min-width:0}.journal-spread{display:flex;flex-direction:column;min-height:75vh}.journal-left{width:auto!important;flex:none!important;padding:10px 18px!important}.left-nav{display:flex;flex-wrap:wrap;gap:3px}.left-nav-title,.left-summary{display:none}.nav-btn{width:auto!important;padding:6px 9px!important}.journal-gutter{display:none}.journal-right{flex:1}.ai-sidebar:not(.collapsed){width:44%;min-width:340px;background:#fcf5e4;border-left:20px solid #d1b68a;box-shadow:inset 7px 0 13px #7c5e2d2b;max-height:none}.ai-sidebar-body{background:transparent}.ai-messages{max-height:44vh}}
 @media(max-width:899px){.nb-body{flex-direction:column}.ai-sidebar:not(.collapsed){width:100%!important;max-height:none!important}.ai-sidebar.collapsed{width:100%!important}.journal-tools{font-size:12px}#journal-workspace{max-height:none}}
 .journal-reading .journal-field{font-size:19px;line-height:1.95}.journal-calm *{animation:none!important;transition:none!important}@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
`;
journalStyle.textContent += `.ai-sidebar.collapsed .journal-side-work{display:none}.ai-sidebar.collapsed .ai-sidebar-inner{display:none!important}.ai-sidebar-inner{max-height:52vh;min-height:200px;background:#fbf3e0}.ai-msg.assistant{background:#f4ead5;color:#4c3c2b;border-color:#d6c09a}.ai-msg.user{background:#e9d6b2;color:#493a27}.ai-sidebar-header{background:#ddc49a}.journal-side-work{min-height:0;overflow:auto;flex:1}.ai-input-row textarea{background:#fffaf0;color:#493a27}`;
document.head.appendChild(journalStyle);
const journalPolish = document.createElement('style');
journalPolish.textContent = `
 #journal-workspace{padding:22px 20px 28px;color:#493b2b;font-size:14px;line-height:1.6;box-sizing:border-box}
 #journal-workspace h3{font-size:19px;line-height:1.35;margin:0 0 10px;font-weight:600;color:#433221}
 #journal-workspace p{margin:0 0 12px}#journal-workspace .journal-muted{font-size:13px;line-height:1.6}
 #journal-workspace button,.journal-button,.journal-tools button,.journal-form button{font:inherit;font-size:13px;line-height:1.4;min-height:36px;padding:8px 12px;border:1px solid #bfa57a;border-radius:7px;color:#60482e;background:#fbf5e8;text-decoration:none;display:inline-flex;align-items:center;justify-content:center;gap:8px;cursor:pointer;box-sizing:border-box;white-space:normal;text-align:center;transition:background .15s,border-color .15s}
 #journal-workspace button:hover,.journal-button:hover,.journal-tools button:hover,.journal-form button:hover{background:#eee0c4;border-color:#9e7949}
 #journal-workspace button:focus-visible,.journal-button:focus-visible,.journal-tools button:focus-visible,.journal-form button:focus-visible{outline:2px solid #966a34;outline-offset:3px}
 #journal-workspace button:disabled{opacity:.45;cursor:not-allowed}#journal-workspace a:not(.journal-button){color:#79562e;text-underline-offset:3px;overflow-wrap:anywhere}
 #journal-workspace .journal-source-link{display:inline;padding:0 2px;min-height:0;border:0;background:transparent;text-decoration:underline}
 .journal-form{gap:14px}.journal-form input,.journal-form select,.journal-form textarea{box-sizing:border-box;min-width:0;font:inherit;font-size:14px;width:100%}
 .journal-form label:has(>input[type=checkbox]){display:flex;align-items:flex-start;gap:10px;line-height:1.5}.journal-form input[type=checkbox]{width:16px;height:16px;flex:0 0 16px;margin:3px 0 0;accent-color:#9b733c}
 #journal-workspace fieldset{min-width:0;border:1px solid #d8c7a8;border-radius:8px;padding:12px;margin:10px 0}#journal-workspace legend{padding:0 6px;color:#776145;font-size:12px}
 #journal-workspace pre{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit;font-size:12px;border:1px solid #e0d2bb;border-radius:8px;background:#f5eddd;padding:12px;max-height:260px;overflow:auto}
 #journal-workspace pre[hidden]{display:none}.journal-shelf-toolbar{color:#e0cbaa}.journal-shelf-toolbar .journal-tools{align-items:center}.journal-shelf-toolbar label{display:inline-flex;align-items:center;gap:8px;font-size:13px}
 #journal-workspace .journal-view-header{padding-bottom:22px}#journal-workspace .journal-eyebrow{font-size:10px;letter-spacing:.16em;color:#95764f;font-weight:600;margin:0 0 8px}
 .journal-view-header h2{font-family:Georgia,serif;font-size:27px;line-height:1.2;font-weight:400;letter-spacing:-.02em;margin:0 0 10px;color:#422f1c}
 #journal-workspace .journal-view-header>p:last-child{color:#867159;font-size:13px;max-width:34em;margin:0}
 .journal-history-section{border-top:1px solid #dfceb0;padding-top:18px;margin-bottom:25px}
 .journal-section-heading{display:flex;align-items:center;gap:9px;margin:0 0 15px}#journal-workspace .journal-section-heading h3{font-family:Georgia,serif;font-size:17px;font-weight:400;margin:0}
 .journal-count{display:inline-flex;align-items:center;justify-content:center;min-width:22px;height:22px;box-sizing:border-box;border-radius:20px;padding:0 6px;background:#eadcc2;color:#826c4e;font-size:11px}
 .journal-empty-state{text-align:center;border:1px dashed #d4bc94;border-radius:10px;padding:22px 18px 24px;background:linear-gradient(135deg,#fffaf080,#f2e6d160)}
 .journal-empty-icon{display:inline-flex;align-items:center;justify-content:center;width:37px;height:37px;border:1px solid #dfc9a6;border-radius:50%;font-size:24px;color:#a27a46;margin-bottom:10px;background:#f6ecd8}
 #journal-workspace .journal-empty-state h4{font-family:Georgia,serif;font-weight:400;font-size:19px;color:#594229;margin:0 0 8px}
 #journal-workspace .journal-empty-state p{max-width:29em;margin:0 auto 17px;color:#867159;font-size:13px;line-height:1.65}
 #journal-workspace .journal-button-primary{background:#7a5834;color:#fff8eb;border-color:#7a5834;box-shadow:0 2px 4px #4b341318}#journal-workspace .journal-button-primary:hover{background:#644625;border-color:#644625}
 .journal-empty-compact{padding:0 2px 0 13px;border-left:2px solid #dfcbaa}#journal-workspace .journal-empty-compact h4{font-size:13px;font-weight:600;color:#786044;margin:0 0 5px}#journal-workspace .journal-empty-compact p{color:#927e65;font-size:12px;line-height:1.65;max-width:36em;margin:0}
 .journal-history-item{padding:14px;border:1px solid #e0cfb3;border-radius:9px;background:#fffaf063;margin-bottom:10px;overflow-wrap:anywhere}.journal-item-heading{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:10px;flex-wrap:wrap}.journal-item-heading time{font-size:10px;color:#94816a}
 .journal-status{display:inline-block;font-size:10px;font-weight:600;letter-spacing:.02em;padding:3px 8px;background:#e9dfcc;border-radius:4px;color:#79674d}.journal-status[data-status=applied],.journal-status[data-status=succeeded]{background:#e1e7d7;color:#556345}.journal-status[data-status=failed]{background:#f1dfd4;color:#935b43}
 #journal-workspace .journal-item-title{font-weight:500;font-size:14px;margin-bottom:4px}#journal-workspace .journal-task-request{font-size:13px;white-space:pre-wrap;margin:0}#journal-workspace .journal-task-error{font-size:12px;color:#935b43;margin-top:9px}
 #journal-workspace .journal-footnote{font-size:11px;color:#94816a;margin:12px 0 0}.journal-archive{border-top:1px solid #dfceb0;padding:16px 0;color:#887154;font-size:12px}.journal-archive summary{cursor:pointer;font-size:12px;padding:4px 0}.journal-archive[open] summary{margin-bottom:10px}.journal-archive .journal-actions{gap:8px}
 #journal-workspace .journal-proposal{border:1px solid #decaab;border-radius:10px;padding:16px;margin-bottom:20px;background:#fffaf045}.journal-proposal.journal-pending{border-left:3px solid #b78b41}
 .journal-discussion{margin:18px 0;padding:16px;border:1px solid #ddc8a4;border-radius:9px;background:#f5ead4}#journal-workspace .journal-discussion h4{font-family:Georgia,serif;font-size:20px;font-weight:400;margin:0 0 6px;color:#58412a}
 .journal-question{margin:18px 0}.journal-question label{display:flex;align-items:flex-start;gap:8px;font-size:13px;line-height:1.55;font-weight:500;margin-bottom:8px}.journal-question-number{display:inline-flex;align-items:center;justify-content:center;flex:0 0 21px;width:21px;height:21px;border-radius:50%;font-size:11px;background:#dfc9a5;color:#77532c}
 #journal-workspace .journal-discussion textarea,#journal-workspace .journal-question textarea{width:100%;box-sizing:border-box;min-height:78px;resize:vertical;background:#fffcf5;border:1px solid #cfb68e;border-radius:7px;padding:10px 12px;font:inherit;font-size:13px;color:#493b2b;line-height:1.6}
 #journal-workspace textarea:focus-visible{outline:2px solid #aa8757;outline-offset:2px}.journal-feedback-label{display:block;margin:10px 0 7px;font-size:12px;color:#7b6243}
 #journal-workspace .journal-answer-status{font-size:11px;color:#8d7456;margin:9px 0 0;min-height:16px}.journal-unresolved{margin:16px 0;border-top:1px solid #e1d0b1;padding-top:10px;color:#8b7154;font-size:12px}.journal-unresolved summary{cursor:pointer;margin-bottom:9px}.journal-proposal>.journal-item-heading>small{font-size:10px;color:#947b5b}
 .journal-character-draft{border:1px solid #d5bc93;border-radius:9px;padding:16px;margin:16px 0;background:#fffaf0}.journal-character-draft>.journal-item-heading>label{display:flex;align-items:center;gap:9px;font-family:Georgia,serif;font-size:19px;color:#60462a}.journal-character-draft input[type=checkbox]{accent-color:#9b733c}.journal-character-draft .journal-form textarea{min-height:170px}.journal-character-draft>small{display:block;font-size:11px;color:#948064}.journal-character-draft .journal-form label{font-size:12px;color:#806343}
 .journal-issue-workspace{margin:20px 0 25px}.journal-current-issue{padding:18px;border:1px solid #cfb28a;border-radius:10px;background:#f5ead5}.journal-current-issue .journal-eyebrow{font-size:10px;letter-spacing:.12em;color:#96764c}
 #journal-workspace .journal-current-issue h4{font-family:Georgia,serif;font-size:20px;font-weight:400;line-height:1.5;color:#584129;margin:12px 0}.journal-current-issue>label{display:block;font-size:12px;color:#8a7050;margin:12px 0 7px}
 #journal-workspace .journal-current-issue>textarea{width:100%;min-height:90px;box-sizing:border-box;background:#fffbf3;border:1px solid #cbb38c;border-radius:7px;padding:10px 12px;resize:vertical;font:inherit;font-size:13px;color:#493b2b;line-height:1.6}
 .journal-current-issue blockquote{margin:12px 0;padding:10px 13px;border-left:3px solid #a5b28d;background:#e9eddf;color:#536143;font-size:13px;overflow-wrap:anywhere}.journal-current-issue blockquote button{margin-left:6px}
 #journal-workspace .journal-saved-answer{font-size:12px;color:#866e50;padding:8px 0}.journal-later,.journal-proposal-history{border-top:1px solid #dfceb0;margin-top:16px;padding-top:12px;font-size:12px;color:#8a7357}.journal-later summary,.journal-proposal-history summary{cursor:pointer;padding:5px 0}
 .journal-issue-summary,.journal-proposal-summary{padding:13px 0;border-bottom:1px solid #e3d6c0;overflow-wrap:anywhere}.journal-issue-summary button{margin-top:8px}.journal-issue-summary small{display:block}.journal-proposal-summary p{font-size:12px;line-height:1.7}.journal-proposal-summary time{font-size:10px;color:#94816a}
 #journal-workspace .journal-change{margin:18px 0;padding:16px;border:1px solid #dcc6a2;border-radius:9px;background:#fffaf0;min-width:0}
 .journal-change-select{display:flex;align-items:flex-start;gap:10px;font-weight:600;line-height:1.5;min-width:0}.journal-change-select input[type=checkbox]{width:17px;height:17px;flex:0 0 17px;margin:3px 0 0;accent-color:#927047}
 #journal-workspace .journal-change-reason{margin:10px 0 6px;font-size:13px;color:#796044}.journal-change-meta{display:block;font-size:11px;color:#8b765a;margin-bottom:14px;line-height:1.7}
 .journal-change-field{display:grid;gap:7px;min-width:0;margin-top:14px}.journal-change-field>span{font-size:12px;font-weight:600;color:#795d39}
 #journal-workspace .journal-change-field pre{margin:0;font-size:13px;line-height:1.65}
 #journal-workspace .journal-change-field textarea{width:100%;box-sizing:border-box;min-height:140px;resize:vertical;padding:12px;border:1px solid #c7ad82;border-radius:8px;background:#fffcf5;color:#493b2b;font:inherit;line-height:1.7}
 #journal-workspace .journal-approval-note{border-left:3px solid #a58250;background:#f0e5ce;padding:12px 14px;margin:14px 0;font-size:13px;color:#624a2f}
 .journal-ai-notes{margin:14px 0;color:#806c51;font-size:12px}.journal-ai-notes summary{cursor:pointer;margin-bottom:10px}
 #journal-workspace .journal-apply-bar{position:sticky;bottom:0;z-index:2;padding:12px 0 2px;margin-top:16px;border-top:1px solid #dcc7a5;background:#fcf6e7}
 #journal-workspace .journal-apply-bar .journal-actions{margin:0;align-items:stretch}#journal-workspace .journal-apply-help{font-size:11px;color:#8a7457;margin:8px 0 0}
 .journal-existing-choice{display:grid;gap:8px;background:#f0e7d3;border:1px solid #d8c29c;border-radius:8px;padding:13px;margin:14px 0;color:#715a3e;font-size:12px}.journal-existing-choice select{padding:9px;border:1px solid #c6ad81;border-radius:6px;background:#fffaf0;color:#493a27;font:inherit}.journal-context-label{padding:9px 12px;background:#e8eddf;border-left:3px solid #9faa86;color:#566547;font-size:12px}
 @media(max-width:420px){#journal-workspace{padding:18px 14px}.journal-view-header h2{font-size:24px}.journal-archive .journal-actions{flex-direction:column;align-items:stretch}.journal-empty-state{padding:20px 12px}}
`;
document.head.appendChild(journalPolish);
const shelfToolbar = document.createElement('div');
shelfToolbar.className = 'journal-shelf-toolbar';
shelfToolbar.innerHTML = `<header class="shelf-intro"><div><p class="shelf-eyebrow">A place for every possibility</p><h1>Your story cabinet</h1><p>Keep your characters close. See where one small change takes them.</p></div><button class="shelf-create" type="button" onclick="openNewNbModal()">＋ Start a new notebook</button></header><div class="journal-tools shelf-find"><span class="shelf-search-mark" aria-hidden="true">⌕</span><input id="shelf-search" aria-label="Search notebooks" placeholder="Find a story…"><select id="shelf-filter" aria-label="Filter category"></select><details class="shelf-organize"><summary>Organize & restore</summary><div class="shelf-organize-content"><p>Arrange your cabinet</p><div class="journal-tools"><input id="category-name" placeholder="New category name" aria-label="New category name"><button id="category-add">Add category</button></div><label><input id="shelf-include-manual" type="checkbox">Include manually organized books</label><div class="journal-tools"><button id="shelf-suggest">Suggest categories</button><button id="shelf-undo">Undo organization</button><button id="shelf-restore">Restore project</button></div></div></details><input id="project-restore" type="file" accept=".zip" hidden></div><div id="shelf-plan" class="journal-shelf-preview"></div>`;
document.querySelector('.bookcase-wrap').prepend(shelfToolbar);
const nodePanel = document.createElement('div');
nodePanel.id = 'panel-journal'; nodePanel.className = 'panel';
nodePanel.innerHTML = `<div class="journal-tools"><button id="node-new">+ Story node / scene</button><button id="project-export">Export project ZIP</button><button id="text-export">Export text and notes</button><button id="reading-toggle">Reading text size</button><button id="motion-toggle">Reduce motion</button></div><div id="journal-node-list"></div><div id="journal-node-editor"></div><h3>Source materials and story stages</h3><div id="journal-asset-list"></div><h3>Notebook tags</h3><div class="journal-tools"><input id="journal-tags" placeholder="fantasy, mystery, in progress" aria-label="Notebook tags"><button id="tags-save">Save tags</button></div>`;
document.querySelector('.page-content').appendChild(nodePanel);
const nodeTab = document.createElement('button');
nodeTab.type='button'; nodeTab.className='page-tab'; nodeTab.dataset.panel='journal'; nodeTab.textContent='Nodes & Sources';
nodeTab.addEventListener('click', () => switchTab('journal'));
$j('page-tabs-bar').appendChild(nodeTab);
const side = document.createElement('div');side.className='journal-side-work';
side.innerHTML = `<div id="journal-tabs"><button data-jtab="chat">Chat</button><button data-jtab="review" class="active">Review Changes</button><button data-jtab="compare">Compare IFs</button><button data-jtab="images">Images & Covers</button><button data-jtab="history">History & Recovery</button></div><div id="journal-notice" role="status" aria-live="polite"></div><div id="journal-workspace"></div>`;
document.querySelector('.ai-sidebar').appendChild(side);
let journalTab = 'review';
$j('ai-sidebar-inner').style.display='none';
$j('journal-tabs').addEventListener('click', event => {
  const button=event.target.closest('[data-jtab]'); if(!button)return;
  journalTab=button.dataset.jtab;
  $j('ai-sidebar-inner').style.display=journalTab==='chat'?'flex':'none';
  document.querySelectorAll('[data-jtab]').forEach(b=>b.classList.toggle('active',b===button));
  renderJournal();
});

async function refreshJournal() {
  if (!currentNb) return;
  const book=currentNb;
  const wlId = currentJournalWlId();  // snapshot at call time
  const data=await japi(jpathWl());
  if(currentNb!==book)return;
  // Safety: if the worldline changed while the request was in flight, discard
  if(wlId !== currentJournalWlId())return;
  journalState=data;
  renderJournal(); renderNodes(); renderCreationHome();
}
const legacyOpenNotebook = openNb;
openNb = async function(id) {
  if(journalMutationBusy || nodeDraftDirty || tagDraftDirty || assetDrafts.size || answerDrafts.size){jstatus('Save or cancel your current edits first.',true);return;}
  journalOpening=true;
  try{await legacyOpenNotebook(id);}finally{journalOpening=false;}
  if(!currentNb || currentNb.id!==id)return;
  assetDrafts.clear();nodeDraftDirty=false;tagDraftDirty=false;$j('journal-node-editor').replaceChildren();
  journalState=null;jstatus('');
  focusedJourney=null;discussionHandoff=false;
  await guarded(restoreLineView);
};
// Reload the open line's journal, chat, reading position and running task.
async function restoreLineView(){
  const book=currentNb;
  await refreshJournal();
  if(currentNb!==book||!journalState)return;
  $j('ai-messages').replaceChildren();
  chatHistory=[];
  for(const message of journalState.messages){appendAiMsg(message.role,message.content);chatHistory.push({role:message.role,content:message.content});}
  chatHistory=chatHistory.slice(-12);
  const position=journalState.position||{};
  if(position.panel){journalOpening=true;try{switchTab(position.panel);}finally{journalOpening=false;}}
  else {journalOpening=true;try{switchTab('home');}finally{journalOpening=false;}}
  if(position.scroll){const target=$j(position.panel==='synopsis'?'synopsis-text':'body-text');target.scrollTop=position.scroll;}
  const running=journalState.tasks.find(t=>['queued','running'].includes(t.status));
  if(running)pollTask(running.id,currentNb);
}
const legacyGoShelf=goShelf;
goShelf=async function(){if(journalMutationBusy||nodeDraftDirty||tagDraftDirty||assetDrafts.size||answerDrafts.size){jstatus('Save or cancel your current edits first.',true);return;}journalTask=null;await legacyGoShelf();};
const previewSwitchWorldline=switchWorldline;
switchWorldline=async function(wl,options={}){
  if(!options.skipSave&&(journalMutationBusy||nodeDraftDirty||tagDraftDirty||assetDrafts.size||answerDrafts.size)){jstatus('Save or cancel your current edits before switching worlds.',true);return false;}
  const switched=await previewSwitchWorldline(wl,options);if(!switched)return false;
  // The previous line's task tracking, drafts and focus end here; its server
  // records stay on that line and reappear when the author returns.
  journalTask=null;journalState=null;focusedJourney=null;journalDraftFields={};discussionHandoff=false;journalRenderedFor=null;
  assetDrafts.clear();nodeDraftDirty=false;$j('journal-node-editor').replaceChildren();jstatus('');
  await guarded(restoreLineView);
  return true;
};
window.addEventListener('beforeunload',event=>{if(nodeDraftDirty||tagDraftDirty||assetDrafts.size||answerDrafts.size||journalMutationBusy){event.preventDefault();event.returnValue='';}});
async function reloadSavedNotebook() {
  // Reload the line that is open, never the original world by default.
  const book=currentNb,line=typeof currentWl!=='undefined'?currentWl:null;
  const loaded=await fetchLineNotebook(book.id,line?line.id:null);
  if(currentNb!==book)return;
  currentNb=loaded.notebook;if(loaded.lines.length){_worldlines=loaded.lines;currentWl=loaded.line;}
  editRevision=savedRevision=0;renderNb();await refreshJournal();
}
async function mutateWork(action) {
  if(journalMutationBusy)return;
  if(nodeDraftDirty)throw new Error('Save or cancel the node draft first.');
  journalMutationBusy=true;
  const inputs=Array.from(document.querySelectorAll('#notebook-screen input,#notebook-screen textarea,#notebook-screen button'));
  const disabled=inputs.map(el=>el.disabled);inputs.forEach(el=>el.disabled=true);
  try{if(!(await flushSave()))throw new Error('Save failed. Your edits are still here.');await action();await reloadSavedNotebook();}
  finally{journalMutationBusy=false;inputs.forEach((el,i)=>el.disabled=disabled[i]);}
}

function renderJournal() {
  // Unsent form text belongs to the notebook object of one line.
  if(journalRenderedFor===currentNb){
    document.querySelectorAll('#journal-workspace input,#journal-workspace textarea,#journal-workspace select').forEach(el=>{
      const key=el.id || (el.dataset.afterProposal ? el.dataset.afterProposal+'/'+el.dataset.changeId : null);
      if(key)journalDraftFields[key]={value:el.value,checked:el.checked};
    });
  }else{journalDraftFields={};reviewToken=null;activeIssueKey=null;journalRenderedFor=currentNb;}
  renderJournalContent();
  document.querySelectorAll('#journal-workspace input,#journal-workspace textarea,#journal-workspace select').forEach(el=>{
    const key=el.id || (el.dataset.afterProposal ? el.dataset.afterProposal+'/'+el.dataset.changeId : null);
    if(key&&journalDraftFields[key]){el.value=journalDraftFields[key].value;if(el.type==='checkbox')el.checked=journalDraftFields[key].checked;}
  });
}
function renderJournalContent() {
  const container=$j('journal-workspace');
  if(!journalState||!currentNb){container.textContent='Open a notebook to continue.';return;}
  if(journalTab==='chat'){container.innerHTML='<p class="journal-muted">Explore ideas here. When you choose a direction, carry this discussion into a proposal for your approval.</p><button type="button" class="journal-button-primary" data-jaction="discussion-handoff">Prepare changes from this discussion</button>';return;}
  if(journalTab==='images'){renderImages();return;}
  if(journalTab==='history'){renderHistory();return;}
  if(journalTab==='compare'){renderCompare();return;}
  const nodes=journalState.snapshot.nodes;
  container.innerHTML=`<h3>Review connected story changes</h3><p class="journal-muted">Check sources and compare changes before applying them. Your saved story changes only after confirmation. Use the worldline switcher above to work on a different IF.</p><div class="journal-form"><label>What would you like to change?<textarea id="review-request" placeholder="Revise a character, check the plot, or extract details from an imported draft..."></textarea></label><label>Character to develop<select id="review-character"><option value="">Auto-match confirmed names</option>${currentNb.characters.map(c=>`<option value="${c.id}">${esc(c.name)}</option>`).join('')}</select></label><label>Story node<select id="review-node"><option value="">Entire current worldline</option>${nodes.map(n=>`<option value="${n.id}">${esc(n.title)}</option>`).join('')}</select></label><label><input id="review-node-only" type="checkbox">Review only this node and its linked sources</label><label><input id="review-write-only" type="checkbox">Propose edits only to this node</label><div class="journal-actions"><button data-jaction="review-start">Generate proposal</button><button data-jaction="review-cancel" ${journalTask?'':'disabled'}>Cancel generation</button></div></div><div id="proposal-list"></div>`;
  const draft=journalState.draft||{};
  if($j('review-request')){
    $j('review-request').value=draft.message||'';
    $j('review-node').value=draft.node_id||'';
    $j('review-character').value=draft.target_character_id||'';
    $j('review-node-only').checked=draft.scope==='node';
    $j('review-write-only').checked=!!draft.write_node_only;
    discussionHandoff=!!draft.from_discussion;
  }
  const pending=journalState.tasks.find(t=>['queued','running'].includes(t.status));
  if(pending){$j('review-request').value=pending.request.message;jstatus('Checking connected sources for this worldline. Your saved work is unchanged.');}
  const latest=journalState.proposals.find(p=>p.data._journey_id&&!['superseded','rejected','undone'].includes(p.status));
  if(focusedJourney===null&&latest)focusedJourney=latest.data._journey_id;
  const steps=document.createElement('div');steps.className='creation-progress';
  const thisTask=journalState.proposals.filter(inFocusedJourney);
  const ready=thisTask.some(p=>p.status==='pending'&&(p.data.changes||[]).length);
  const accepted=thisTask.some(p=>['applied','partially_applied'].includes(p.status));
  steps.innerHTML=`<span class="${!pending&&!ready&&!accepted?'current':''}">1 · Explore</span><span class="${pending?'current':''}">2 · Check connections</span><span class="${ready?'current':''}">3 · Your decision</span><span class="${accepted?'current':''}">4 · Continue writing</span>`;
  container.prepend(steps);
  const issueView=renderIssueWorkspace();
  const current=thisTask.filter(p=>['pending','partially_applied'].includes(p.status)&&
    (p.data._resolves ? issueIdentity(p.data._resolves)===activeIssueKey && activeIssueState()?.result_proposal_id===p.id && ['needs_input','awaiting_approval'].includes(activeIssueState()?.status) : (p.data.changes||[]).length));
  const history=journalState.proposals.filter(p=>!current.includes(p));
  const saved=thisTask.find(p=>['applied','partially_applied'].includes(p.status));
  const outcome=saved?`<section class="journal-current-issue"><h4>${saved.status==='applied'?'Your work has moved forward':'Selected changes saved'}</h4><p>${saved.status==='applied'?'The accepted records are saved. Remaining questions and artwork notes stay open until addressed.':'Some ideas remain unapplied. They are preserved in this task.'}</p><div class="journal-actions"><button data-jaction="return-to-work">Return to your work</button><button data-jaction="history-review-task" data-id="${saved.id}">View this development</button></div></section>`:'';
  $j('proposal-list').innerHTML=outcome+issueView+current.map(p=>renderProposal(p,!p.data._resolves)).join('')+
    (history.length?`<details class="journal-proposal-history"><summary>Earlier proposals (${history.length})</summary>${history.map(renderProposalSummary).join('')}</details>`:'')+
    (!journalState.proposals.length?'<p class="journal-blank">No proposals yet. You can chat or keep editing your story.</p>':'');
}
function issueIdentity(issue){return `${issue.proposal_id}:${issue.kind}:${issue.index}`;}
function inFocusedJourney(p){return !focusedJourney||p.data._journey_id===focusedJourney||focusedJourney==='proposal:'+p.id||focusedJourney==='proposal:'+p.data._resolves?.proposal_id;}
function issueList(){
  return journalState.proposals.filter(p=>inFocusedJourney(p)&&!p.data._resolves&&!['rejected','undone','superseded'].includes(p.status)).flatMap(p=>
    ['questions','unresolved'].flatMap(kind=>(p.data[kind]||[]).map((text,index)=>({proposal_id:p.id,kind,index,text,
      state:p.data._issue_states?.[`${kind}:${index}`]||{status:'open'},proposal:p}))));
}
function activeIssueState(){return issueList().find(issue=>issueIdentity(issue)===activeIssueKey)?.state;}
function renderIssueWorkspace(){
  const items=issueList(),open=items.filter(i=>!['deferred','resolved'].includes(i.state.status)),later=items.filter(i=>i.state.status==='deferred'),resolved=items.filter(i=>i.state.status==='resolved');
  let current=items.find(i=>issueIdentity(i)===activeIssueKey&&i.state.status!=='deferred');
  if(!current){current=open[0];activeIssueKey=current?issueIdentity(current):null;}
  if(!items.length)return '';
  const mini=i=>`<div class="journal-issue-summary"><p>${esc(i.text)}</p>${i.state.explanation?`<small>${esc(i.state.explanation)}</small>`:''}<button type="button" data-jaction="issue-resume" data-issue="${issueIdentity(i)}">${i.state.status==='resolved'?'Check again':'Resume'}</button></div>`;
  let card='';
  if(current){
    const i=current,key=issueIdentity(i),state=i.state,legacy=/character.{0,80}(?:path|target).{0,80}(?:not available|not exposed)|must.{0,30}Add Character|writable_targets/i.test(i.text),discussion=answerDrafts.get(i.proposal_id)||i.proposal.data._discussion||{answers:[]};
    const result=journalState.proposals.find(p=>p.id===state.result_proposal_id);
    const awaiting=result&&result.status==='pending'&&['needs_input','awaiting_approval'].includes(state.status);
    const answer=i.kind==='questions'?(discussion.answers[i.index]||''):'';
    card=`<section class="journal-current-issue"><div class="journal-item-heading"><span class="journal-eyebrow">ONE THING AT A TIME</span><span class="journal-status">${state.status==='resolved'?'Resolved':awaiting?'Your decision needed':'Ready to check'}</span></div><h4>${legacy?'Check and complete the saved character profile':esc(i.text)}</h4>${legacy?`<p class="journal-muted">An earlier AI reply reported a limitation. This is a historical note, not the current capability status. Resolve will check your saved character and missing profile details.</p><details class="journal-unresolved"><summary>Earlier AI message</summary><p>${esc(i.text)}</p></details>`:''}
      ${state.explanation?`<p class="journal-muted">${esc(state.explanation)}</p>`:'<p class="journal-muted">Resolve asks the agent to check saved records and help with this item. Nothing is added without your approval.</p>'}
      ${(state.evidence||[]).map(e=>`<blockquote>${esc(e.quote)} <button class="journal-source-link" data-source="${esc(e.source)}">View saved source</button></blockquote>`).join('')}
      ${state.status!=='resolved'&&!awaiting&&i.kind==='questions'?`<label for="answer-${i.proposal_id}-${i.index}">Your answer (optional before checking)</label><textarea id="answer-${i.proposal_id}-${i.index}" data-answer-proposal="${i.proposal_id}" data-question-index="${i.index}" placeholder="Answer here, or let the agent check existing records first...">${esc(answer)}</textarea><p id="answer-status-${i.proposal_id}" class="journal-answer-status" role="status"></p>`:answer?`<p class="journal-saved-answer">Your earlier answer: ${esc(answer)}</p>`:''}
      ${discussion.note?`<p class="journal-muted">${esc(discussion.note)}</p>`:''}
      <div class="journal-actions">${state.status==='resolved'?`<button class="journal-button-primary" data-jaction="issue-next">${open.length?`Next issue (${open.length})`:'Finish'}</button>`:awaiting?'<span class="journal-muted">Continue with the question or proposed edits below.</span>':`<button type="button" class="journal-button-primary" data-jaction="issue-resolve" data-issue="${key}" ${journalTask||reviewStarting?'disabled':''}>Resolve with AI</button>`}
      ${state.status!=='resolved'?`<button type="button" data-jaction="issue-later" data-issue="${key}">Later</button>`:''}</div></section>`;
  }else card='<div class="journal-empty-compact"><h4>No active issues</h4><p>Deferred ideas stay below until you choose to resume them.</p></div>';
  return `<section class="journal-issue-workspace"><div class="journal-section-heading"><h3>Work through your ideas</h3><span class="journal-count">${open.length}</span></div>${card}
    ${later.length?`<details class="journal-later"><summary>Later (${later.length})</summary>${later.map(mini).join('')}</details>`:''}
    ${resolved.length?`<details class="journal-later"><summary>Resolved (${resolved.length})</summary>${resolved.map(mini).join('')}</details>`:''}</section>`;
}
function proposalStateSummary(p){
  const count=(p.data.changes||[]).length;
  if(!count)return p.data.reply||'';
  if(p.status==='pending')return `${count} proposed change${count===1?'':'s'} ready for review. Nothing has been saved to your story.`;
  if(p.status==='applied')return 'You approved and saved this development. Open it to revisit the changes.';
  if(p.status==='partially_applied')return 'Selected changes were saved. Remaining ideas still need review.';
  if(p.status==='undone')return 'These changes were undone. The earlier saved state was restored.';
  if(p.status==='rejected')return 'This proposal was dismissed without applying it.';
  return 'An earlier proposal. Check its status before continuing.';
}
function renderProposalSummary(p){
  const d=p.data,answers=d._discussion?.answers||[];
  return `<article class="journal-proposal-summary"><div class="journal-item-heading"><span class="journal-status">${p.status==='superseded'?'Replaced by a newer proposal':historyStatus(p.status)}</span><time>${esc(p.created_at||'')}</time></div><p>${esc(proposalStateSummary(p))}</p>
    ${(d.questions||[]).map((q,index)=>`<p><strong>${esc(q)}</strong>${answers[index]?`<br>${esc(answers[index])}`:''}</p>`).join('')}
    ${(d.unresolved||[]).map((text,index)=>`<p class="journal-muted">${esc(text)} · ${esc(d._issue_states?.[`unresolved:${index}`]?.status||'Recorded')}</p>`).join('')}</article>`;
}
async function resolveIssue(key){
  await ensureWorkflowServer();
  if(reviewStarting||journalTask)throw new Error('Finish or cancel the current check first.');
  const issue=issueList().find(i=>issueIdentity(i)===key);if(!issue)throw new Error('Issue not found.');
  const book=currentNb;
  reviewStarting=true;
  try{
    if(issue.kind==='questions'&&$j(`answer-${issue.proposal_id}-${issue.index}`))await saveProposalAnswers(issue.proposal_id);
    if(!(await flushSave()))throw new Error('Save your work before checking this issue.');
    if(currentNb!==book)return;
    const signature=JSON.stringify({key,version:journalState.version,revision:issue.state.revision||0,discussion:issue.proposal.data._discussion});
    if(issueRequestTokens.get(key)?.signature!==signature)issueRequestTokens.set(key,{signature,id:crypto.randomUUID().replace(/-/g,'')});
    const result=await japi(jpath('tasks'),{proposal_id:issue.proposal_id,target_character_id:$j('review-character')?.value||null,resolve_issue:{kind:issue.kind,index:issue.index},request_id:issueRequestTokens.get(key).id});
    if(currentNb===book){activeIssueKey=key;jstatus('Checking this issue against saved records...');await pollTask(result.task_id,book);}
  }finally{reviewStarting=false;if(currentNb===book)renderJournal();}
}
async function setIssueAside(key,action){
  const issue=issueList().find(i=>issueIdentity(i)===key);if(!issue)throw new Error('Issue not found.');
  if(issue.kind==='questions'&&$j(`answer-${issue.proposal_id}-${issue.index}`))await saveProposalAnswers(issue.proposal_id);
  await japi(jpath(`proposals/${issue.proposal_id}/issue`),{kind:issue.kind,index:issue.index,action});
  activeIssueKey=action==='resume'?key:null;
  await refreshJournal();jstatus(action==='defer'?'Saved for later. The agent will not keep asking about it.':'Issue resumed. Choose Resolve when you are ready.');
}
function proposalSourceName(id){
  if(id==='request')return 'Your request';
  if(id==='body')return 'Story';
  if(id==='synopsis')return 'Synopsis';
  const snapshot=journalState.snapshot;
  for(const kind of ['characters','worlds','nodes','assets']){
    const item=(snapshot[kind]||[]).find(row=>row.id===id);
    if(item)return item.name||item.title||item.filename||'Linked source';
  }
  return 'Linked source';
}
function proposalTargetLabel(path){
  if(path==='body')return 'Story';
  if(path==='synopsis')return 'Synopsis';
  const [kind,id,field]=path.split('/');
  const fields={name:'Name',description:kind==='characters'?'Character profile':'Description',title:'Title',text:'Scene text',notes:'Notes',status:'Status',stage:'Story stage'};
  return `${proposalSourceName(id)} · ${fields[field]||'Details'}`;
}
function proposalApplyLabel(changes){
  if(changes.length&&changes.every(c=>c.op==='create_character'))return 'Create selected characters';
  const ids=new Set(changes.map(c=>c.path?.split('/')).filter(parts=>parts?.[0]==='characters').map(parts=>parts[1]));
  if(ids.size===1&&changes.every(c=>c.path?.startsWith('characters/'))){
    const character=currentNb.characters.find(c=>c.id===[...ids][0]);
    if(character)return `Apply to ${character.name}`;
  }
  return 'Apply selected changes';
}
function renderProposal(p,hideQuestions=false){
  const d=p.data, onlyCreates=(d.changes||[]).length>0&&(d.changes||[]).every(c=>c.op==='create_character'), expired=p.base_version!==journalState.version&&!onlyCreates;
  const changes=d.changes||[],questions=hideQuestions?[]:(d.questions||[]),discussion=answerDrafts.get(p.id)||d._discussion||{answers:[],note:''};
  const editable=['pending','partially_applied'].includes(p.status);
  const status=p.status==='pending'?(changes.length?'Awaiting your approval':'More details needed'):p.status==='superseded'?'Replaced by a newer proposal':historyStatus(p.status);
  const questionFields=questions.map((q,index)=>`<div class="journal-question"><label for="answer-${p.id}-${index}"><span class="journal-question-number">${index+1}</span>${esc(q)}</label><textarea id="answer-${p.id}-${index}" data-answer-proposal="${p.id}" data-question-index="${index}" placeholder="Your answer, or leave open for now..." ${editable?'':'readonly'}>${esc(discussion.answers[index]||'')}</textarea></div>`).join('');
  const feedback=editable?`<section class="journal-discussion" aria-label="Proposal discussion"><h4>${questions.length?'Your answers':'Refine this proposal'}</h4><p class="journal-muted">Reply below. Your answers update the proposal, not your saved story.</p>${questionFields}<label class="journal-feedback-label" for="feedback-${p.id}">Anything else to add?</label><textarea id="feedback-${p.id}" data-feedback-proposal="${p.id}" placeholder="Add context, correct a detail, or suggest another direction...">${esc(discussion.note||'')}</textarea><div class="journal-actions"><button type="button" data-jaction="answers-save" data-id="${p.id}">Save answers</button><button type="button" class="journal-button-primary" data-jaction="answers-submit" data-id="${p.id}" ${journalTask?'disabled':''}>Submit answers &amp; update proposal</button></div><p id="answer-status-${p.id}" class="journal-answer-status" role="status"></p></section>`:questionFields;
  const creationBlocked=changes.some(c=>c.op==='create_character'&&(['unnamed','unknown','new character','character name','untitled'].includes(c.after.name.trim().toLowerCase())||currentNb.characters.some(existing=>existing.name.trim().toLowerCase()===c.after.name.trim().toLowerCase())));
  const reuse=changes.some(c=>c.op==='create_character')&&currentNb.characters.length?`<div class="journal-existing-choice"><p>Already added this person? Update the saved profile instead of creating another character.</p><label for="reuse-${p.id}">Existing character</label><select id="reuse-${p.id}">${currentNb.characters.map(c=>`<option value="${c.id}">${esc(c.name)}</option>`).join('')}</select><button type="button" data-jaction="proposal-use-existing" data-id="${p.id}">Prepare edits for this character</button></div>`:'';
  const applyLabel=proposalApplyLabel(changes);
  const hasEdits=p.status==='pending'&&changes.length>0;
  const imageCandidates=journalState.images.filter(i=>i.status==='candidate'&&i.kind!=='reference');
  return `<article class="journal-card journal-proposal ${p.status==='pending'?'journal-pending':''}"><div class="journal-item-heading"><span class="journal-status">${status}</span><small>Suggestions only · Nothing saved automatically</small></div>${expired&&editable?'<p class="journal-task-error">Sources have changed. Submit your answers to generate a fresh proposal.</p>':''}${hasEdits?`<p class="journal-approval-note" role="note">${d._resolves?'AI check complete. ':''}Review the changes below, then click <strong>${esc(applyLabel)}</strong> to save them to your notebook. Your saved text is unchanged until you apply.</p><details class="journal-ai-notes"><summary>AI explanation of the proposed changes</summary><p class="journal-muted">This is draft wording, not a save confirmation. The status above shows whether changes were applied.</p>`:''}<p>${esc(d.reply)}</p>${d._target_character?`<p class="journal-context-label">Using saved profile: <strong>${esc(d._target_character.name)}</strong></p>`:''}
    ${(d.review||[]).map(r=>`<p><button class="journal-source-link" data-source="${esc(r.source)}">${esc(proposalSourceName(r.source))}</button> ${esc(r.finding)}</p>`).join('')}${hasEdits?'</details>':''}${reuse}
    ${d._borrow?`<p class="journal-context-label">Borrowed from <strong>${esc(d._borrow.source_name)}</strong> into <strong>${esc(d._borrow.target_name)}</strong>. ${esc(d._borrow.source_name)} is not changed. To borrow something else, compare the worldlines again.</p>`:questions.length?feedback:`<details class="journal-unresolved"><summary>Add feedback or request a revision</summary>${feedback}</details>`}
    ${renderReviewCoverage(d)}${changes.map(c=>renderProposalChange(c,p)).join('')}
    ${!hideQuestions&&(d.unresolved||[]).length?`<details class="journal-unresolved"><summary>Still to resolve (${d.unresolved.length})</summary>${d.unresolved.map(item=>`<p>${esc(item)}</p>`).join('')}</details>`:''}
    ${p.status==='pending'&&changes.length?`${imageCandidates.length?`<fieldset><legend>Optional image candidates</legend>${imageCandidates.map(i=>`<label><input type="checkbox" data-proposal-image="${p.id}" value="${i.id}">${esc(i.kind)} <a href="${jpath('images/'+i.id)}" target="_blank" rel="noopener">Preview candidate</a></label>`).join('')}</fieldset>`:''}<div class="journal-apply-bar"><div class="journal-actions"><button class="journal-button-primary" data-jaction="proposal-apply" data-id="${p.id}" ${expired||creationBlocked?'disabled':''}>${esc(applyLabel)}</button><button data-jaction="proposal-save" data-id="${p.id}" ${expired?'disabled':''}>Save draft only</button></div><p class="journal-apply-help">Apply saves your edits and updates the selected notebook records. Save draft only keeps the proposal for later.</p></div>`:''}
    ${p.status==='pending'?`<div class="journal-actions"><button data-jaction="proposal-reject" data-id="${p.id}">Dismiss proposal</button></div>`:''}
    ${p.status==='partially_applied'?'<p class="journal-muted">Selected changes were applied. Use the feedback above to revisit the remaining ideas.</p>':''}
  </article>`;
}
function renderProposalChange(change,proposal){
  const disabled=proposal.status==='pending'?'':'disabled';
  const choice=`<input type="checkbox" data-select-proposal="${proposal.id}" value="${esc(change.id)}" checked ${disabled}>`;
  const reason=`${change.reason?`<p class="journal-change-reason">${esc(change.reason)}</p>`:''}<small class="journal-change-meta">Sources: ${change.sources.map(id=>esc(proposalSourceName(id))).join(', ')}${(change.depends_on||[]).length?` · Apply together with: ${change.depends_on.map(id=>esc(proposalTargetLabel(proposal.data.changes.find(c=>c.id===id)?.path||''))).join(', ')}`:''}</small>`;
  if(change.op==='create_character'){
    const prefix=`create-${proposal.id}-${encodeURIComponent(change.id)}`;
    return `<section class="journal-character-draft"><div class="journal-item-heading"><label>${choice} New character</label><span class="journal-status">${proposal.status==='pending'?'Draft · not created yet':historyStatus(proposal.status)}</span></div>${reason}<div class="journal-form"><label for="${prefix}-name">Name<input id="${prefix}-name" data-create-proposal="${proposal.id}" data-change-id="${esc(change.id)}" data-character-field="name" maxlength="200" value="${esc(change.after.name)}" ${disabled}></label><label for="${prefix}-description">Character profile<textarea id="${prefix}-description" data-create-proposal="${proposal.id}" data-change-id="${esc(change.id)}" data-character-field="description" ${disabled}>${esc(change.after.description)}</textarea></label></div><p class="journal-muted">${proposal.status==='pending'?'Edit this draft, then apply it to add the character to Characters. No existing character will be replaced.':proposal.status==='applied'||proposal.status==='partially_applied'?'Check Characters for the accepted profile.':'This draft does not create a character.'}</p></section>`;
  }
  if(change.op==='create_world'||change.op==='create_node'){
    const scene=change.op==='create_node', label=scene?'New scene / event':'New world note';
    const fields=scene?{title:'Title',text:'Scene / state',stage:'Story stage',notes:'Open ideas / reasons'}:{name:'Name',description:'World rule / description'};
    const prefix=`create-${proposal.id}-${encodeURIComponent(change.id)}`;
    return `<section class="journal-character-draft"><label class="journal-change-select">${choice}${label}</label><p class="journal-muted">Draft only. This becomes part of your work after approval.</p>${reason}${Object.entries(fields).map(([key,label])=>`<label class="journal-change-field">${label}<textarea id="${prefix}-${key}" data-create-proposal="${proposal.id}" data-change-id="${esc(change.id)}" data-character-field="${key}" ${disabled}>${esc(change.after[key]||'')}</textarea></label>`).join('')}${scene?`<p class="journal-muted">Linked to: ${(change.after.refs||[]).map(id=>esc(proposalSourceName(id))).join(', ')||'No existing objects'}</p>`:''}</section>`;
  }
  const title=proposalTargetLabel(change.path), fieldId=`after-${proposal.id}-${encodeURIComponent(change.id)}`;
  return `<section class="journal-change"><label class="journal-change-select">${choice}<span>${esc(title)}</span></label>${reason}<div class="journal-change-field"><span>Currently saved</span><pre>${esc(change.before||'(Empty)')}</pre></div><label class="journal-change-field" for="${fieldId}"><span>Proposed text · you can edit before applying</span><textarea id="${fieldId}" aria-label="Proposed text for ${esc(title)}" data-after-proposal="${proposal.id}" data-change-id="${esc(change.id)}" ${disabled}>${esc(change.after)}</textarea></label></section>`;
}
function collectProposalChanges(id){
  const edits=Array.from(document.querySelectorAll(`[data-after-proposal="${id}"]`)).map(el=>({id:el.dataset.changeId,after:el.value}));
  const created=new Map();
  for(const field of document.querySelectorAll(`[data-create-proposal="${id}"]`)){
    if(!created.has(field.dataset.changeId)){
      const original=journalState.proposals.find(p=>p.id===id)?.data.changes.find(c=>c.id===field.dataset.changeId);
      created.set(field.dataset.changeId,{id:field.dataset.changeId,after:{...(original?.after||{})}});
    }
    created.get(field.dataset.changeId).after[field.dataset.characterField]=field.value;
  }
  return edits.concat(Array.from(created.values()));
}
function updateCreationButton(id){
  const proposal=journalState?.proposals.find(p=>p.id===id);if(!proposal||proposal.status!=='pending')return;
  const edits=collectProposalChanges(id);
  const names=currentNb.characters.map(c=>c.name.normalize('NFKC').trim().toLowerCase());
  const blocked=edits.some(edit=>{
    if(typeof edit.after!=='object')return false;
    const change=proposal.data.changes.find(c=>c.id===edit.id);
    if(change?.op!=='create_character')return !(edit.after.name||edit.after.title||'').trim();
    return !edit.after.name?.trim()||['unnamed','unknown','new character','character name','untitled'].includes(edit.after.name.trim().toLowerCase())||names.includes(edit.after.name.normalize('NFKC').trim().toLowerCase());
  });
  const onlyCreates=proposal.data.changes.length>0&&proposal.data.changes.every(c=>c.op==='create_character');
  const apply=document.querySelector(`[data-jaction="proposal-apply"][data-id="${id}"]`);
  if(apply)apply.disabled=blocked||(!onlyCreates&&proposal.base_version!==journalState.version)||journalMutationBusy;
}
const answerDrafts=new Map();
const answerDraftTimers=new Map();
const followupTokens=new Map();
const answerSaveQueues=new Map();
function proposalAnswers(id){
  const proposal=journalState.proposals.find(p=>p.id===id);
  const previous=answerDrafts.get(id)||proposal.data._discussion||{answers:[],note:''};
  return {answers:(proposal.data.questions||[]).map((_,index)=>$j(`answer-${id}-${index}`)?.value??previous.answers[index]??''),note:$j(`feedback-${id}`)?.value??previous.note??''};
}
async function saveProposalAnswers(id,payload=proposalAnswers(id),book=currentNb){
  clearTimeout(answerDraftTimers.get(id));
  const url=`/api/notebooks/${book.id}/journal/proposals/${id}/answers`;
  const previous=answerSaveQueues.get(id)||Promise.resolve();
  const save=previous.catch(()=>{}).then(()=>japi(url,payload));
  answerSaveQueues.set(id,save);
  try{
    const result=await save;
    if(JSON.stringify(answerDrafts.get(id))===JSON.stringify(payload))answerDrafts.delete(id);
    if(currentNb===book){const proposal=journalState.proposals.find(p=>p.id===id);if(proposal)proposal.data._discussion=result.discussion;const status=$j(`answer-status-${id}`);if(status)status.textContent=answerDrafts.has(id)?'Saving latest answers...':'Answers saved. Your story is unchanged.';}
    return payload;
  }catch(error){if(currentNb===book&&$j(`answer-status-${id}`))$j(`answer-status-${id}`).textContent='Could not save answers. Your text is still here; try Save answers again.';throw error;}
}
async function submitProposalAnswers(id){
  await ensureWorkflowServer();
  if(reviewStarting||journalTask)throw new Error('A generation is already running. Wait or cancel it first.');
  const book=currentNb;
  const values=proposalAnswers(id);
  if(!values.answers.some(answer=>answer.trim())&&!values.note.trim())throw new Error('Answer a question or add feedback first.');
  reviewStarting=true;
  try{
    const saved=await saveProposalAnswers(id);
    if(!(await flushSave()))throw new Error('Save your story first. Your answers have been kept.');
    if(currentNb!==book)return;
    const signature=JSON.stringify({...saved,version:journalState.version});
    if(followupTokens.get(id)?.signature!==signature)followupTokens.set(id,{signature,id:crypto.randomUUID().replace(/-/g,'')});
    const result=await japi(jpath('tasks'),{proposal_id:id,request_id:followupTokens.get(id).id});
    if(currentNb===book){jstatus('Updating your proposal with your answers...');await pollTask(result.task_id,book);}
  }finally{reviewStarting=false;if(currentNb===book)renderJournal();}
}

async function pollTask(id, book) {
  journalTask=id;
  try{
  while(currentNb===book&&journalTask===id){
    const result=await japi(`/api/notebooks/${book.id}/journal/tasks/${id}`);
    if(currentNb!==book||journalTask!==id)return;
    const task=result.task;
    if(!['queued','running'].includes(task.status)){
      for(const [proposalId,token] of followupTokens){if(token.id===id)followupTokens.delete(proposalId);}
      for(const [key,token] of issueRequestTokens){if(token.id===id)issueRequestTokens.delete(key);}
      journalTask=null;reviewToken=null;await refreshJournal();
      const finishedProposal=journalState.proposals.find(p=>p.id===task.result?.proposal_id);
      const readyMessage=finishedProposal?.data.changes?.length?`Changes ready for your approval. Use "${proposalApplyLabel(finishedProposal.data.changes)}" to update your saved work.`:'AI check complete. Review the result below.';
      jstatus(task.status==='succeeded'?readyMessage:(task.error||'Generation cancelled.'),task.status==='failed');return;
    }
    jstatus(`Generating proposal (${task.status})... You can cancel or reload this page to resume tracking it.`);
    await new Promise(resolve=>setTimeout(resolve,1200));
  }
  }catch(error){
    if(currentNb===book&&journalTask===id){journalTask=null;jstatus('Connection interrupted. Your task is kept. Open History to resume checking its status.',true);}
    throw error;
  }
}
async function startReview() {
  const book=currentNb,wlId=currentJournalWlId();
  await ensureWorkflowServer();
  const message=$j('review-request').value.trim();if(!message)throw new Error('Describe what you would like to change.');
  const node=$j('review-node').value;
  const scope=$j('review-node-only').checked?'node':'all', writeOnly=$j('review-write-only').checked;
  if((scope==='node'||writeOnly)&&!node)throw new Error('Select a story node first.');
  if(!(await flushSave()))throw new Error('Save your story first.');
  if(currentNb!==book||currentJournalWlId()!==wlId)return;
  const payload={message,node_id:node||null,scope,write_node_only:writeOnly,target_character_id:$j('review-character').value||null,worldline_id:wlId,from_discussion:discussionHandoff,new_journey:true};
  const latest=await japi(jpathWl());
  if(currentNb!==book||currentJournalWlId()!==wlId)return;
  journalState=latest;
  const signature=JSON.stringify({...payload,basis:latest.version});
  if(!reviewToken||reviewToken.signature!==signature)reviewToken={signature,id:crypto.randomUUID().replace(/-/g,'')};
  const result=await japi(jpath('tasks'),{...payload,request_id:reviewToken.id});
  focusedJourney=reviewToken.id;discussionHandoff=false;
  if(currentNb===book)await pollTask(result.task_id,book);
}
function historyStatus(value) {
  const labels={pending:'Pending review',resolved:'Resolved',superseded:'Updated',rejected:'Dismissed',partially_applied:'Partly applied',applied:'Applied',undone:'Undone',queued:'Queued',running:'In progress',succeeded:'Ready to review',failed:'Failed',cancelled:'Cancelled'};
  return labels[value] || 'Recorded';
}
function renderHistory(){
  const batches=journalState.batches, tasks=journalState.tasks;
  const batchCards=batches.map(b=>`<article class="journal-history-item">
    <div class="journal-item-heading"><span class="journal-status" data-status="${esc(b.status)}">${historyStatus(b.status)}</span><time>${esc(b.created_at||'')}</time></div>
    <p class="journal-item-title">${b.data.selected.length} change${b.data.selected.length===1?'':'s'} applied</p>
    ${b.data.remaining.length?`<p class="journal-muted">${b.data.remaining.length} left for a future revision</p>`:''}
    ${b.status==='applied'?`<div class="journal-actions"><button type="button" data-jaction="batch-undo" data-id="${b.id}">Undo changes</button></div>`:''}
  </article>`).join('');
  const taskCards=tasks.map(t=>`<article class="journal-history-item">
    <div class="journal-item-heading"><span class="journal-status" data-status="${esc(t.status)}">${historyStatus(t.status)}</span><time>${esc(t.created_at||'')}</time></div>
    <p class="journal-task-request">${esc(t.request.message)}</p>
    ${t.error?`<p class="journal-task-error">${esc(t.error)}</p>`:''}
    ${['failed','cancelled'].includes(t.status)?`<div class="journal-actions"><button type="button" data-jaction="task-retry" data-id="${t.id}">Edit request &amp; retry</button></div>`:''}
    ${['queued','running'].includes(t.status)?`<button data-jaction="task-resume" data-id="${t.id}">Resume tracking</button>`:''}
    ${t.result?.proposal_id?`<button data-jaction="history-review-task" data-id="${t.result.proposal_id}">Open this creative task</button>`:''}
  </article>`).join('');
  $j('journal-workspace').innerHTML=`<div class="journal-history">
    <header class="journal-view-header"><p class="journal-eyebrow">YOUR NOTEBOOK</p><h2>History &amp; recovery</h2><p>Revisit your revisions and pick up unfinished ideas.</p></header>
    <section class="journal-history-section" aria-labelledby="history-changes-title">
      <div class="journal-section-heading"><h3 id="history-changes-title">Story revisions</h3><span class="journal-count">${batches.length}</span></div>
      ${batchCards||`<div class="journal-empty-state"><span class="journal-empty-icon" aria-hidden="true">↶</span><h4>Your story starts here</h4><p>Changes you accept in Review Changes will appear here, ready to revisit or undo.</p><button type="button" class="journal-button-primary" data-jaction="history-review">Review your story <span aria-hidden="true">→</span></button></div>`}
      ${batches.length?'<p class="journal-footnote">Undo is available while it can preserve your later edits.</p>':''}
    </section>
    <section class="journal-history-section" aria-labelledby="history-tasks-title">
      <div class="journal-section-heading"><h3 id="history-tasks-title">Agent activity</h3><span class="journal-count">${tasks.length}</span></div>
      ${taskCards||'<div class="journal-empty-compact"><h4>No requests yet</h4><p>Your review requests and their progress will be kept here. Failed or cancelled requests can be edited and retried.</p></div>'}
    </section>
    ${journalState.has_archive?`<details class="journal-archive"><summary>Imported project archive</summary><p class="journal-muted">Keep a connection to the original project. Earlier history is read-only.</p><div class="journal-actions"><button type="button" data-jaction="show-archive">View archive details</button><a class="journal-button" href="${jpath('original-archive')}" download>Download original ZIP</a></div><pre id="archive-history" hidden></pre></details>`:''}
  </div>`;
}
function renderImages(){
  $j('journal-workspace').innerHTML=`<h3>Image candidates and covers</h3><p class="journal-muted">Uploaded or generated images remain candidates until you choose Use image. Preview each image: generated edits may alter character features.</p><div class="journal-form"><label>Purpose<select id="candidate-kind"><option value="cover">Notebook cover</option><option value="portrait">Character portrait</option></select></label><label>Character<select id="candidate-character"><option value="">Select a character</option>${currentNb.characters.map(c=>`<option value="${c.id}">${esc(c.name)}</option>`).join('')}</select></label><label>Description, features to preserve, or editing instructions<textarea id="candidate-prompt"></textarea></label><label>Upload a reference image<input id="candidate-file" type="file" accept=".png,.jpg,.jpeg,.webp"></label><div class="journal-actions"><button data-jaction="candidate-upload">Save uploaded candidate</button><button data-jaction="candidate-generate">Generate candidate</button></div></div>${journalState.images.filter(i=>i.status!=='discarded').map(i=>`<article class="journal-card"><h4>${esc(i.kind)} · ${esc(i.status)}</h4><img src="${jpath('images/'+i.id)}" alt="Image candidate"><small>${esc(i.source)}</small><div class="journal-actions">${i.status==='candidate'||!i.is_current?`<button data-jaction="candidate-use" data-id="${i.id}">Use image</button><button data-jaction="candidate-discard" data-id="${i.id}">Discard candidate</button>`:(i.can_undo?`<button data-jaction="candidate-undo" data-id="${i.id}">Undo image (use History to undo a combined batch)</button>`:'<span>Restored accepted image. Original history is read-only.</span>')}<button data-jaction="candidate-edit" data-id="${i.id}">Edit image using the instructions above</button></div></article>`).join('')}`;
  if(!aiImagesConfigured){
    const notice=document.createElement('p');
    notice.className='journal-muted';
    notice.textContent='Image upload is available. Gemini text mode does not generate or edit images.';
    $j('journal-workspace').prepend(notice);
    $j('journal-workspace').querySelectorAll('[data-jaction="candidate-generate"],[data-jaction="candidate-edit"]').forEach(button=>{button.disabled=true;});
  }
}
async function createCandidate(mode,id){
  if(mode!=='upload' && !aiImagesConfigured) throw new Error('Image upload is available. Gemini text mode does not generate or edit images.');
  const body={kind:$j('candidate-kind').value,character_id:$j('candidate-character').value||null,prompt:$j('candidate-prompt').value};
  if(mode==='upload'){
    const file=$j('candidate-file').files[0];if(!file)throw new Error('Select an image.');if(file.size>10*1024*1024)throw new Error('Images must be 10 MB or smaller.');
    body.b64=await new Promise((resolve,reject)=>{const reader=new FileReader();reader.onload=()=>resolve(reader.result.split(',')[1]);reader.onerror=reject;reader.readAsDataURL(file);});
  }
  if(id){const source=journalState.images.find(i=>i.id===id);body.kind=source.kind;body.character_id=source.character_id;body.edit_id=id;}
  const book=currentNb;jstatus('Preparing image candidate. Your current image is unchanged...');
  await japi(jpath('images'),body);
  if(currentNb===book){await refreshJournal();jstatus('Candidate saved. Preview it before choosing Use image.');}
}

// Cross-IF comparison and borrowing. The author chooses both lines; comparing
// changes nothing, borrowing only creates a pending proposal in the target.
let compareState=null;
const COMPARE_LABELS={characters:'Characters',worlds:'World notes',nodes:'Scenes & stages',assets:'Source files'};
const COMPARE_STATUS={same:'Same',different:'Different',only_in_source:'Only in source',only_in_target:'Only in target'};
function renderCompare(){
  const lines=typeof _worldlines!=='undefined'&&Array.isArray(_worldlines)?_worldlines:[];
  const state=compareState&&compareState.book===currentNb?compareState:null;
  const options=selected=>'<option value="">Choose a worldline</option>'+lines.map(w=>`<option value="${esc(w.id)}" ${w.id===selected?'selected':''}>${esc(w.name)}${w.is_origin?' (original)':''}</option>`).join('');
  $j('journal-workspace').innerHTML=`<h3>Compare or borrow between worldlines</h3><p class="journal-muted">Choose both worldlines yourself. Comparing changes nothing. Borrowing prepares a proposal in the target only; the source is never changed.</p>`+
    (lines.length<2?'<p class="journal-blank">Create an IF first, then compare it with another worldline.</p>':
    `<div class="journal-form"><label>Source (read only)<select id="compare-source">${options(state?.source)}</select></label><label>Target (receives a proposal)<select id="compare-target">${options(state?.target)}</select></label><div class="journal-actions"><button type="button" data-jaction="compare-run">Compare</button></div></div>`)+
    '<div id="compare-result"></div>';
  $j('compare-result').innerHTML=state?.result?renderCompareResult(state.result):'';
}
function renderCompareResult(r){
  const field=(label,value)=>`<div class="journal-change-field"><span>${esc(label)}</span><pre>${esc(value||'(Empty)')}</pre></div>`;
  const texts=['synopsis','body'].map(key=>{const t=r.text[key],label=key==='body'?'Story':'Synopsis';
    return `<section class="journal-change"><label class="journal-change-select">${t.borrowable?`<input type="checkbox" data-borrow-kind="${key}">`:''}<span>${label} · ${COMPARE_STATUS[t.status]}</span></label>${t.status==='different'?field(r.source.name,t.source)+field(r.target.name,t.target)+(t.truncated?'<small class="journal-muted">Long text is shortened here; borrowing uses the full saved text.</small>':''):''}</section>`;}).join('');
  const modules=Object.entries(COMPARE_LABELS).map(([kind,label])=>{
    const items=r.modules[kind]||[];
    if(!items.length)return '';
    return `<h4>${label}</h4>`+items.map(item=>{
      const row=item.source||item.target;
      const box=item.borrowable?`<input type="checkbox" data-borrow-kind="${kind}" data-borrow-source="${esc(item.source.id)}"${item.target?` data-borrow-target="${esc(item.target.id)}"`:''}>`:'';
      const matched=item.match==='history'?' · matched by shared history':item.match==='name'?' · matched by identical name':'';
      const action=item.borrowable?(item.target?` · borrowing updates "${esc(item.target.title)}" in ${esc(r.target.name)}`:` · borrowing adds it to ${esc(r.target.name)}`):'';
      const diffs=item.status==='different'?item.differing_fields.map(f=>field(`${r.source.name} · ${f}`,item.source.fields[f])+field(`${r.target.name} · ${f}`,item.target.fields[f])).join(''):'';
      return `<section class="journal-change"><label class="journal-change-select">${box}<span>${esc(row.title||'(untitled)')} · ${COMPARE_STATUS[item.status]}</span></label><small class="journal-change-meta">${matched}${action}</small>${diffs}</section>`;
    }).join('');
  }).join('');
  const any=Object.values(r.text).some(t=>t.borrowable)||Object.values(r.modules).some(items=>items.some(i=>i.borrowable));
  return `<p class="journal-context-label">${esc(r.source.name)} → ${esc(r.target.name)}</p>${r.notes.map(n=>`<p class="journal-muted">${esc(n)}</p>`).join('')}${texts}${modules}`+
    (any?`<div class="journal-apply-bar"><div class="journal-actions"><button type="button" class="journal-button-primary" data-jaction="borrow-run">Borrow selected into ${esc(r.target.name)}</button></div><p class="journal-apply-help">Creates a proposal in ${esc(r.target.name)}. Nothing is saved until you approve it there. ${esc(r.source.name)} is not changed.</p></div>`:'<p class="journal-muted">Nothing here can be borrowed into the target.</p>');
}
async function runCompare(){
  const source=$j('compare-source')?.value,target=$j('compare-target')?.value;
  if(!source||!target)throw new Error('Choose a source and a target worldline.');
  if(source===target)throw new Error('Choose two different worldlines.');
  const book=currentNb;
  if(!(await flushSave()))throw new Error('Save your work first.');
  if(currentNb!==book)return;
  const result=await japi(`/api/notebooks/${book.id}/worldlines/compare?source_worldline_id=${encodeURIComponent(source)}&target_worldline_id=${encodeURIComponent(target)}`);
  if(currentNb!==book)return;
  compareState={book,source,target,result:result.comparison};
  renderJournal();jstatus('Comparison ready. Nothing has been changed.');
}
async function runBorrow(){
  const state=compareState;
  if(!state||state.book!==currentNb)throw new Error('Compare the worldlines again before borrowing.');
  const items=Array.from(document.querySelectorAll('[data-borrow-kind]:checked')).map(el=>({kind:el.dataset.borrowKind,
    ...(el.dataset.borrowSource?{source_id:el.dataset.borrowSource}:{}),...(el.dataset.borrowTarget?{target_id:el.dataset.borrowTarget}:{})}));
  if(!items.length)throw new Error('Select at least one item to borrow.');
  const book=currentNb;
  if(!(await flushSave()))throw new Error('Save your work first.');
  if(currentNb!==book)return;
  const result=await japi(`/api/notebooks/${book.id}/worldlines/borrow`,{source_worldline_id:state.source,target_worldline_id:state.target,items,
    expected_source_version:state.result.source.version,expected_target_version:state.result.target.version});
  if(currentNb!==book)return;
  compareState=null;
  const {source,target}=state.result;
  if(currentJournalWlId()===state.target){
    focusedJourney=result.journey_id;journalTab='review';$j('ai-sidebar-inner').style.display='none';
    document.querySelectorAll('[data-jtab]').forEach(tab=>tab.classList.toggle('active',tab.dataset.jtab==='review'));
    await refreshJournal();
    jstatus(`Borrowed changes are ready for your approval in ${target.name}. ${source.name} is unchanged.`);
  }else{
    renderJournal();
    jstatus(`Proposal saved in ${target.name}. Switch to that worldline to review and approve it. ${source.name} is unchanged.`);
  }
}

function renderNodes(){
  if(!journalState)return;
  if(!tagDraftDirty)$j('journal-tags').value=(journalState.tags||[]).join(', ');
  $j('journal-node-list').innerHTML=journalState.snapshot.nodes.map(n=>`<article class="journal-card"><strong>${esc(n.title)}</strong> <small>${esc(n.stage||'')}</small><p>${esc(n.notes||'')}</p><div class="journal-actions"><button data-node-edit="${n.id}">Edit node</button></div></article>`).join('')||'<p class="journal-blank">Use nodes for chapters, scenes, character stages, or open ideas. Start with any fragment of your story.</p>';
  $j('journal-asset-list').innerHTML=journalState.snapshot.assets.map(a=>({...a,...(assetDrafts.get(a.id)||{})})).map(a=>`<form class="journal-card journal-form" data-asset-form="${a.id}"><strong>${esc(a.filename)}</strong><a href="${esc(importDownloadUrl(a.id))}">Download original</a><label>Story stage<input name="stage" value="${esc(a.stage||'')}"></label><label>Status<select name="status">${['reference','candidate','accepted','historical','pending'].map(v=>`<option value="${v}" ${v===(a.status||'reference')?'selected':''}>${v}</option>`).join('')}</select></label><label>Source, links, and notes<textarea name="notes">${esc(a.notes||'')}</textarea></label><button type="submit">Save source details</button><button type="button" data-asset-cancel="${a.id}">Cancel edits</button></form>`).join('')||'<p>Upload source text or artwork in Files, then mark its story stage and purpose here.</p>';
}
function editNode(id){
  const n=journalState.snapshot.nodes.find(n=>n.id===id)||{id:null,title:'',text:'',notes:'',stage:'',refs:[]};
  const refs=['characters','worlds','nodes','assets'].flatMap(key=>journalState.snapshot[key].filter(r=>r.id!==id).map(r=>({id:r.id,title:r.name||r.title||r.filename})));
  $j('journal-node-editor').innerHTML=`<form id="node-form" class="journal-form" data-id="${n.id||''}"><label>Node / scene title<input name="title" value="${esc(n.title)}" required></label><label>Story stage<input name="stage" value="${esc(n.stage)}"></label><label>Scene text / character state<textarea name="text">${esc(n.text)}</textarea></label><label>Open ideas / reasons for changes<textarea name="notes">${esc(n.notes)}</textarea></label><fieldset><legend>Linked sources</legend>${refs.map(r=>`<label><input type="checkbox" name="refs" value="${r.id}" ${n.refs.includes(r.id)?'checked':''}>${esc(r.title)}</label>`).join('')}</fieldset><div class="journal-actions"><button type="submit">Save node</button><button type="button" id="node-cancel">Cancel node edits</button></div></form>`;
  nodeDraftDirty=false;
  $j('node-form').addEventListener('input',()=>nodeDraftDirty=true);
  $j('node-cancel').onclick=()=>{nodeDraftDirty=false;$j('journal-node-editor').replaceChildren();};
  $j('node-form').addEventListener('submit',event=>{event.preventDefault();guarded(async()=>{
    const f=new FormData(event.target),node={id:n.id,title:f.get('title'),stage:f.get('stage'),text:f.get('text'),notes:f.get('notes'),refs:f.getAll('refs')};
    await japi(jpath(),{node});nodeDraftDirty=false;$j('journal-node-editor').replaceChildren();await refreshJournal();jstatus('Node saved.');
  });});
}
$j('node-new').onclick=()=>editNode(null);
$j('journal-node-list').onclick=event=>{const b=event.target.closest('[data-node-edit]');if(b)editNode(b.dataset.nodeEdit);};
$j('journal-asset-list').addEventListener('submit',event=>{event.preventDefault();guarded(async()=>{
  const f=new FormData(event.target);await japi(jpath(),{asset:{id:event.target.dataset.assetForm,stage:f.get('stage'),status:f.get('status'),notes:f.get('notes')}});assetDrafts.delete(event.target.dataset.assetForm);await refreshJournal();jstatus('Source details saved. The original file is preserved.');
});});
$j('journal-tags').oninput=()=>tagDraftDirty=true;
$j('tags-save').onclick=()=>guarded(async()=>{await japi(jpath(),{tags:$j('journal-tags').value.split(/[,，]/).map(s=>s.trim()).filter(Boolean)});tagDraftDirty=false;jstatus('Tags saved.');});
$j('journal-asset-list').addEventListener('input',event=>{const form=event.target.closest('[data-asset-form]');if(!form)return;const data=new FormData(form);assetDrafts.set(form.dataset.assetForm,{stage:data.get('stage'),notes:data.get('notes'),status:data.get('status')});});
$j('journal-asset-list').addEventListener('click',event=>{const button=event.target.closest('[data-asset-cancel]');if(button){assetDrafts.delete(button.dataset.assetCancel);renderNodes();}});
$j('text-export').onclick=()=>guarded(async()=>{if(!(await flushSave()))throw new Error('Save your work first.');window.location.href=jpathWl('text');});
$j('project-export').onclick=()=>guarded(async()=>{if(!(await flushSave()))throw new Error('Save your work first.');window.location.href=jpath('export');});
$j('reading-toggle').onclick=()=>{document.body.classList.toggle('journal-reading');localStorage.setItem('journal-reading',String(document.body.classList.contains('journal-reading')));};
$j('motion-toggle').onclick=()=>{document.body.classList.toggle('journal-calm');localStorage.setItem('journal-calm',String(document.body.classList.contains('journal-calm')));};
for(const preference of ['journal-reading','journal-calm'])document.body.classList.toggle(preference,localStorage.getItem(preference)==='true');

function jumpSource(id){
  if(id==='request'){journalTab='review';renderJournal();$j('review-request').focus();return;}
  if(id==='body'||id==='synopsis'){switchTab(id);$j(id==='body'?'body-text':'synopsis-text').focus();return;}
  const char=currentNb.characters.findIndex(c=>c.id===id);if(char>=0){switchTab('chars');$j('char-list').children[char]?.scrollIntoView({block:'center'});return;}
  const world=currentNb.worlds.findIndex(w=>w.id===id);if(world>=0){switchTab('worlds');$j('world-list').children[world]?.scrollIntoView({block:'center'});return;}
  switchTab('journal');if(journalState.snapshot.nodes.some(n=>n.id===id))editNode(id);else document.querySelector(`[data-asset-form="${id}"]`)?.scrollIntoView({block:'center'});
}
$j('journal-workspace').addEventListener('click',event=>{
  const source=event.target.closest('[data-source]');if(source){jumpSource(source.dataset.source);return;}
  const button=event.target.closest('[data-jaction]');if(!button)return;
  guarded(async()=>{
    const action=button.dataset.jaction,id=button.dataset.id;
    if(action==='proposal-use-existing'){
      await ensureWorkflowServer();
      if(reviewStarting||journalTask)throw new Error('Finish the current review first.');
      const target=$j(`reuse-${id}`).value;const book=currentNb;reviewStarting=true;button.disabled=true;
      try{if(!(await flushSave()))throw new Error('Save your work first.');if(currentNb!==book)return;
        $j('review-character').value=target;
        const result=await japi(jpath('tasks'),{proposal_id:id,target_character_id:target,request_id:crypto.randomUUID().replace(/-/g,'')});
        if(currentNb===book)await pollTask(result.task_id,book);
      }finally{reviewStarting=false;button.disabled=false;if(currentNb===book)renderJournal();}return;
    }
    if(action==='discussion-handoff'){await handoffDiscussion();return;}
    if(action==='compare-run'){button.disabled=true;try{await runCompare();}finally{button.disabled=false;}return;}
    if(action==='borrow-run'){button.disabled=true;try{await runBorrow();}finally{button.disabled=false;}return;}
    if(action==='return-to-work'){renderCreationHome();switchTab('home');return;}
    if(action==='history-review-task'){
      const p=journalState.proposals.find(p=>p.id===id);if(!p)throw new Error('This task is no longer available.');
      focusedJourney=p.data._journey_id||'proposal:'+p.id;activeIssueKey=null;journalTab='review';
      $j('ai-sidebar-inner').style.display='none';renderJournal();
      if(['applied','partially_applied','undone','rejected'].includes(p.status)){
        $j('proposal-list').innerHTML=renderProposal(p)+$j('proposal-list').innerHTML;
      }return;
    }
    if(action==='task-resume'){await pollTask(id,currentNb);return;}
    if(action==='issue-resolve'){button.disabled=true;try{await resolveIssue(button.dataset.issue);}finally{button.disabled=false;}return;}
    if(action==='issue-later'||action==='issue-resume'){await setIssueAside(button.dataset.issue,action==='issue-later'?'defer':'resume');return;}
    if(action==='issue-next'){activeIssueKey=null;renderJournal();return;}
    if(action==='review-start'){if(reviewStarting||journalTask)throw new Error('A generation is already running. Wait or cancel it first.');reviewStarting=true;try{await startReview();}finally{reviewStarting=false;renderJournal();}return;}
    if(action==='review-cancel'){if(journalTask)await japi(jpath('tasks/'+journalTask+'/cancel'),{});return;}
    if(action==='answers-save'){button.disabled=true;try{await saveProposalAnswers(id);}finally{button.disabled=false;}return;}
    if(action==='answers-submit'){button.disabled=true;try{await submitProposalAnswers(id);}finally{button.disabled=false;}return;}
    if(action==='proposal-discuss'){const p=journalState.proposals.find(p=>p.id===id);$j('review-request').value=p.data.reply+'\nMy feedback: ';$j('review-request').focus();return;}
    if(action==='proposal-save'){
      await ensureWorkflowServer();
      const changes=collectProposalChanges(id);
      const book=currentNb;if(!(await flushSave()))throw new Error('Save your work first. Your draft text is still here.');if(currentNb!==book)return;
      await japi(jpath('proposals/'+id+'/edit'),{changes});await refreshJournal();jstatus('Proposal draft saved. Your notebook is unchanged; use the primary apply button to save the changes there.');return;
    }
    if(action==='proposal-apply'){
      await ensureWorkflowServer();
      const selected=Array.from(document.querySelectorAll(`[data-select-proposal="${id}"]:checked`)).map(el=>el.value);
      // Persist edited candidates before confirming the same selected changes.
      const changes=collectProposalChanges(id);
      if(!selected.length)throw new Error('Select at least one change to apply.');
      const proposal=journalState.proposals.find(p=>p.id===id);
      const newCharacter=proposal.data.changes.find(c=>c.op==='create_character'&&selected.includes(c.id));
      const selectedChanges=proposal.data.changes.filter(c=>selected.includes(c.id));
      const profileIds=new Set(selectedChanges.filter(c=>c.path.startsWith('characters/')).map(c=>c.path.split('/')[1]));
      const resolvedIssue=proposal.data._resolves&&proposal.data.changes.every(c=>selected.includes(c.id));
      await mutateWork(async()=>{await japi(jpath('proposals/'+id+'/edit'),{changes});await japi(jpath('proposals/'+id+'/apply'),{selected,image_ids:Array.from(document.querySelectorAll(`[data-proposal-image="${id}"]:checked`)).map(el=>el.value)});});
      if(newCharacter){jumpSource(newCharacter.path.split('/')[1]);jstatus('Character created in Characters. You can keep developing the profile there.');}
      else {
        if(profileIds.size===1)jumpSource([...profileIds][0]);
        const name=profileIds.size===1?currentNb.characters.find(c=>c.id===[...profileIds][0])?.name:null;
        jstatus((name?`Saved to ${name}'s profile.`:'Selected changes saved to your notebook.')+(resolvedIssue?' This issue is resolved.':''));
      }return;
    }
    if(action==='proposal-reject'){await japi(jpath('proposals/'+id+'/reject'),{});await refreshJournal();return;}
    if(action==='batch-undo'){await mutateWork(()=>japi(jpath('batches/'+id+'/undo'),{}));jstatus('Batch undone.');return;}
    if(action==='task-retry'){const t=journalState.tasks.find(t=>t.id===id);journalTab='review';renderJournal();$j('review-request').value=t.request.message;$j('review-node').value=t.request.node_id||'';$j('review-node-only').checked=t.request.scope==='node';$j('review-write-only').checked=t.request.write_node_only;return;}
    if(action==='candidate-upload'||action==='candidate-generate'||action==='candidate-edit'){button.disabled=true;try{await createCandidate(action==='candidate-upload'?'upload':'generate',action==='candidate-edit'?id:null);}finally{button.disabled=false;}return;}
    if(action==='candidate-use'||action==='candidate-undo'){await mutateWork(()=>japi(jpath('images/'+id+'/'+(action==='candidate-use'?'use':'undo')),{}));jstatus('Image selection saved.');return;}
    if(action==='candidate-discard'){await japi(jpath('images/'+id+'/discard'),{});await refreshJournal();return;}
    if(action==='history-review'){journalTab='review';$j('ai-sidebar-inner').style.display='none';document.querySelectorAll('[data-jtab]').forEach(tab=>tab.classList.toggle('active',tab.dataset.jtab==='review'));jstatus('');renderJournal();return;}
    if(action==='show-archive'){const data=await japi(jpath('archive'));$j('archive-history').hidden=false;$j('archive-history').textContent=data.archive?JSON.stringify(data.archive,null,2):'This notebook was not restored from an archive.';}
  });
});

loadShelf = async function(){
  try{
    shelfData=await japi('/api/journal/shelf');shelfBatch=shelfData.last_batch||null;
    const oldFilter=$j('shelf-filter').value;
    $j('shelf-filter').innerHTML='<option value="all">All categories</option><option value="none">Uncategorized</option>'+shelfData.categories.map(c=>`<option value="${c.id}">${esc(c.name)}</option>`).join('');
    if(Array.from($j('shelf-filter').options).some(o=>o.value===oldFilter))$j('shelf-filter').value=oldFilter;
    renderShelfBooks();
  }catch(error){$j('shelf-plan').textContent=error.message;}
};
function shelfCollapseState(query=''){
  const owner=currentUser?.username||'local';
  if(query){
    const searchKey=owner+'\n'+query;
    if(shelfCollapseQuery!==searchKey){shelfCollapseQuery=searchKey;shelfSearchCollapsed=new Set();}
    return shelfSearchCollapsed;
  }
  shelfCollapseQuery='';
  if(!shelfCollapsedByOwner.has(owner)){
    let saved=[];
    try{const value=JSON.parse(localStorage.getItem('journal-shelf-collapsed-'+owner)||'[]');if(Array.isArray(value))saved=value.filter(v=>typeof v==='string');}catch(_error){}
    shelfCollapsedByOwner.set(owner,new Set(saved));
  }
  return shelfCollapsedByOwner.get(owner);
}
function toggleShelfCategory(key){
  const query=$j('shelf-search').value.trim().toLowerCase(),collapsed=shelfCollapseState(query);
  if(collapsed.has(key))collapsed.delete(key);else collapsed.add(key);
  if(!query){try{localStorage.setItem('journal-shelf-collapsed-'+(currentUser?.username||'local'),JSON.stringify([...collapsed]));}catch(_error){}}
  renderShelfBooks();
  Array.from(document.querySelectorAll('[data-category-toggle]')).find(el=>el.dataset.categoryToggle===key)?.focus();
}
function renderShelfBooks(){
  if(!shelfData)return;
  const query=$j('shelf-search').value.trim().toLowerCase(),filter=$j('shelf-filter').value;
  const categories=[{id:null,name:'Uncategorized'},...shelfData.categories],collapsed=shelfCollapseState(query);
  const bookcase=document.querySelector('.bookcase');bookcase.innerHTML='<div class="bookcase-back" aria-hidden="true"></div>';
  let visibleCategories=0;
  for(const category of categories){
    if(filter!=='all'&&filter!==(category.id||'none'))continue;
    const allBooks=shelfData.books.filter(b=>(b.category_id||null)===category.id);
    const books=allBooks.filter(b=>(b.title+' '+b.tags.join(' ')).toLowerCase().includes(query));
    if(query&&!books.length)continue;
    visibleCategories++;
    const key=category.id||'none',isCollapsed=collapsed.has(key),panelId='shelf-books-'+key;
    const categoryIndex=shelfData.categories.findIndex(c=>c.id===category.id);
    const count=query?`${books.length} / ${allBooks.length}`:String(allBooks.length);
    const countLabel=query?`${books.length} of ${allBooks.length} notebooks match`:`${allBooks.length} notebook${allBooks.length===1?'':'s'}`;
    const row=document.createElement('section');row.className='shelf-row';
    row.innerHTML=`<div class="shelf-category-label"><button type="button" class="shelf-category-toggle" data-category-toggle="${esc(key)}" aria-expanded="${!isCollapsed}" aria-controls="${esc(panelId)}" aria-label="${isCollapsed?'Expand':'Collapse'} ${esc(category.name)}"><span class="shelf-category-chevron" aria-hidden="true">${isCollapsed?'›':'⌄'}</span><strong>${esc(category.name)}</strong><span class="shelf-category-count" aria-label="${esc(countLabel)}">${count}</span></button>${category.id?`<details class="shelf-category-menu"><summary aria-label="Manage ${esc(category.name)}" title="Manage category">⋯</summary><div class="shelf-category-menu-items" role="group" aria-label="Category actions"><button type="button" data-category-edit="${esc(category.id)}">Rename</button><button type="button" data-category-up="${esc(category.id)}" ${categoryIndex===0?'disabled':''}>Move up</button><button type="button" data-category-down="${esc(category.id)}" ${categoryIndex===shelfData.categories.length-1?'disabled':''}>Move down</button><button type="button" data-category-remove="${esc(category.id)}">Remove category</button><small>Removing a category keeps its notebooks.</small></div></details>`:''}</div><div class="shelf-plank" id="${esc(panelId)}" ${isCollapsed?'hidden':''}><div class="books-row" role="list" aria-label="${esc(category.name)} notebooks"></div></div>`;
    const list=row.querySelector('.books-row');
    books.forEach((book,index)=>{
      const card=document.createElement('div');card.className='book-card';card.setAttribute('role','listitem');card.setAttribute('aria-label',book.title);
      const [spine,color]=SPINE_COLORS[index%SPINE_COLORS.length];
      card.innerHTML=`<input type="checkbox" class="book-select" data-book-select="${book.id}" ${shelfSelectedIds.has(book.id)?'checked':''} aria-label="Select ${esc(book.title)}"><div class="book-spine-strip" style="background:${spine}"><span class="spine-title">${esc(book.title)}</span></div><div class="book-cover" style="background:linear-gradient(160deg,${color},${spine})">${book.cover_id?`<img src="/api/notebooks/${book.id}/journal/images/${book.cover_id}" alt="Cover">`:''}<div class="book-cover-title">${esc(book.title)}</div><div class="book-cover-date">${esc(book.updated_at.slice(0,10))}</div></div><select data-book-move="${book.id}" aria-label="Move ${esc(book.title)}">${categories.map(c=>`<option value="${c.id||''}" ${c.id===(book.category_id||null)?'selected':''}>${esc(c.name)}</option>`).join('')}</select>`;
      card.onclick=event=>{if(!event.target.closest('input,select,option'))openNb(book.id);};list.appendChild(card);
    });
    if(!books.length){const empty=document.createElement('span');empty.className='shelf-empty-hint';empty.textContent='A little space for your next story.';list.appendChild(empty);}
    bookcase.appendChild(row);
  }
  if(!visibleCategories){const empty=document.createElement('p');empty.className='shelf-search-empty';empty.textContent='No stories found. Try another title or tag.';bookcase.appendChild(empty);}
}
$j('shelf-search').oninput=renderShelfBooks;$j('shelf-filter').onchange=renderShelfBooks;
$j('category-add').onclick=()=>guarded(async()=>{await japi('/api/journal/shelf/category',{name:$j('category-name').value});$j('category-name').value='';await loadShelf();});
document.querySelector('.bookcase').addEventListener('change',event=>{if(event.target.dataset.bookSelect){if(event.target.checked)shelfSelectedIds.add(event.target.dataset.bookSelect);else shelfSelectedIds.delete(event.target.dataset.bookSelect);}if(event.target.dataset.bookMove)guarded(async()=>{
  const result=await japi('/api/journal/shelf/move',{moves:[{notebook_id:event.target.dataset.bookMove,category_id:event.target.value||null}]});shelfBatch=result.batch_id;await loadShelf();
});});
document.querySelector('.bookcase').addEventListener('click',event=>guarded(async()=>{
  const b=event.target.closest('button');if(!b)return;
  if(b.dataset.categoryToggle){toggleShelfCategory(b.dataset.categoryToggle);return;}
  if(b.dataset.categoryEdit){const category=shelfData.categories.find(c=>c.id===b.dataset.categoryEdit);b.closest('details')?.removeAttribute('open');const organize=document.querySelector('.shelf-organize');if(organize)organize.open=true;$j('category-name').value=category.name;$j('category-name').focus();$j('category-add').textContent='Save category name';$j('category-add').onclick=()=>guarded(async()=>{await japi('/api/journal/shelf/category',{id:category.id,name:$j('category-name').value,position:category.position});location.reload();});}
  if(b.dataset.categoryRemove){await japi('/api/journal/shelf/category',{id:b.dataset.categoryRemove,remove:true});await loadShelf();}
  if(b.dataset.categoryUp||b.dataset.categoryDown){const index=shelfData.categories.findIndex(c=>c.id===(b.dataset.categoryUp||b.dataset.categoryDown)),target=index+(b.dataset.categoryUp?-1:1);if(index>=0&&target>=0&&target<shelfData.categories.length){const cats=[...shelfData.categories];[cats[target],cats[index]]=[cats[index],cats[target]];for(let i=0;i<cats.length;i++)await japi('/api/journal/shelf/category',{id:cats[i].id,name:cats[i].name,position:i});await loadShelf();}}
}));
$j('shelf-suggest').onclick=()=>guarded(async()=>{
  const selected=Array.from(shelfSelectedIds).filter(id=>shelfData.books.some(b=>b.id===id));
  const ids=selected.length?selected:shelfData.books.map(b=>b.id);
  $j('shelf-plan').textContent='Suggesting categories from titles, tags, and synopses. No books have been moved...';
  const result=await japi('/api/journal/shelf/suggest',{notebook_ids:ids,include_manual:$j('shelf-include-manual').checked});shelfPlan=result.moves;
  $j('shelf-plan').innerHTML=shelfPlan.map((m,i)=>`<label><input type="checkbox" data-shelf-move="${i}" checked>${esc(shelfData.books.find(b=>b.id===m.notebook_id).title)} → ${esc(m.category_name)}: ${esc(m.reason)}</label><br>`).join('')+`<p>${esc(result.note||(result.unresolved||[]).join('; '))}</p><button id="shelf-plan-apply">Apply selected moves</button><button id="shelf-plan-cancel">Cancel</button>`;
  $j('shelf-plan-cancel').onclick=()=>{$j('shelf-plan').replaceChildren();shelfPlan=[];};
  $j('shelf-plan-apply').onclick=()=>guarded(async()=>{const moves=Array.from(document.querySelectorAll('[data-shelf-move]:checked')).map(el=>shelfPlan[Number(el.dataset.shelfMove)]);const result=await japi('/api/journal/shelf/move',{moves});shelfBatch=result.batch_id;$j('shelf-plan').replaceChildren();await loadShelf();});
});
$j('shelf-undo').onclick=()=>guarded(async()=>{if(!shelfBatch)throw new Error('No organization changes to undo.');await japi('/api/journal/shelf/undo',{batch_id:shelfBatch});shelfBatch=null;await loadShelf();});
$j('shelf-restore').onclick=()=>$j('project-restore').click();
$j('project-restore').onchange=()=>guarded(async()=>{const file=$j('project-restore').files[0];if(!file)return;const form=new FormData();form.append('file',file,file.name);const result=await japi('/api/journal/restore',form);await loadShelf();await openNb(result.notebook_id);$j('project-restore').value='';});

$j('journal-workspace').addEventListener('input',event=>{
  if(event.target.dataset.createProposal){updateCreationButton(event.target.dataset.createProposal);return;}
  const id=event.target.dataset.answerProposal||event.target.dataset.feedbackProposal;
  if(!id)return;
  $j(`answer-status-${id}`).textContent='Unsaved answers...';
  clearTimeout(answerDraftTimers.get(id));
  const book=currentNb,payload={...proposalAnswers(id),...lineFields()};
  answerDrafts.set(id,payload);
  answerDraftTimers.set(id,setTimeout(()=>{saveProposalAnswers(id,payload,book).catch(()=>{});},650));
});
$j('journal-workspace').addEventListener('input',()=>{
  if(!$j('review-request')||!currentNb)return;
  const bookId=currentNb.id,lineBinding=lineFields();
  const draft={message:$j('review-request').value,target_character_id:$j('review-character').value||null,node_id:$j('review-node').value||null,scope:$j('review-node-only').checked?'node':'all',write_node_only:$j('review-write-only').checked,from_discussion:discussionHandoff};
  clearTimeout(reviewDraftTimer);
  reviewDraftTimer=setTimeout(()=>guarded(()=>japi(`/api/notebooks/${bookId}/journal`,{draft,...lineBinding})),500);
});
const journalSwitchTab=switchTab;
switchTab=function(name){
  journalSwitchTab(name);
  if(currentNb&&!journalOpening){
    const bookId=currentNb.id,field=$j(name==='synopsis'?'synopsis-text':'body-text'),lineBinding=lineFields();
    clearTimeout(positionTimer);positionTimer=setTimeout(()=>guarded(()=>japi(`/api/notebooks/${bookId}/journal`,{position:{panel:name,scroll:Math.round(field.scrollTop||0)},...lineBinding})),300);
  }
};
for(const fieldId of ['body-text','synopsis-text'])$j(fieldId).addEventListener('scroll',()=>{
  if(!currentNb||journalOpening)return;
  const bookId=currentNb.id,panel=fieldId==='body-text'?'body':'synopsis',scroll=Math.round($j(fieldId).scrollTop||0),lineBinding=lineFields();
  clearTimeout(positionTimer);positionTimer=setTimeout(()=>guarded(()=>japi(`/api/notebooks/${bookId}/journal`,{position:{panel,scroll},...lineBinding})),500);
});
// A return point built from saved objects, not an AI-written summary.
const creationStyle=document.createElement('style');
creationStyle.textContent=`
 .creation-home{padding:28px 30px 48px;color:#493a2b;line-height:1.7;overflow-wrap:anywhere}.creation-home h2{font:normal 32px/1.2 Georgia,serif;margin:10px 0 18px}.creation-home h3{font:normal 21px Georgia,serif;margin:28px 0 12px}.creation-home .eyebrow{font-size:10px;letter-spacing:.16em;text-transform:uppercase;color:#947650}.creation-home .lede{color:#826d52;font-size:14px;max-width:38em}.creation-home button{padding:9px 13px;border:1px solid #c7ac82;border-radius:5px;background:#fffaf0;color:#664c30;cursor:pointer;font:inherit;font-size:12px}.creation-home button.primary{background:#725638;color:#fff9eb;border-color:#725638}.creation-home .choices{display:flex;flex-wrap:wrap;gap:8px;margin:16px 0}.creation-home .portrait{max-height:180px;max-width:140px;object-fit:contain;float:right;margin:0 0 20px 20px;border:6px solid #fffaf1;box-shadow:1px 3px 9px #3c291e22;transform:rotate(2deg)}.creation-home .profile{white-space:pre-wrap;font-size:14px;max-height:260px;overflow:auto}.creation-home .note{background:#f5e8c8;border-left:3px solid #b9975e;padding:14px 17px;font-size:13px;margin:14px 0}.creation-home select{max-width:100%;padding:8px;background:#fffaf1;border:1px solid #cab58f;color:#60492e;font:inherit}.creation-home .event{border-top:1px solid #dfceb0;padding:12px 0}.creation-home .event p{font-size:13px;white-space:pre-wrap}.creation-home .event small{color:#8e795b}.creation-home .event button{padding:4px 9px;margin-top:5px}.creation-progress{display:flex;flex-wrap:wrap;gap:8px;border-bottom:1px solid #dccaab;padding:0 0 14px;margin-bottom:18px;font-size:10px;color:#978366}.creation-progress .current{color:#604b30;font-weight:700;background:#ead9b8;border-radius:3px;padding:2px 5px}.coverage-note{padding:12px;background:#eee9dc;border:1px solid #d8caae;border-radius:6px;font-size:12px;margin:14px 0}.coverage-note.incomplete{background:#f6e9ce;border-color:#cfad74}.coverage-note summary{cursor:pointer}.coverage-note table{width:100%;border-collapse:collapse;margin:8px 0}.coverage-note td{border-bottom:1px solid #d9ccb7;padding:4px}.creation-home .task-summary{background:#e9eddf;border-left:3px solid #91a175;padding:14px;margin:16px 0;font-size:13px}
 @media(min-width:900px){.journal-area{padding:22px 0 22px 22px;background:#30271f}.journal-spread{min-height:calc(100vh - 150px);box-shadow:none;border-radius:7px 0 0 7px;margin:0;max-width:none}.journal-left{border-radius:7px 0 0 0}.ai-sidebar:not(.collapsed){width:46%;border-left:15px solid #cbb99a;background:#fcf6e7;box-shadow:inset 8px 0 16px #725b3a15}.journal-side-work{min-height:0;flex:1;display:flex;flex-direction:column}#journal-workspace{max-height:none;min-height:0;flex:1;overflow-y:auto;padding-bottom:50px}.page-tabs{overflow-x:auto}.page-tab{white-space:nowrap}.ai-sidebar-header{background:#ede1c9}.ai-sidebar-header .ai-title,.ai-sidebar-header .ai-toggle{color:#735638}.ai-sidebar{margin:22px 22px 22px 0;border-radius:0 7px 7px 0}.nb-body{background:#30271f}.journal-right:after{opacity:.35}}
 @media(max-width:899px){.creation-home{padding:22px 18px}.ai-sidebar:not(.collapsed){background:#fcf6e7}.journal-area{overflow:visible}.nb-body{overflow-y:auto}.ai-sidebar{overflow:visible;flex-shrink:0}.journal-area{flex:none}.ai-sidebar.collapsed{min-height:38px}#journal-workspace{overflow:visible}#journal-tabs{position:sticky;top:0;z-index:3;background:#f3e8d1}.ai-input-area{position:static}.creation-home h2{font-size:27px}}
`;
document.head.appendChild(creationStyle);
const creationPanel=document.createElement('div');creationPanel.id='panel-home';creationPanel.className='panel';
creationPanel.setAttribute('role','tabpanel');
document.querySelector('.page-content').appendChild(creationPanel);
const creationTab=document.createElement('button');creationTab.type='button';creationTab.className='page-tab';creationTab.dataset.panel='home';creationTab.textContent='Continue creating';creationTab.onclick=()=>{renderCreationHome();switchTab('home');};
$j('page-tabs-bar').prepend(creationTab);
const discussionBridge=document.createElement('button');discussionBridge.type='button';discussionBridge.textContent='Prepare changes from this discussion';discussionBridge.className='discussion-bridge';discussionBridge.onclick=()=>guarded(handoffDiscussion);
$j('ai-input').parentElement?.parentElement?.appendChild(discussionBridge);

function renderReviewCoverage(data){
  const c=data._coverage;if(!c)return '';
  const labels={characters:'Characters',worlds:'World notes',nodes:'Scenes & stages',assets:'Source materials'};
  return `<details class="coverage-note ${c.complete?'':'incomplete'}" ${c.complete?'':'open'}><summary>${c.complete?'Source coverage':'Some material was not fully read'}</summary><p>${c.complete?'All records in the selected reading scope were supplied. This is not a guarantee that every consequence was identified.':'This proposal uses selected records and excerpts. It does not certify the whole story. Review a smaller scene to check omitted material.'}</p><table>${Object.entries(c.modules||{}).map(([key,v])=>`<tr><td>${labels[key]||esc(key)}</td><td>${v.included} / ${v.total} supplied</td></tr>`).join('')}</table>${c.omitted?.length?`<p>Not supplied: ${c.omitted.map(id=>esc(proposalSourceName(id))).join(', ')}</p>`:''}${c.excerpts?.length?`<p>Excerpts: ${c.excerpts.map(item=>esc(proposalSourceName(item.id))).join(', ')}. Excerpted story fields cannot be replaced by this proposal.</p>`:''}<small>${c.input_chars.toLocaleString()} source characters supplied${data._execution?` · ${data._execution.provider_calls} model request${data._execution.provider_calls===1?'':'s'}`:''}</small></details>`;
}
function useCreationTask(message,characterId=null,nodeId=null,options={}){
  discussionHandoff=!!options.fromDiscussion;
  journalTab='review';$j('ai-sidebar-inner').style.display='none';
  document.querySelectorAll('[data-jtab]').forEach(tab=>tab.classList.toggle('active',tab.dataset.jtab==='review'));
  if(!aiSidebarOpen)toggleAiSidebar();
  renderJournal();
  discussionHandoff=!!options.fromDiscussion;
  $j('review-request').value=message;$j('review-character').value=characterId||'';$j('review-node').value=nodeId||'';
  $j('review-node-only').checked=false;$j('review-write-only').checked=false;
  journalDraftFields={};reviewToken=null;
  $j('review-request').focus();
  if(typeof Event!=='undefined')$j('review-request').dispatchEvent?.(new Event('input',{bubbles:true}));
  jstatus('Describe your intent, then generate a proposal. Nothing changes before you approve.');
}
async function handoffDiscussion(){
  if(chatBusy||journalTask||reviewStarting)throw new Error('Wait for the current reply, or cancel the active task first.');
  const pending=$j('ai-input').value.trim();
  const previous=[...chatHistory].reverse().find(m=>m.role==='user')?.content;
  useCreationTask(pending||previous||'Develop the direction we discussed into concrete proposals. Ask about any unresolved choice first.',null,null,{fromDiscussion:true});
  jstatus('The saved discussion will accompany this request. AI suggestions remain unapproved until you choose them.');
}
let homeCharacter=null;
function renderCreationHome(){
  if(!currentNb||!journalState)return;
  const chars=currentNb.characters||[],snap=journalState.snapshot;
  const stored=localStorage.getItem('journal-character-'+currentNb.id);
  const character=chars.find(c=>c.id===(homeCharacter||stored))||chars[0];
  homeCharacter=character?.id||null;
  const nodes=snap.nodes||[],linked=character?nodes.filter(n=>(n.refs||[]).includes(character.id)):nodes;
  const sourceIds=new Set(linked.flatMap(n=>n.refs||[]));
  const worlds=(snap.worlds||[]).filter(w=>sourceIds.has(w.id));
  const assets=(snap.assets||[]).filter(a=>a.character_id===character?.id||sourceIds.has(a.id));
  const pending=journalState.tasks.find(t=>['queued','running'].includes(t.status));
  const latest=journalState.proposals[0];
  const count=issueList().filter(i=>!['resolved','deferred'].includes(i.state.status)).length;
  const title=character?.name||'Every story starts somewhere';
  creationPanel.innerHTML=`<div class="creation-home"><span class="eyebrow">${esc(currentNb.title)} / ${esc(typeof currentWl!=='undefined'&&currentWl?currentWl.name:'Original world')}</span><h2>${esc(title)}</h2>${chars.length?`<label class="journal-muted">Your character <select id="home-character" aria-label="Character to continue">${chars.map(c=>`<option value="${c.id}" ${c.id===character.id?'selected':''}>${esc(c.name)}</option>`).join('')}</select></label>`:'<p class="lede">Bring a character, an image, a few notes, or just an idea. Leave the rest undecided until you need it.</p>'}
    ${character?.portrait_mime||character?.has_portrait?`<img class="portrait" alt="Portrait of ${esc(character.name)}" src="${portraitUrl(character.id)}">`:''}
    <h3>${character?'Who they are':'Make your first mark'}</h3><div class="profile">${esc(character?.description||'No profile saved yet. You can write it yourself, import notes, or explore a first version with the story agent.')}</div>
    <div class="choices"><button class="primary" data-home-action="develop">${character?'Continue this character':'Explore my first character'}</button><button data-home-action="scene">Write a scene</button>${character?'<button data-home-action="relationship">Develop a relationship</button><button data-home-action="edit-profile">Edit profile</button>':''}<button data-home-action="import">Bring existing material</button></div>
    ${pending?`<div class="task-summary"><strong>Checking your idea</strong><p>${esc(pending.request.message)}</p><button data-home-action="resume">Follow this task</button></div>`:latest?`<div class="task-summary"><strong>${latest.status==='pending'?'Your next decision':latest.status==='applied'?'Your latest saved development':'Your latest creative task'}</strong><p>${esc(proposalStateSummary(latest).slice(0,450))}</p><p>${count?`${count} open decision${count===1?'':'s'} · `:''}${historyStatus(latest.status)}</p><button data-home-action="resume">Continue this task</button></div>`:''}
    <h3>How they got here</h3>${linked.length?linked.map(n=>`<article class="event"><strong>${esc(n.title)}</strong> <small>${esc(n.stage||'Stage not specified')}</small><p>${esc((n.text||'').slice(0,650))}${(n.text||'').length>650?'…':''}</p>${n.notes?`<div class="note">${esc(n.notes)}</div>`:''}<div class="choices"><button data-home-node="${n.id}">Open scene / stage</button><button data-home-develop="${n.id}">Develop this moment</button></div></article>`).join(''):'<p class="lede">Events, relationships and stage-specific states will appear here when linked to this character.</p><button data-home-action="add-event">Record a moment</button>'}
    ${worlds.length?`<h3>Rules that shape this story</h3>${worlds.map(w=>`<article class="event"><strong>${esc(w.name)}</strong><p>${esc(w.description.slice(0,400))}</p><button data-home-source="${w.id}">Open world note</button></article>`).join('')}`:''}
    ${assets.length?`<h3>Artwork & sources</h3>${assets.map(a=>`<article class="event"><a href="${esc(importDownloadUrl(a.id))}">${esc(a.filename)}</a><p>${esc(a.stage||'Stage not set')} · ${esc(a.status||'reference')}</p>${a.notes?`<p>${esc(a.notes)}</p>`:''}</article>`).join('')}`:''}
    <h3>Keep exploring</h3><p class="lede">Change a choice, write a small fragment, or leave an idea for later. Your earlier scenes and artwork stay available.</p><div class="choices"><button data-home-action="change">Explore a different decision</button><button data-home-action="world">Build a world rule</button><button data-home-action="story">Open full story</button></div></div>`;
  const select=$j('home-character');if(select)select.onchange=event=>{homeCharacter=event.target.value;localStorage.setItem('journal-character-'+currentNb.id,homeCharacter);renderCreationHome();};
}
creationPanel.addEventListener('click',event=>{
  const b=event.target.closest('button');if(!b)return;
  guarded(async()=>{
    if(b.dataset.homeSource){jumpSource(b.dataset.homeSource);return;}
    if(b.dataset.homeNode){switchTab('journal');editNode(b.dataset.homeNode);return;}
    const character=currentNb.characters.find(c=>c.id===homeCharacter), name=character?.name||'a new character';
    if(b.dataset.homeDevelop){useCreationTask(`Develop this moment for ${name}. Check its causes, consequences, connected characters and world rules. Keep earlier stages intact.`,character?.id,b.dataset.homeDevelop);return;}
    const action=b.dataset.homeAction;
    if(action==='edit-profile'){jumpSource(character.id);return;}
    if(action==='import'){switchTab('files');return;}
    if(action==='add-event'){switchTab('journal');editNode(null);return;}
    if(action==='story'){switchTab('body');return;}
    if(action==='resume'){
      focusedJourney=journalState.proposals[0]?.data._journey_id||null;
      journalTab='review';$j('ai-sidebar-inner').style.display='none';renderJournal();
      if(!aiSidebarOpen)toggleAiSidebar();
      const pending=journalState.tasks.find(t=>['queued','running'].includes(t.status));if(pending&&!journalTask)await pollTask(pending.id,currentNb);
      return;
    }
    const messages={develop:character?`Develop ${name}. I would like to explore: `:'Help me create a character. My starting idea is: ',scene:`Draft a new scene involving ${name}. Link it to the character and explain the relevant stage. My scene idea: `,relationship:`Develop a relationship involving ${name}. Save a linked event or relationship fragment for review. My idea: `,change:`Explore changing a decision involving ${name}. Check related rules, synopsis, scenes and artwork references. Preserve earlier stages. The decision: `,world:'Help me develop a new world rule and check its consequences for the characters and story. My idea: '};
    if(messages[action])useCreationTask(messages[action],character?.id||null);
  });
});
boot();
