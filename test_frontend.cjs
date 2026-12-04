// Exercise the actual inline application script with a minimal DOM adapter.
// These tests verify async save behavior; they do not claim browser rendering coverage.
const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

test('proposal summaries follow saved status instead of model claims of completion',()=>{
  const a=journalApp();
  const pending=a.run(`proposalStateSummary({status:'pending',data:{reply:'I have updated and saved the story.',changes:[{id:'a'}]}})`);
  assert.match(pending,/Nothing has been saved/);assert.doesNotMatch(pending,/I have updated/);
  const applied=a.run(`proposalStateSummary({status:'applied',data:{reply:'Still a draft.',changes:[{id:'a'}]}})`);
  assert.match(applied,/You approved and saved/);
});

test('character return page combines saved profile, linked moments, world rules and sources', () => {
  const a=journalApp();
  a.run(`currentNb.characters=[{id:'c1',name:'Lin Che',description:'Blue eyes before rescue.'}];
    journalState.snapshot.nodes=[{id:'n1',title:'After rescue',stage:'After rescue',text:'Gold left eye.',notes:'Her brother misunderstands her.',refs:['c1','w1']}];
    journalState.snapshot.worlds=[{id:'w1',name:'Spell cost',description:'Gold eye; memories retained.'}];
    journalState.snapshot.assets=[{id:'a1',filename:'Before.png',character_id:'c1',stage:'Before rescue',status:'historical'}];
    renderCreationHome();`);
  const html=a.run('creationPanel.innerHTML');
  for(const text of ['Lin Che','Blue eyes before rescue','After rescue','misunderstands','Spell cost','Before.png','historical'])assert.ok(html.includes(text),text);
});

test('new scene drafts remain structured and keep reference fields when edited',()=>{
  const a=journalApp();
  a.run(`journalState.proposals=[{id:'p1',status:'pending',base_version:'v1',data:{changes:[{id:'scene',op:'create_node',path:'nodes/n1',before:null,after:{title:'Rescue',text:'New stage',notes:'Keep history',stage:'After',refs:['c1']},sources:['request'],depends_on:[]}]}}];`);
  const p=a.run(`renderProposalChange(journalState.proposals[0].data.changes[0],journalState.proposals[0])`);
  assert.match(p,/New scene \/ event/);assert.match(p,/data-character-field="stage"/);assert.doesNotMatch(p,/\[object Object\]/);
  a.document.querySelectorAll=selector=>selector==='[data-create-proposal="p1"]'?[{dataset:{changeId:'scene',characterField:'text'},value:'Edited stage'}]:[];
  assert.deepEqual(JSON.parse(JSON.stringify(a.run(`collectProposalChanges('p1')`))),[{id:'scene',after:{title:'Rescue',text:'Edited stage',notes:'Keep history',stage:'After',refs:['c1']}}]);
});

test('an explicit new task does not surface unrelated legacy or other journey questions',()=>{
  const a=journalApp();
  a.run(`focusedJourney='fresh';journalState.proposals=[
    {id:'old',status:'pending',data:{questions:['Old unrelated question']}},
    {id:'other',status:'pending',data:{_journey_id:'other',questions:['Other journey']}},
    {id:'new',status:'pending',data:{_journey_id:'fresh',questions:['Current question']}}];`);
  assert.equal(a.run('issueList().length'),1);
  assert.equal(a.run('issueList()[0].text'),'Current question');
});

test('network interruption unlocks task tracking and leaves the persisted task recoverable',async()=>{
  const a=journalApp();a.run(`japi=async()=>{throw new Error('Network interrupted');}`);
  await assert.rejects(a.run(`pollTask('t1',currentNb)`),/Network interrupted/);
  assert.equal(a.run('journalTask'),null);
  assert.match(a.document.getElementById('journal-notice').textContent,/History to resume/);
});

test('changing notebooks during review preparation cannot submit or replace the new notebook state',async()=>{
  const a=journalApp();a.document.getElementById('review-request').value='Review the rescue';
  a.run(`ensureWorkflowServer=async()=>{};flushSave=async()=>true;
    japi=async()=>{currentNb={id:'another',characters:[]};return {version:'wrong-book'};};`);
  await a.run('startReview()');
  assert.equal(a.run('currentNb.id'),'another');
  assert.equal(a.run('journalState.version'),'v1');
});

test('incomplete review coverage is explicit and escapes source names',()=>{
  const a=journalApp();a.run(`journalState.snapshot.nodes=[{id:'n1',title:'<unsafe>'}];`);
  const html=a.run(`renderReviewCoverage({_coverage:{complete:false,input_chars:1500,modules:{nodes:{included:1,total:3}},omitted:['n1'],excerpts:[{id:'body'}]},_execution:{provider_calls:1}})`);
  assert.match(html,/Some material was not fully read/);assert.match(html,/cannot be replaced/);
  assert.match(html,/&lt;unsafe&gt;/);assert.doesNotMatch(html,/<unsafe>/);
});

// ── Independent IF (Kiro) ────────────────────────────────────────────────
function richElements(a){
  // Index-only harness elements cannot host child widgets; give the worldline menu real stand-ins.
  a.document.createElement=()=>({textContent:'',innerHTML:'',style:{},dataset:{},children:[],className:'',
    classList:{add(){},remove(){},toggle(){}},addEventListener(){},setAttribute(){},appendChild(c){this.children.push(c);},
    querySelector:()=>null,querySelectorAll:()=>[]});
}
function fakeFetch(a,responder){
  const calls=[];
  a.context.fetch=async(path,options={})=>{const body=options.body?JSON.parse(options.body):undefined;calls.push({path,method:options.method,body});return {json:async()=>responder(path,body)};};
  return calls;
}

test('IF journal requests carry the line they were issued from',async()=>{
  const a=journalApp();
  const calls=fakeFetch(a,()=>({ok:true}));
  a.run(`currentWl={id:'wl0123456789abcdef',is_origin:0};`);
  await a.run(`japi('/api/notebooks/abcd/journal',{draft:{message:'IF idea'}})`);
  await a.run(`japi('/api/notebooks/abcd/journal')`);
  await a.run(`japi('/api/notebooks/abcd/journal',{draft:{message:'scheduled earlier'},worldline_id:'wlorigin000000000'})`);
  await a.run(`japi('/api/journal/shelf')`);
  assert.equal(calls[0].body.worldline_id,'wl0123456789abcdef');
  assert.equal(calls[0].body.draft.message,'IF idea');
  assert.match(calls[1].path,/\?worldline_id=wl0123456789abcdef$/);
  assert.equal(calls[2].body.worldline_id,'wlorigin000000000','a delayed write keeps the line captured when it was scheduled');
  assert.equal(calls[3].path,'/api/journal/shelf','shelf requests are not line-scoped');
});

test('a debounced reading position keeps the line it was recorded in, even after a switch',async()=>{
  const a=journalApp();
  const calls=fakeFetch(a,()=>({ok:true}));
  let timer=null;a.context.setTimeout=fn=>{timer=fn;return 1;};
  a.run(`currentWl={id:'wlaaaaaaaaaaaaaaaa',is_origin:0};journalOpening=false;switchTab('body');`);
  a.run(`currentWl={id:'wlorigin000000000',is_origin:1};`);
  await timer();
  const sent=calls.find(c=>c.body&&c.body.position);
  assert.equal(sent.body.position.panel,'body');
  assert.equal(sent.body.worldline_id,'wlaaaaaaaaaaaaaaaa');
});

test('IF saves title and line modules in one request to the line endpoint',async()=>{
  const a=app();const calls=[];
  a.context.fakeApi=async(method,path,payload)=>{calls.push({method,path,payload});return {ok:true};};
  a.run(`api=fakeApi;currentWl={id:'wl1111111111111111',is_origin:0};currentNb.characters=[{id:'wc1',name:'Lin',description:'IF'}];scheduleSave();`);
  a.document.getElementById('body-text').value='IF body';
  assert.equal(await a.run('flushSave()'),true);
  assert.equal(calls.length,1);
  assert.equal(calls[0].path,'/api/notebooks/abcd/worldlines/wl1111111111111111');
  assert.equal(calls[0].payload.title,'Book');
  assert.equal(calls[0].payload.body,'IF body');
  assert.equal(calls[0].payload.characters[0].id,'wc1');
});

test('a failed save keeps the current line, its edits and never loads the target',async()=>{
  const a=app();richElements(a);const calls=[];
  a.context.fakeApi=async(method,path,payload)=>{calls.push({method,path});return method==='POST'?{ok:false,error:'offline'}:{ok:true,notebook:{id:'abcd',worldlines:[]}};};
  a.run(`api=fakeApi;currentWl={id:'wlorigin000000000',is_origin:1,name:'Origin World'};_worldlines=[currentWl];scheduleSave();`);
  a.document.getElementById('body-text').value='Unsaved origin text';
  const before=a.run('currentNb');
  assert.equal(await a.run(`switchWorldline({id:'wl2222222222222222',name:'IF',is_origin:0})`),false);
  assert.equal(a.run('currentWl.id'),'wlorigin000000000');
  assert.equal(a.run('currentNb'),before);
  assert.equal(a.run('editRevision > savedRevision'),true);
  assert.equal(a.document.getElementById('body-text').value,'Unsaved origin text');
  assert.equal(calls.some(c=>c.method==='GET'),false);
  assert.match(a.document.getElementById('nb-sync-hint').textContent,/offline/);
});

test('switching lines replaces the notebook object, so a late chat reply from the old line is dropped',async()=>{
  const a=app();richElements(a);
  const lines=[{id:'wlorigin000000000',name:'Origin World',is_origin:1},{id:'wl3333333333333333',name:'Modern',is_origin:0}];
  let releaseChat;const chatCalls=[];
  a.context.fakeApi=async(method,path,payload)=>{
    if(path==='/api/ai/chat'){chatCalls.push(payload);return new Promise(resolve=>{releaseChat=resolve;});}
    if(method==='POST')return {ok:true};
    if(path==='/api/notebooks/abcd')return {ok:true,notebook:{id:'abcd',title:'Book',synopsis:'O',body:'Origin',characters:[],worlds:[],imports:[],worldlines:lines}};
    return {ok:true,snapshot:{synopsis:'S',body:'Modern body'},characters:[],worlds:[],imports:[]};
  };
  a.run(`api=fakeApi;aiConfigured=true;currentWl=_worldlines=null;currentWl={...${JSON.stringify(lines[0])}};_worldlines=${JSON.stringify(lines)};`);
  a.document.getElementById('ai-input').value='Origin question';
  const sending=a.run('sendAiMessage()');
  await new Promise(setImmediate);await new Promise(setImmediate);
  assert.equal(chatCalls[0].worldline_id,'wlorigin000000000');
  const before=a.run('currentNb');
  assert.equal(await a.run(`switchWorldline(_worldlines[1])`),true);
  assert.notEqual(a.run('currentNb'),before);
  assert.equal(a.run('currentWl.id'),'wl3333333333333333');
  assert.equal(a.document.getElementById('body-text').value,'Modern body');
  releaseChat({ok:true,reply:'LATE ORIGIN REPLY',sources:[]});await sending;
  assert.equal(a.run('chatHistory.length'),0);
  assert.equal(a.document.getElementById('ai-messages').children.some(m=>m.textContent==='LATE ORIGIN REPLY'),false);
});

test('IF creation previews from the server, cancel sends no create request, confirm sends the previewed snapshot',async()=>{
  const a=app();richElements(a);const calls=[];
  const preview={source:{id:'wlorigin000000000',name:'Origin World'},source_version:'v-src',selected:{characters:['c1'],worlds:[],nodes:[],assets:[]},
    available:{characters:[{id:'c1',title:'Lin'}],worlds:[{id:'w1',title:'Spell'}],nodes:[{id:'n1',title:'Rescue'}],assets:[]},
    redevelop:['Synopsis','Story text'],notes:['No earlier version of the source is restored.']};
  a.context.fakeApi=async(method,path,payload)=>{calls.push({method,path,payload});
    if(path.endsWith('/worldlines')&&payload.preview)return {ok:true,preview};
    if(path.endsWith('/worldlines'))return {ok:false,error:'stop here'};
    return {ok:true};};
  a.run(`api=fakeApi;currentWl={id:'wlorigin000000000',is_origin:1,name:'Origin World'};_worldlines=[currentWl];`);
  await a.run(`startCreateIF('change_decision')`);
  assert.equal(a.document.getElementById('if-modal-overlay').hidden,false);
  assert.match(a.document.getElementById('if-modal-chars-list').innerHTML,/Lin/);
  assert.match(a.document.getElementById('if-modal-not-carried').textContent,/Spell/);
  assert.match(a.document.getElementById('if-modal-notes').textContent,/No earlier version/);
  a.run(`cancelCreateIF(null)`);
  assert.equal(a.document.getElementById('if-modal-overlay').hidden,true);
  assert.equal(a.run('_ifPending'),null);
  assert.equal(calls.filter(c=>c.path.endsWith('/worldlines')&&!c.payload.preview).length,0,'cancel creates nothing');
  await a.run('confirmCreateIF()');
  assert.equal(calls.filter(c=>c.path.endsWith('/worldlines')&&!c.payload.preview).length,0,'a cancelled preview cannot be confirmed later');
  await a.run(`startCreateIF('change_decision')`);
  a.run(`toggleIfItem('nodes','n1',true);toggleIfItem('characters','c1',false);toggleIfKeepText(true);`);
  a.document.getElementById('if-modal-name').value='No spell';
  a.document.getElementById('if-modal-goal').value='She never casts it';
  await a.run('confirmCreateIF()');
  const create=calls.find(c=>c.path.endsWith('/worldlines')&&!c.payload.preview);
  assert.equal(create.payload.expected_source_version,'v-src');
  assert.deepEqual(Array.from(create.payload.inherit_node_ids),['n1']);
  assert.deepEqual(Array.from(create.payload.inherit_character_ids),[]);
  assert.equal(create.payload.keep_source_text,true);
  assert.equal(create.payload.branch_note,'She never casts it');
  assert.equal(a.document.getElementById('if-modal-overlay').hidden,false,'a refused create keeps the dialog open');
  assert.match(a.document.getElementById('if-modal-error').textContent,/stop here/);
});

test('IF portraits use the line endpoint; origin keeps its route',()=>{
  const a=app();
  assert.equal(a.run(`portraitUrl('c1',{id:'abcd'},{id:'wlorigin000000000',is_origin:1})`),'/api/characters/c1/portrait');
  assert.equal(a.run(`portraitUrl('wc1',{id:'abcd'},{id:'wl4444444444444444',is_origin:0})`),'/api/notebooks/abcd/worldlines/wl4444444444444444/portrait/wc1');
});

test('IF uploads send the line bound when the upload started',async()=>{
  const a=app();const sent=[];
  class FakeForm{constructor(){this.fields=[];}append(k,v){this.fields.push([k,v]);}}
  a.context.FormData=FakeForm;
  a.context.fetch=async(path,options)=>{sent.push({path,fields:options.body.fields});return {json:async()=>({ok:true,saved:[],errors:[]})};};
  a.run(`currentWl={id:'wl5555555555555555',is_origin:0};`);
  await a.run(`uploadFilesToNb('abcd',[{name:'n.txt'}],'wc1')`);
  assert.deepEqual(sent[0].fields.filter(([k])=>k!=='file'),[['character_id','wc1'],['worldline_id','wl5555555555555555']]);
});

test('file download links name the open line; older line-less links stay available',()=>{
  const a=app();
  assert.equal(a.run(`importDownloadUrl('f1',null)`),'/api/imports/f1/download');
  assert.equal(a.run(`importDownloadUrl('f1',{id:'wl6666666666666666',is_origin:0})`),'/api/imports/f1/download?worldline_id=wl6666666666666666');
  const j=journalApp();
  j.run(`currentWl={id:'wl7777777777777777',is_origin:0};journalState.snapshot.assets=[{id:'f2',filename:'notes.txt'}];renderNodes();`);
  assert.match(j.document.getElementById('journal-asset-list').innerHTML,/\/api\/imports\/f2\/download\?worldline_id=wl7777777777777777/);
});

test('comparing needs two chosen lines and writes nothing; borrowing sends both lines and the selected items',async()=>{
  const a=journalApp();const calls=[];
  const journalPayload={snapshot:{nodes:[],assets:[],characters:[],worlds:[]},tags:[],messages:[],tasks:[],proposals:[],batches:[],images:[],version:'v1'};
  const comparison={source:{id:'wlaaaaaaaaaaaaaaaa',name:'Origin World',version:'vs'},target:{id:'wlbbbbbbbbbbbbbbbb',name:'Modern',version:'vt'},
    notes:['Comparing reads both worldlines and changes nothing.'],
    text:{synopsis:{status:'same',source:'',target:'',borrowable:false},body:{status:'different',source:'Old <story>',target:'New',borrowable:true}},
    modules:{characters:[{status:'different',match:'history',source:{id:'c1',title:'Lin',fields:{name:'Lin',description:'Blue'}},target:{id:'wc1',title:'Lin',fields:{name:'Lin',description:'Gold'}},differing_fields:['description'],borrowable:true}],
      worlds:[{status:'only_in_source',match:null,source:{id:'w1',title:'Spell cost',fields:{}},target:null,differing_fields:[],borrowable:true}],nodes:[],assets:[]}};
  a.context.fakeJapi=async(path,body)=>{calls.push({path,body});
    if(path.includes('/worldlines/compare'))return {comparison};
    if(path.endsWith('/worldlines/borrow'))return {proposal_id:'p9',journey_id:'j9',worldline_id:'wlbbbbbbbbbbbbbbbb'};
    return journalPayload;};
  a.run(`_worldlines=[{id:'wlaaaaaaaaaaaaaaaa',name:'Origin World',is_origin:1},{id:'wlbbbbbbbbbbbbbbbb',name:'Modern',is_origin:0}];
    currentWl=_worldlines[1];japi=fakeJapi;flushSave=async()=>true;journalTab='compare';renderJournal();`);
  assert.match(a.document.getElementById('journal-workspace').innerHTML,/Source \(read only\)/);
  await assert.rejects(a.run('runCompare()'),/Choose a source and a target/);
  a.document.getElementById('compare-source').value='wlbbbbbbbbbbbbbbbb';a.document.getElementById('compare-target').value='wlbbbbbbbbbbbbbbbb';
  await assert.rejects(a.run('runCompare()'),/two different/);
  assert.equal(calls.length,0,'no request until two different lines are chosen');
  a.document.getElementById('compare-source').value='wlaaaaaaaaaaaaaaaa';
  await a.run('runCompare()');
  assert.equal(calls.length,1);
  assert.equal(calls[0].body,undefined,'comparison is a read');
  assert.match(calls[0].path,/compare\?source_worldline_id=wlaaaaaaaaaaaaaaaa&target_worldline_id=wlbbbbbbbbbbbbbbbb$/);
  const html=a.document.getElementById('compare-result').innerHTML;
  for(const text of ['Only in source','matched by shared history','Borrow selected into Modern','Origin World is not changed','Old &lt;story&gt;'])assert.ok(html.includes(text),text);
  assert.doesNotMatch(html,/Old <story>/);
  await assert.rejects(a.run('runBorrow()'),/Select at least one/);
  a.document.querySelectorAll=selector=>selector==='[data-borrow-kind]:checked'?[
    {dataset:{borrowKind:'worlds',borrowSource:'w1'}},{dataset:{borrowKind:'characters',borrowSource:'c1',borrowTarget:'wc1'}},{dataset:{borrowKind:'body'}}]:[];
  await a.run('runBorrow()');
  const borrow=calls.find(c=>c.path.endsWith('/worldlines/borrow'));
  assert.deepEqual(JSON.parse(JSON.stringify(borrow.body)),{source_worldline_id:'wlaaaaaaaaaaaaaaaa',target_worldline_id:'wlbbbbbbbbbbbbbbbb',
    items:[{kind:'worlds',source_id:'w1'},{kind:'characters',source_id:'c1',target_id:'wc1'},{kind:'body'}],expected_source_version:'vs',expected_target_version:'vt'});
  assert.equal(calls.some(c=>/\/apply$|\/edit$/.test(c.path)),false,'borrowing never approves anything');
  assert.equal(a.run('journalTab'),'review');
  assert.equal(a.run('focusedJourney'),'j9');
  assert.match(a.document.getElementById('journal-notice').textContent,/ready for your approval in Modern\. Origin World is unchanged/);
});

test('borrowing into a line that is not open keeps the author on the current line',async()=>{
  const a=journalApp();
  a.context.fakeJapi=async()=>({proposal_id:'p1',journey_id:'j1',worldline_id:'wlcccccccccccccccc'});
  a.run(`currentWl={id:'wlaaaaaaaaaaaaaaaa',is_origin:1};japi=fakeJapi;flushSave=async()=>true;journalTab='compare';
    compareState={book:currentNb,source:'wlaaaaaaaaaaaaaaaa',target:'wlcccccccccccccccc',result:{source:{name:'Origin World',version:'v1'},target:{name:'Later IF',version:'v2'}}};`);
  a.document.querySelectorAll=selector=>selector==='[data-borrow-kind]:checked'?[{dataset:{borrowKind:'body'}}]:[];
  await a.run('runBorrow()');
  assert.equal(a.run('currentWl.id'),'wlaaaaaaaaaaaaaaaa');
  assert.match(a.document.getElementById('journal-notice').textContent,/Proposal saved in Later IF\. Switch to that worldline/);
});

test('a borrowed proposal names its source and offers no follow-up request',()=>{
  const a=journalApp();
  const html=a.run(`renderProposal({id:'p1',status:'pending',base_version:'v1',data:{reply:'Prepared 1 change.',questions:[],unresolved:['Portrait not copied.'],
    _borrow:{source_name:'Origin <World>',target_name:'Modern'},changes:[{id:'borrow-1',op:'update',path:'body',before:'',after:'Old story',reason:'Borrowed',sources:['request','body'],depends_on:[]}]}})`);
  assert.match(html,/Borrowed from <strong>Origin &lt;World&gt;<\/strong> into <strong>Modern<\/strong>/);
  assert.doesNotMatch(html,/answers-submit/);
  assert.match(html,/data-jaction="proposal-apply"/);
});

function app() {
  const elements = new Map();
  const events = {};
  const document = {
    addEventListener() {},
    querySelectorAll: () => [],
    getElementById(id) {
      if (!elements.has(id)) elements.set(id, {
        value: '', textContent: '', innerHTML: '',
        classList: { add() {}, remove() {}, toggle() {} },
        children: [],
        addEventListener() {},
        appendChild(child) { this.children.push(child); },
        replaceChildren() { this.children = []; },
      });
      return elements.get(id);
    },
    createElement: () => ({ textContent: '' }),
  };
  const context = vm.createContext({ document, window: {
    addEventListener: (name, callback) => events[name] = callback,
  }, setTimeout: () => 1, clearTimeout() {}, AbortController, alert() {}, console });
  const html = fs.readFileSync(__dirname + '/index.html', 'utf8');
  const script = html.match(/<script>([\s\S]*?)<\/script>/)[1].replace(/\bboot\(\);\s*$/, '');
  vm.runInContext(script, context);
  const run = code => vm.runInContext(code, context);
  run(`currentNb = {id:'abcd',title:'Book',synopsis:'',body:'',characters:[],worlds:[]};`);
  document.getElementById('nb-title-input').value = 'Book';
  return { run, context, document, events };
}

function journalApp() {
  const a = app();
  const nodes = new Map();
  function element() {
    return {
      value: '', textContent: '', innerHTML: '', style: {}, dataset: {}, children: [],
      classList: { add() {}, remove() {}, toggle() {}, contains: () => false },
      addEventListener() {}, setAttribute() {},
      focus() {},
      appendChild(child) { this.children.push(child); },
      prepend(child) { this.children.unshift(child); },
      replaceChildren() { this.children = []; },
      querySelectorAll: () => [],
      querySelector(selector) { return get(selector); },
    };
  }
  function get(key) {
    if (!nodes.has(key)) nodes.set(key, element());
    return nodes.get(key);
  }
  a.document.getElementById = get;
  a.document.querySelector = get;
  a.document.createElement = element;
  a.document.head = element();
  a.document.body = element();
  a.context.localStorage = { getItem: () => null, setItem() {} };
  const source = fs.readFileSync(__dirname + '/journal-workspace.js', 'utf8').replace(/\bboot\(\);\s*$/, '');
  vm.runInContext(source, a.context);
  a.run(`journalState = {
    snapshot:{nodes:[],assets:[],characters:[],worlds:[]}, tags:[], messages:[], tasks:[],
    proposals:[], batches:[], images:[], version:'v1'
  };`);
  return a;
}

test('competition UI source has no hardcoded Chinese copy', () => {
  for (const file of ['index.html', 'journal-workspace.js']) {
    const source = fs.readFileSync(__dirname + '/' + file, 'utf8');
    assert.doesNotMatch(source, /\p{Script=Han}/u, file);
  }
});

test('journal renders English shelf, review, history, images, and node editor', () => {
  const a = journalApp();
  assert.match(a.run('shelfToolbar.innerHTML'), /Find a story/);
  assert.match(a.run('side.innerHTML'), /Review Changes/);
  assert.equal(a.run('nodeTab.textContent'), 'Nodes & Sources');
  a.document.getElementById('shelf-filter').value = 'all';
  a.run(`shelfData={categories:[],books:[]}; renderShelfBooks();`);
  const shelf = a.document.querySelector('.bookcase').children[0];
  assert.match(shelf.innerHTML, /Uncategorized/);
  a.run(`renderJournal();`);
  assert.match(a.document.getElementById('journal-workspace').innerHTML, /Generate proposal/);
  assert.match(a.document.getElementById('proposal-list').innerHTML, /No proposals yet/);
  a.run(`journalTab='history'; renderJournal();`);
  assert.match(a.document.getElementById('journal-workspace').innerHTML, /Agent activity/);
  a.run(`journalTab='images'; renderJournal();`);
  const images = a.document.getElementById('journal-workspace');
  assert.match(images.innerHTML, /Save uploaded candidate/);
  assert.match(images.children[0].textContent, /Gemini text mode/);
  a.run(`renderNodes(); editNode(null);`);
  assert.match(a.document.getElementById('journal-node-editor').innerHTML, /Linked sources/);
});

test('shelf collapse preferences stay with their account and tolerate unavailable storage', () => {
  const a=journalApp(),saved=new Map();
  a.context.localStorage={getItem:key=>saved.get(key)||null,setItem:(key,value)=>saved.set(key,value)};
  a.run(`currentUser={username:'alice'};shelfData={categories:[],books:[]};document.getElementById('shelf-filter').value='all';toggleShelfCategory('none');`);
  assert.deepEqual(JSON.parse(saved.get('journal-shelf-collapsed-alice')),['none']);
  assert.equal(a.run(`currentUser={username:'bob'};shelfCollapseState().has('none')`),false);
  assert.equal(a.run(`currentUser={username:'alice'};shelfCollapseState().has('none')`),true);
  a.context.localStorage={getItem(){throw new Error('blocked');},setItem(){throw new Error('blocked');}};
  assert.doesNotThrow(()=>a.run(`currentUser={username:'guest'};toggleShelfCategory('none');`));
  assert.equal(a.run(`shelfCollapseState().has('none')`),true);
});

test('search reveals matches inside collapsed categories without losing the saved preference', () => {
  const a=journalApp();
  a.run(`currentUser={username:'reader'};document.getElementById('shelf-filter').value='all';
    shelfData={categories:[{id:'cat1',name:'Fantasy'}],books:[{id:'a',title:'Lantern Ferry',category_id:'cat1',tags:[],updated_at:'2026-12-04'},{id:'b',title:'Glass Orchard',category_id:'cat1',tags:[],updated_at:'2026-12-04'}]};
    shelfCollapseState().add('cat1');renderShelfBooks();`);
  let row=a.document.querySelector('.bookcase').children.at(-1);
  assert.match(row.innerHTML,/id="shelf-books-cat1" hidden/);
  a.document.getElementById('shelf-search').value='Lantern';
  a.run(`renderShelfBooks();`);
  row=a.document.querySelector('.bookcase').children.at(-1);
  assert.match(row.innerHTML,/1 of 2 notebooks match/);
  assert.match(row.innerHTML,/aria-expanded="true"/);
  a.run(`toggleShelfCategory('cat1');`);
  assert.equal(a.run(`shelfCollapseState().has('cat1')`),true,'search does not overwrite normal collapse preferences');
  a.document.getElementById('shelf-search').value='missing title';
  a.run(`renderShelfBooks();`);
  assert.equal(a.document.querySelector('.bookcase').children.at(-1).textContent,'No stories found. Try another title or tag.');
});

test('category headers escape names and keep destructive actions inside a labeled management disclosure', () => {
  const a=journalApp();
  a.run(`document.getElementById('shelf-filter').value='all';shelfData={categories:[{id:'cat1',name:'<Fantasy & tales>'}],books:[]};renderShelfBooks();`);
  const html=a.document.querySelector('.bookcase').children.at(-1).innerHTML;
  assert.match(html,/Manage &lt;Fantasy &amp; tales&gt;/);
  assert.match(html,/<details class="shelf-category-menu">/);
  assert.match(html,/data-category-up="cat1" disabled/);
  assert.match(html,/data-category-down="cat1" disabled/);
  assert.match(html,/Removing a category keeps its notebooks/);
  assert.doesNotMatch(html,/<Fantasy & tales>/);
});

test('English journal UI preserves user-authored Chinese source text', () => {
  const a = journalApp();
  a.run(`journalState.snapshot.nodes=[{id:'scene1',title:'海边的故事',text:'她走向大海。',notes:'保留这段原文',stage:'第一章',refs:[]}];
    renderNodes(); editNode('scene1');`);
  const editor = a.document.getElementById('journal-node-editor').innerHTML;
  assert.match(editor, /Node \/ scene title/);
  assert.match(editor, /海边的故事/);
  assert.match(editor, /她走向大海。/);
  assert.match(editor, /保留这段原文/);
  assert.equal(a.run('journalState.snapshot.nodes[0].stage'), '第一章');
});

test('new notebook history has useful empty states and no unavailable archive actions', () => {
  const a = journalApp();
  a.run(`renderHistory();`);
  const html = a.document.getElementById('journal-workspace').innerHTML;
  assert.match(html, /Your story starts here/);
  assert.match(html, /No requests yet/);
  assert.match(html, /data-jaction="history-review"/);
  assert.doesNotMatch(html, /original-archive|show-archive/);
});

test('history shows safe revision actions, readable task states, and restored archive controls', () => {
  const a = journalApp();
  a.run(`journalState.has_archive=true;
    journalState.batches=[{id:'batch1',status:'undone',created_at:'2026-11-30',data:{selected:['a'],remaining:[]}}];
    journalState.tasks=[{id:'task1',status:'failed',request:{message:'Check <plot>'},error:'Try again'}];
    renderHistory();`);
  const html = a.document.getElementById('journal-workspace').innerHTML;
  assert.match(html, /Undone/);
  assert.match(html, /Failed/);
  assert.match(html, /Check &lt;plot&gt;/);
  assert.match(html, /data-jaction="task-retry"/);
  assert.doesNotMatch(html, /data-jaction="batch-undo"/);
  assert.match(html, /<details class="journal-archive">/);
  assert.match(html, /class="journal-button"[^>]*original-archive/);
  assert.match(html, /id="archive-history" hidden/);
});

test('question-only proposals focus one issue with AI checking and a defer action', () => {
  const a = journalApp();
  a.run(`journalState.proposals=[{id:'p1',status:'pending',base_version:'v1',data:{reply:'Tell me more.',questions:['What is her name?','What role does she play?'],changes:[],unresolved:['Add a character in Characters first.'],_discussion:{answers:['Mira',''],note:'Keep the red hair.'}}}];renderJournal();`);
  const html=a.document.getElementById('proposal-list').innerHTML;
  assert.match(html, /label for="answer-p1-0"/);
  assert.match(html, /id="answer-p1-0"[^>]*>Mira<\/textarea>/);
  assert.doesNotMatch(html, /label for="answer-p1-1"/);
  assert.match(html, /Keep the red hair\./);
  assert.match(html, /data-jaction="issue-resolve"/);
  assert.match(html, /data-jaction="issue-later"/);
  assert.doesNotMatch(html, /data-jaction="proposal-apply"/);
  assert.doesNotMatch(html, /Optional image candidates/);
});

test('deferred issues stay collapsed and resolved checks show evidence before the next issue', () => {
  const a=journalApp();
  a.run(`journalState.proposals=[{id:'p1',status:'pending',base_version:'v1',data:{reply:'Review',questions:['Name?','Powers?'],unresolved:[],changes:[],_issue_states:{'questions:0':{status:'resolved',explanation:'Found the name.',evidence:[{source:'char1',quote:'Isabell'}]},'questions:1':{status:'deferred'}}}}];renderJournal();activeIssueKey='p1:questions:0';renderJournal();`);
  const html=a.document.getElementById('proposal-list').innerHTML;
  assert.match(html,/Found the name/);
  assert.match(html,/View saved source/);
  assert.match(html,/data-jaction="issue-next"/);
  assert.match(html,/<details class="journal-later"><summary>Later \(1\)/);
  assert.doesNotMatch(html,/data-jaction="issue-resolve"/);
  assert.doesNotMatch(html,/data-question-index="1"/);
});

test('saving answers binds each response to its proposal and does not apply edits', async () => {
  const a = journalApp();
  const calls=[];
  a.context.fakeJapi=async(path,payload)=>{calls.push({path,payload});return {discussion:payload};};
  a.run(`journalState.proposals=[{id:'p1',status:'pending',data:{questions:['Name?','Role?']}}];japi=fakeJapi;`);
  a.document.getElementById('answer-p1-0').value='Mira';
  a.document.getElementById('answer-p1-1').value='Navigator';
  a.document.getElementById('feedback-p1').value='Keep her cautious.';
  await a.run(`saveProposalAnswers('p1')`);
  assert.equal(calls.length,1);
  assert.equal(calls[0].path,'/api/notebooks/abcd/journal/proposals/p1/answers');
  assert.deepEqual(Array.from(calls[0].payload.answers),['Mira','Navigator']);
  assert.equal(calls[0].payload.note,'Keep her cautious.');
  assert.equal(a.run('currentNb.body'),'');
});

test('AI character drafts render editable profile fields without exposing raw objects', () => {
  const a=journalApp();
  a.run(`journalState.proposals=[{id:'p1',status:'pending',base_version:'v1',data:{reply:'A draft.',questions:[],changes:[{id:'create1',op:'create_character',path:'characters/c123',before:null,after:{name:'Isabell',description:'A vampire protector. Country: undecided.'},sources:['request'],depends_on:[]}]}}];renderJournal();`);
  const html=a.document.getElementById('proposal-list').innerHTML;
  assert.match(html,/New character/);
  assert.match(html,/Draft · not created yet/);
  assert.match(html,/data-character-field="name"[^>]*value="Isabell"/);
  assert.match(html,/Character profile/);
  assert.match(html,/Country: undecided/);
  assert.match(html,/Create selected characters/);
  assert.doesNotMatch(html,/\[object Object\]|>null</);
});

test('existing profile proposals show a clear approval step and named fields', () => {
  const a=journalApp();
  a.run(`currentNb.characters=[{id:'char1',name:'Isabell',description:'Long red hair.'}];
    journalState.snapshot.characters=currentNb.characters;
    journalState.proposals=[{id:'p1',status:'pending',base_version:'v1',data:{
      _resolves:{proposal_id:'original',kind:'questions',index:0},
      reply:'I have updated her profile.',questions:[],review:[{source:'request',finding:'Add the confirmed role.'}],
      changes:[{id:'role',op:'update',path:'characters/char1/description',before:'Long red hair.',after:'Long red hair. A vampire protector.',reason:'Add the author-confirmed role.',sources:['request','char1'],depends_on:[]}]}}];renderJournal();`);
  const html=a.run('renderProposal(journalState.proposals[0])');
  assert.match(html,/Awaiting your approval/);
  assert.match(html,/AI check complete/);
  assert.match(html,/class="journal-ai-notes"[\s\S]*I have updated her profile/);
  assert.match(html,/Isabell · Character profile/);
  assert.match(html,/Currently saved/);
  assert.match(html,/Proposed text · you can edit before applying/);
  assert.match(html,/Sources: Your request, Isabell/);
  assert.match(html,/class="journal-button-primary" data-jaction="proposal-apply"[^>]*>Apply to Isabell/);
  assert.match(html,/Save draft only/);
  assert.ok(html.indexOf('data-jaction="proposal-apply"')<html.indexOf('data-jaction="proposal-save"'));
  assert.doesNotMatch(html,/characters\/char1\/description/);
});

test('proposal titles escape author text and cover story, world and node fields', () => {
  const a=journalApp();
  a.run(`journalState.snapshot.worlds=[{id:'world1',name:'The Sea'}];journalState.snapshot.nodes=[{id:'scene1',title:'Opening'}];`);
  assert.equal(a.run(`proposalTargetLabel('worlds/world1/description')`),'The Sea · Description');
  assert.equal(a.run(`proposalTargetLabel('nodes/scene1/text')`),'Opening · Scene text');
  assert.equal(a.run(`proposalTargetLabel('synopsis')`),'Synopsis');
  a.run(`currentNb.characters=[{id:'char1',name:'<Isabell & Co>'}];journalState.snapshot.characters=currentNb.characters;`);
  const html=a.run(`renderProposalChange({id:'edit1',path:'characters/char1/description',before:'',after:'Proposed',sources:['request'],depends_on:[]},{id:'p1',status:'pending',data:{changes:[]}})`);
  assert.match(html,/&lt;Isabell &amp; Co&gt;/);
  assert.doesNotMatch(html,/<Isabell/);
  assert.match(html,/\(Empty\)/);
});

test('character draft edits are sent as one structured candidate', () => {
  const a=journalApp();
  a.document.querySelectorAll=selector=>selector.startsWith('[data-create-proposal')?[
    {dataset:{changeId:'create1',characterField:'name'},value:'Isabell'},
    {dataset:{changeId:'create1',characterField:'description'},value:'A cautious protector.'},
  ]:[];
  const result=a.run(`collectProposalChanges('p1')`);
  assert.equal(result.length,1);
  assert.equal(result[0].id,'create1');
  assert.equal(result[0].after.name,'Isabell');
  assert.equal(result[0].after.description,'A cautious protector.');
});

test('existing characters can replace an unnamed draft and old restrictions are historical notes', () => {
  const a=journalApp();
  a.run(`currentNb.characters=[{id:'char1',name:'Isabell',description:''}];journalState.snapshot.characters=currentNb.characters;
    journalState.proposals=[{id:'p1',status:'pending',base_version:'v1',data:{reply:'A draft',questions:[],unresolved:['Character list path is not available for direct writing; author must use Add Character.'],changes:[{id:'create1',op:'create_character',path:'characters/new1',before:null,after:{name:'Unnamed',description:'Long red hair.'},sources:['request'],depends_on:[]}]}}];renderJournal();`);
  const html=a.document.getElementById('proposal-list').innerHTML;
  assert.match(html,/Check and complete the saved character profile/);
  assert.match(html,/historical note/);
  assert.match(html,/data-jaction="proposal-use-existing"/);
  assert.match(html,/<option value="char1">Isabell<\/option>/);
  assert.match(html,/data-jaction="proposal-apply"[^>]*disabled/);
});

test('new AI workflows reject a still-running older server before sending a generation request', async () => {
  const a=journalApp();
  const calls=[];
  a.context.fakeJapi=async path=>{calls.push(path);return {ok:true,service:'otherworld-journal'};};
  a.run('japi=fakeJapi');
  await assert.rejects(a.run('startReview()'),/older version/);
  assert.deepEqual(calls,['/api/health']);
});

test('typing a valid new character name enables creation without requiring another generation', () => {
  const a=journalApp();const button={disabled:true};
  a.run(`journalState.version='new-version';journalState.proposals=[{id:'p1',status:'pending',base_version:'old-version',data:{changes:[{id:'create1',op:'create_character',after:{name:'Unnamed',description:'Draft'}}]}}];`);
  a.document.querySelector=()=>button;
  a.document.querySelectorAll=selector=>selector.startsWith('[data-create-proposal')?[
    {dataset:{changeId:'create1',characterField:'name'},value:'Isabell'},
    {dataset:{changeId:'create1',characterField:'description'},value:'Long red hair.'},
  ]:[];
  a.run(`updateCreationButton('p1')`);
  assert.equal(button.disabled,false);
  a.run(`currentNb.characters=[{name:'Isabell'}];updateCreationButton('p1')`);
  assert.equal(button.disabled,true);
});

test('Resolve becomes available again after a provider error without losing the issue', async () => {
  const a=journalApp();const taskId='a'.repeat(32);
  const payload={snapshot:{nodes:[],assets:[],characters:[],worlds:[]},tags:[],messages:[],tasks:[],batches:[],images:[],version:'v1',
    proposals:[{id:'p1',status:'pending',base_version:'v1',data:{reply:'Check a detail',questions:[],unresolved:['Check her background.'],changes:[]}}]};
  a.context.payload=payload;
  a.context.crypto={randomUUID:()=>taskId};
  a.context.fakeJapi=async(path,body)=>{
    if(path==='/api/health')return {workflow_protocol:'creative-journeys-v3'};
    if(path.endsWith('/tasks')&&body)return {task_id:taskId};
    if(path.endsWith('/tasks/'+taskId))return {task:{status:'failed',error:'Gemini API unavailable (HTTP 503)'}};
    return payload;
  };
  a.run(`journalState=payload;japi=fakeJapi;flushSave=async()=>true;renderJournal();`);
  await a.run(`resolveIssue('p1:unresolved:0')`);
  assert.equal(a.run('reviewStarting'),false);
  assert.equal(a.run('journalTask'),null);
  const html=a.document.getElementById('proposal-list').innerHTML;
  assert.match(html,/Check her background/);
  assert.match(html,/data-jaction="issue-resolve"/);
  assert.doesNotMatch(html,/data-jaction="issue-resolve"[^>]*disabled/);
  assert.match(a.document.getElementById('journal-notice').textContent,/HTTP 503/);
});

test('failed save keeps the editor open and allows retry', async () => {
  const a = app();
  a.run(`api = async () => ({ok:false,error:'offline'}); scheduleSave();`);
  await a.run('goShelf()');
  assert.equal(a.run('currentNb.id'), 'abcd');
  assert.match(a.document.getElementById('nb-sync-hint').textContent, /offline/);
  assert.equal(a.run('editRevision > savedRevision'), true);
  a.run('api = async () => ({ok:true});');
  assert.equal(await a.run('flushSave()'), true);
  assert.equal(a.run('editRevision === savedRevision'), true);
});

test('save requests run in order and capture immutable snapshots', async () => {
  const a = app();
  const calls = [];
  const releases = [];
  a.context.fakeApi = (method, path, payload) => {
    calls.push({ path, payload });
    return new Promise(resolve => releases.push(resolve));
  };
  a.run('api = fakeApi;');
  a.document.getElementById('body-text').value = 'First draft';
  a.run('scheduleSave();');
  const first = a.run('flushSave()');
  await new Promise(setImmediate);
  a.document.getElementById('body-text').value = 'Second draft';
  a.run('scheduleSave();');
  const second = a.run('flushSave()');
  await new Promise(setImmediate);
  assert.equal(calls.length, 1);
  assert.equal(calls[0].payload.body, 'First draft');
  releases[0]({ok:true});
  await new Promise(setImmediate);
  assert.equal(calls[1].payload.body, 'Second draft');
  releases[1]({ok:true});
  await new Promise(setImmediate);
  // First flush also waits for edits made while its request was in flight.
  if (releases[2]) releases[2]({ok:true});
  assert.equal(await first, true);
  assert.equal(await second, true);
  assert.equal(a.run('editRevision === savedRevision'), true);
});

test('closing warns about unsaved changes, and stops warning after save', async () => {
  const a = app();
  a.run('api = async () => ({ok:true}); scheduleSave();');
  let warned = false;
  a.events.beforeunload({preventDefault() { warned = true; }});
  assert.equal(warned, true);
  await a.run('flushSave()');
  warned = false;
  a.events.beforeunload({preventDefault() { warned = true; }});
  assert.equal(warned, false);
});

test('failed save prevents signing out', async () => {
  const a = app();
  const paths = [];
  a.context.fakeApi = async (method, path) => { paths.push(path); return {ok:false,error:'offline'}; };
  a.run('api = fakeApi;');
  await a.run('doLogout()');
  assert.equal(paths.includes('/api/logout'), false);
  assert.equal(a.run('currentNb.id'), 'abcd');
});

test('AI request waits for save, and save failure keeps the message', async () => {
  const a = app();
  const paths = [];
  a.context.fakeApi = async (method, path) => { paths.push(path); return {ok:false,error:'offline'}; };
  a.run('api = fakeApi; aiConfigured = true;');
  a.document.getElementById('ai-input').value = 'Develop Mira';
  await a.run('sendAiMessage()');
  assert.equal(paths.includes('/api/ai/chat'), false);
  assert.equal(a.document.getElementById('ai-input').value, 'Develop Mira');
  assert.equal(a.run('chatBusy'), false);
});

test('late AI result cannot enter a different notebook conversation', async () => {
  const a = app();
  let release;
  a.context.fakeApi = async (method, path) => path === '/api/ai/chat'
    ? new Promise(resolve => { release = resolve; }) : {ok:true};
  a.run('api = fakeApi; aiConfigured = true;');
  a.document.getElementById('ai-input').value = 'Develop Mira';
  const pending = a.run('sendAiMessage()');
  await new Promise(setImmediate);
  assert.equal(typeof release, 'function');
  a.run(`currentNb = {id:'second',title:'Other',characters:[],worlds:[]}; chatHistory = []; chatBusy = false;`);
  a.document.getElementById('ai-messages').replaceChildren();
  release({ok:true,reply:'Private reply for first notebook',sources:[]});
  await pending;
  assert.equal(a.document.getElementById('ai-messages').children.length, 0);
  assert.equal(a.run('chatHistory.length'), 0);
});
