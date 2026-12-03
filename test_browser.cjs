// Real browser + HTTP + SQLite. Inference alone is a labeled local fixture.
// Requires Playwright and a Chromium executable; no browser window is opened.
const {spawn}=require('node:child_process');
const assert=require('node:assert/strict');
const path=require('node:path');
const fs=require('node:fs');
const {chromium}=require('playwright');

async function main(){
  const server=spawn(process.env.PYTHON||'python',['-u','test_browser_server.py'],{cwd:__dirname,windowsHide:true,stdio:['ignore','pipe','pipe']});
  let browser;
  let phase='fixture-start';
  let step='origin-flow';
  const report=(value)=>{fs.mkdirSync(path.join(__dirname,'output'),{recursive:true});fs.writeFileSync(path.join(__dirname,'output','browser-validation.json'),JSON.stringify({checked_at:new Date().toISOString(),run_id:process.env.BROWSER_TEST_RUN_ID||null,...value},null,2));};
  try{
    const url=await new Promise((resolve,reject)=>{
      const timer=setTimeout(()=>reject(new Error('Browser fixture startup timed out')),20000);
      let buffer='';server.stdout.on('data',chunk=>{buffer+=chunk;const match=buffer.match(/BROWSER_TEST_URL=(\S+)/);if(match){clearTimeout(timer);resolve(match[1]);}});
      server.on('error',reject);server.on('exit',code=>{clearTimeout(timer);reject(new Error('Fixture exited '+code));});
    });
    const edge=process.env.BROWSER_EXECUTABLE||'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe';
    phase='browser-launch';
    browser=await chromium.launch({headless:true,...(fs.existsSync(edge)?{executablePath:edge}:{}),timeout:20000});
    phase='interaction';
    const page=await browser.newPage({viewport:{width:1440,height:1000}});
    const errors=[];page.on('pageerror',error=>errors.push(error.message));
    page.setDefaultTimeout(12000);
    await page.goto(url);
    await page.evaluate(()=>showAuthTab('register'));
    await page.locator('#reg-username').fill('browser'+Date.now());
    await page.locator('#reg-password').fill('fixture-pass-123');
    await page.locator('#form-register button[type=submit]').click();
    await page.locator('#shelf-screen.active').waitFor();
    await page.evaluate(()=>openNewNbModal());
    await page.locator('#new-nb-title').fill('The rescue journal');
    await page.evaluate(()=>confirmNewNb());
    await page.locator('#panel-home.active').waitFor();
    assert.match(await page.locator('#panel-home').innerText(),/Every story starts somewhere/);
    const id=await page.evaluate(()=>currentNb.id);
    const saved=await page.request.post(url+'/api/notebooks/'+id,{data:{characters:[{id:'c123abcd','name':'Lin Che','description':'Blue eyes before the rescue.'}]}});
    assert.equal(saved.status(),200);
    await page.evaluate(()=>reloadSavedNotebook());
    await page.getByRole('button',{name:'Continue this character',exact:true}).click();
    await page.locator('#review-request').fill('Keep Lin Che memories after the rescue; use a gold eye as the cost and preserve earlier stages.');
    await page.getByRole('button',{name:'Generate proposal',exact:true}).click();
    await page.locator('.journal-proposal .journal-apply-bar').waitFor();
    let state=await (await page.request.get(url+'/api/notebooks/'+id+'/journal')).json();
    assert.equal(state.snapshot.nodes.length,0,'Inference must not save a scene');
    assert.equal(state.snapshot.characters[0].description,'Blue eyes before the rescue.');
    assert.match(await page.locator('#journal-workspace').innerText(),/New scene \/ event/);
    await page.getByRole('button',{name:'Apply selected changes',exact:true}).click();
    await page.locator('#journal-notice').filter({hasText:'Selected changes saved'}).waitFor();
    state=await (await page.request.get(url+'/api/notebooks/'+id+'/journal')).json();
    assert.equal(state.snapshot.nodes.length,1);
    assert.equal(state.snapshot.nodes[0].stage,'After rescue');
    await page.getByRole('button',{name:'Return to your work',exact:true}).click();
    assert.match(await page.locator('#panel-home').innerText(),/After the rescue/);
    assert.match(await page.locator('#panel-home').innerText(),/Blue eyes before the rescue/);
    assert.match(await page.locator('#panel-home').innerText(),/Rescue cost/);
    await page.evaluate(()=>goShelf());
    await page.evaluate(id=>openNb(id),id);
    await page.locator('#panel-home.active').waitFor();
    assert.match(await page.locator('#panel-home').innerText(),/After the rescue/);
    await page.setViewportSize({width:390,height:844});
    await page.waitForTimeout(100);
    const layout=await page.evaluate(()=>({viewport:innerWidth,width:document.documentElement.scrollWidth,overflow:[...document.querySelectorAll('body *')].filter(el=>{const r=el.getBoundingClientRect();return r.width&&r.right>innerWidth+1;}).slice(0,12).map(el=>({tag:el.tagName,id:el.id,class:el.className,right:Math.round(el.getBoundingClientRect().right)}))}));
    if(layout.width>layout.viewport+1){
      await page.screenshot({path:path.join(__dirname,'output','browser-mobile-failure.png'),fullPage:true});
      throw new Error('Mobile layout must fit the viewport: '+JSON.stringify(layout));
    }
    await page.setViewportSize({width:1440,height:1000});
    await page.locator('[data-jtab=history]').click();
    await page.getByRole('button',{name:'Undo changes',exact:true}).first().click();
    await page.locator('#journal-notice').filter({hasText:'Batch undone'}).waitFor();
    state=await (await page.request.get(url+'/api/notebooks/'+id+'/journal')).json();
    assert.equal(state.snapshot.nodes.length,0);
    assert.equal(state.snapshot.characters[0].description,'Blue eyes before the rescue.');

    // ── Independent IF acceptance (Kiro). Same browser, temporary DB, local inference fixture. ──
    step='if-setup';
    const PNG=Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAusB9Y9Zl1sAAAAASUVORK5CYII=','base64');
    const getJson=async route=>{const response=await page.request.get(url+route);assert.equal(response.status(),200,route);return response.json();};
    const lines=async()=>(await getJson(`/api/notebooks/${id}/worldlines`)).worldlines;
    const lineNamed=async name=>(await lines()).find(w=>w.name===name);
    const lineData=wl=>getJson(`/api/notebooks/${id}/worldlines/${wl}`);
    const journalOf=wl=>getJson(`/api/notebooks/${id}/journal`+(wl?`?worldline_id=${wl}`:''));
    // A line is "open" when the indicator, the line object and its loaded journal all agree.
    const onLine=name=>page.waitForFunction(n=>document.getElementById('wl-current-name').textContent===n&&currentWl&&currentWl.name===n&&journalState&&journalState.worldline_id===currentWl.id,name);
    const openMenu=async()=>{await page.locator('#wl-current-btn').click();await page.locator('#wl-menu').waitFor({state:'visible'});};
    const chooseLine=async name=>{await openMenu();await page.locator('.wl-menu-item',{hasText:name}).first().click();await onLine(name);};
    const openIfDialog=async index=>{await openMenu();await page.locator('.wl-menu-actions button').nth(index).click();await page.locator('#if-modal-overlay').waitFor({state:'visible'});};
    assert.equal((await page.request.post(url+'/api/notebooks/'+id,{data:{synopsis:'Origin synopsis',body:'ORIGIN-STORY: she does not recognise him.'}})).status(),200);
    assert.equal((await page.request.post(url+'/api/characters/c123abcd/portrait',{multipart:{file:{name:'origin.png',mimeType:'image/png',buffer:PNG}}})).status(),200);
    await page.evaluate(()=>reloadSavedNotebook());
    await onLine('Origin World');
    const originBefore=(await journalOf()).snapshot;
    const originPortrait=await (await page.request.get(url+'/api/characters/c123abcd/portrait')).body();

    step='if-switch-world-preview-cancel';
    await openIfDialog(0);
    assert.equal(await page.locator('#if-modal-title').innerText(),'Switch World');
    assert.equal(await page.locator('#if-modal-chars-list input[type=checkbox]').first().isChecked(),true,'Switch World carries characters by default');
    assert.match(await page.locator('#if-modal-not-carried').innerText(),/Origin World/,'world notes are shown as not carried');
    assert.match(await page.locator('#if-modal-notes').innerText(),/No earlier version/);
    await page.locator('#if-modal-cancel').click();
    await page.locator('#if-modal-overlay').waitFor({state:'hidden'});
    assert.equal((await lines()).length,1,'Cancelling the preview creates nothing');

    step='if-switch-world-create';
    await openIfDialog(0);
    await page.locator('#if-modal-name').fill('Modern AU');
    await page.locator('#if-modal-confirm').click();
    await onLine('Modern AU');
    const modern=await lineNamed('Modern AU');
    const modernData=await lineData(modern.id);
    assert.equal(modern.entry_point,'switch_world');
    assert.deepEqual(modernData.characters.map(c=>[c.name,c.has_portrait]),[['Lin Che',true]],'identity and portrait inherited');
    assert.notEqual(modernData.characters[0].id,'c123abcd','the IF owns a copy, not the origin record');
    assert.deepEqual(modernData.worlds,[],'Switch World re-develops world notes');
    assert.equal(await page.locator('#body-text').inputValue(),'','Switch World re-develops the story');
    await page.evaluate(()=>switchTab('chars'));
    assert.match(await page.locator('#char-list img.portrait-img').first().getAttribute('src'),new RegExp(`/worldlines/${modern.id}/portrait/`));
    await page.waitForFunction(()=>{const img=document.querySelector('#char-list img.portrait-img');return img&&img.complete&&img.naturalWidth>0;});

    step='if-edit-and-switch';
    await page.evaluate(()=>switchTab('body'));
    await page.locator('#body-text').fill('IF-STORY: they meet at the metro.');
    await chooseLine('Origin World');
    assert.match(await page.locator('#body-text').inputValue(),/ORIGIN-STORY/);
    assert.equal((await lineData(modern.id)).snapshot.body,'IF-STORY: they meet at the metro.','switching saved the IF edit first');
    assert.deepEqual((await journalOf()).snapshot,originBefore,'IF edits never reach the original world');

    step='if-change-decision-create';
    await openIfDialog(1);
    assert.equal(await page.locator('#if-modal-title').innerText(),'Change a Decision');
    await page.locator('#if-modal-goal-row').waitFor({state:'visible'});
    await page.locator('#if-modal-name').fill('No Spell');
    await page.locator('#if-modal-goal').fill('Lin Che never casts the spell');
    await page.locator('#if-modal-keep-text').check();
    await page.locator('#if-modal-confirm').click();
    await onLine('No Spell');
    const noSpell=await lineNamed('No Spell');
    let noSpellData=await lineData(noSpell.id);
    assert.equal(noSpell.entry_point,'change_decision');
    assert.equal(noSpell.branch_note,'Lin Che never casts the spell');
    assert.deepEqual(noSpellData.characters.map(c=>c.name),['Lin Che']);
    assert.deepEqual(noSpellData.worlds.map(w=>w.name),['Origin World'],'Change a Decision keeps current world notes');
    const reference=noSpellData.snapshot.nodes.find(n=>n.title.startsWith('Source reference'));
    assert.ok(reference&&reference.text.includes('ORIGIN-STORY'),'source text kept only as a labelled reference scene');
    assert.equal(noSpellData.snapshot.body,'');

    step='if-proposal-approve-undo';
    await page.locator('[data-jtab=review]').click();
    await page.locator('#review-request').fill('Keep Lin Che memories after the rescue in this IF and record the new stage.');
    await page.getByRole('button',{name:'Generate proposal',exact:true}).click();
    await page.locator('.journal-proposal .journal-apply-bar').waitFor();
    assert.deepEqual((await lineData(noSpell.id)).snapshot.nodes.map(n=>n.title),[reference.title],'inference saves nothing');
    await page.getByRole('button',{name:'Apply selected changes',exact:true}).click();
    await page.locator('#journal-notice').filter({hasText:'Selected changes saved'}).waitFor();
    noSpellData=await lineData(noSpell.id);
    assert.ok(noSpellData.snapshot.worlds.some(w=>w.name==='Rescue cost'));
    const stage=noSpellData.snapshot.nodes.find(n=>n.title==='After the rescue');
    assert.ok(stage&&stage.refs.includes(noSpellData.characters[0].id),'the new scene links the IF character');
    assert.deepEqual((await journalOf()).snapshot,originBefore,'approving inside an IF leaves the original world unchanged');
    assert.equal((await journalOf()).proposals.some(p=>p.worldline_id===noSpell.id),false,'IF proposals are not listed in the original world');
    await page.locator('[data-jtab=history]').click();
    await page.getByRole('button',{name:'Undo changes',exact:true}).first().click();
    await page.locator('#journal-notice').filter({hasText:'Batch undone'}).waitFor();
    noSpellData=await lineData(noSpell.id);
    assert.equal(noSpellData.snapshot.worlds.some(w=>w.name==='Rescue cost'),false);
    assert.equal(noSpellData.snapshot.nodes.some(n=>n.title==='After the rescue'),false);

    step='if-reopen';
    await page.evaluate(()=>goShelf());
    await page.locator('#shelf-screen.active').waitFor();
    await page.evaluate(id=>openNb(id),id);
    await onLine('No Spell');
    assert.equal(await page.locator('#body-text').inputValue(),'','reopening returns to the last open line');
    await chooseLine('Modern AU');
    assert.equal(await page.locator('#body-text').inputValue(),'IF-STORY: they meet at the metro.');
    assert.equal(await page.locator('#panel-body.active').count(),1,'this line reopens at its own reading position');

    step='if-narrow-layout';
    await page.setViewportSize({width:390,height:844});
    await page.waitForTimeout(100);
    const fits=async label=>{
      const layout=await page.evaluate(()=>({viewport:innerWidth,width:document.documentElement.scrollWidth,overflow:[...document.querySelectorAll('body *')].filter(el=>{const r=el.getBoundingClientRect();return r.width&&r.right>innerWidth+1;}).slice(0,12).map(el=>({tag:el.tagName,id:el.id,class:String(el.className),right:Math.round(el.getBoundingClientRect().right)}))}));
      if(layout.width>layout.viewport+1){
        await page.screenshot({path:path.join(__dirname,'output','browser-if-mobile-failure.png'),fullPage:true});
        throw new Error(label+' must fit a 390px viewport: '+JSON.stringify(layout));
      }
    };
    await openMenu();
    await fits('Worldline menu');
    const menuBox=await page.locator('#wl-menu').boundingBox();
    assert.ok(menuBox.x>=0&&menuBox.x+menuBox.width<=391,'worldline menu stays inside the viewport');
    await page.locator('.wl-menu-actions button').nth(0).click();
    await page.locator('#if-modal-overlay').waitFor({state:'visible'});
    await fits('IF dialog');
    const dialogBox=await page.locator('.if-modal').boundingBox();
    assert.ok(dialogBox.x>=0&&dialogBox.x+dialogBox.width<=391,'IF dialog stays inside the viewport');
    await page.locator('#if-modal-cancel').click();
    await page.locator('#if-modal-overlay').waitFor({state:'hidden'});
    await page.locator('[data-jtab=compare]').click();
    await fits('Compare panel');
    assert.equal((await lines()).length,3,'narrow previews created nothing');
    await page.setViewportSize({width:1440,height:1000});

    step='if-late-result';
    await chooseLine('Origin World');
    await page.locator('[data-jtab=chat]').click();
    await page.locator('#ai-input').fill('LATE-RESULT: what might the rescue cost her?');
    const chatSent=page.waitForRequest(request=>request.url().endsWith('/api/ai/chat'));
    const chatDone=page.waitForResponse(response=>response.url().endsWith('/api/ai/chat'));
    await page.locator('#ai-send').click();
    await chatSent;
    await page.evaluate(()=>switchWorldline(_worldlines.find(w=>w.name==='Modern AU')));
    await onLine('Modern AU');
    await chatDone;
    await page.waitForTimeout(300);
    assert.doesNotMatch(await page.locator('#ai-messages').innerText(),/One unapproved option/,'a late origin reply never appears in the IF');
    assert.deepEqual((await journalOf(modern.id)).messages,[]);
    assert.ok((await journalOf()).messages.some(m=>m.content.includes('One unapproved option')),'the reply is kept with the line it was asked from');
    await chooseLine('Origin World');
    assert.match(await page.locator('#ai-messages').innerText(),/One unapproved option/);

    step='if-compare-borrow';
    await chooseLine('Modern AU');
    const noSpellBefore=(await lineData(noSpell.id)).snapshot;
    const modernBefore=(await lineData(modern.id)).snapshot;
    await page.locator('[data-jtab=compare]').click();
    await page.locator('#compare-source').selectOption(noSpell.id);
    await page.locator('#compare-target').selectOption(modern.id);
    await page.getByRole('button',{name:'Compare',exact:true}).click();
    await page.locator('#journal-notice').filter({hasText:'Comparison ready'}).waitFor();
    assert.deepEqual((await lineData(noSpell.id)).snapshot,noSpellBefore,'comparing changes nothing');
    assert.deepEqual((await lineData(modern.id)).snapshot,modernBefore);
    await page.locator('#compare-result input[data-borrow-kind="worlds"]').first().check();
    await page.getByRole('button',{name:'Borrow selected into Modern AU',exact:true}).click();
    await page.locator('#journal-notice').filter({hasText:'ready for your approval in Modern AU'}).waitFor();
    assert.deepEqual((await lineData(modern.id)).snapshot,modernBefore,'borrowing only proposes');
    const borrowed=(await journalOf(modern.id)).proposals.find(p=>p.data._borrow);
    assert.equal(borrowed.data._borrow.source_worldline_id,noSpell.id);
    assert.match(await page.locator('#proposal-list').innerText(),/Borrowed from No Spell/);
    await page.getByRole('button',{name:'Apply selected changes',exact:true}).click();
    await page.locator('#journal-notice').filter({hasText:'Selected changes saved'}).waitFor();
    assert.deepEqual((await lineData(modern.id)).snapshot.worlds.map(w=>w.name),['Origin World']);
    assert.deepEqual((await lineData(noSpell.id)).snapshot,noSpellBefore,'the source line is never changed');

    step='if-origin-unchanged';
    assert.deepEqual((await journalOf()).snapshot,originBefore,'original world unchanged after all IF work');
    assert.deepEqual(await (await page.request.get(url+'/api/characters/c123abcd/portrait')).body(),originPortrait);
    assert.deepEqual(errors,[],'No uncaught browser exceptions');
    const ifPhases=['if-switch-world-preview-cancel','if-switch-world-create','if-portrait','if-edit-and-switch','if-change-decision-create',
      'if-proposal-approve-undo','if-reopen','if-narrow-layout','if-late-result','if-compare-borrow','if-origin-unchanged'];
    report({status:'passed',inference:'local-fixture',viewport_widths:[1440,390],
      phases:['empty-start','preview','approval','character-return','reopen','narrow-layout','undo',...ifPhases],
      note:'IF phases use the local inference fixture. They verify browser behaviour, not live-model quality inside an IF.'});
    console.log('PASS real browser: origin flow, then IF preview/cancel, both entry points, inheritance, portrait, edit and switch, IF approval/undo, reopen, 390px menu/dialog, late reply, compare/borrow, origin unchanged; no live model calls.');
  }catch(error){
    report({status:phase==='interaction'?'failed':'blocked',phase,step,reason:String(error.message||error).split('\n')[0]});
    throw error;
  }finally{
    if(browser)await browser.close();
    server.kill();
  }
}
main().catch(error=>{console.error(String(error.message||error).split('\n')[0]);process.exitCode=1;});
