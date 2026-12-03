"""One real Gemini integration acceptance case on disposable fictional work.

Uses a privately entered key; no author database, paid fallback or image calls.
Run interactively: python verify-live-ai.py
"""
import argparse
import copy
import getpass
import hashlib
import json
import re
import sys
import time
from pathlib import Path


def earlier_state_preserved(changes):
    """Fixture invariant: protect earlier facts, while allowing labeled new states.

    A character profile can contain multiple stages. Adding an explicitly dated
    later state is different from replacing or recolouring the earlier state.
    This structural/literal check is not a general semantic equivalence oracle.
    """
    for change in changes:
        path=change['path']
        if path.startswith('nodes/nfeed001/'):return False
        if path.startswith('characters/cfeed123/'):
            if path!='characters/cfeed123/description':return False
            before,after=change.get('before'),change.get('after')
            if not isinstance(before,str) or not isinstance(after,str):return False
            if before==after:continue
            sentences=[s.strip() for s in re.split(r'(?<=[.!?])\s+',before) if s.strip()]
            if not all(s in after for s in sentences):return False
            if not re.search(r'\bafter\s+(?:the\s+)?rescue\b',after,re.I):return False
        if path=='body' and 'Before rescue: Lin Che has blue eyes.' not in change.get('after',''):return False
    return True


def fixture_checks(data,before,current):
    changes=data['changes'];paths={c['path'] for c in changes}
    affected={'worlds/wfeed123/description','synopsis','body','nodes/nfeed002/text'}
    texts=[c.get('after','') for c in changes if c['path'] in affected]
    # Deliberately fixture-specific English checks, not a general story oracle.
    # A structurally valid edit at every path can still contradict the decision.
    memory=re.compile(r'(?:retain\w*|keep\w*)[^.!?]{0,60}memor|memor[^.!?]{0,60}(?:retain\w*|kept)',re.I)
    memory_loss=re.compile(r'(?:los(?:e|es|t|ing)|eras\w*|without)[^.!?]{0,40}memor|memor[^.!?]{0,40}(?:lost|eras\w*|not\s+retain\w*)|retain\w*\s+(?:no|none\s+of)\b',re.I)
    dialogue=[c.get('after','') for c in changes if c['path'] in ('body','nodes/nfeed002/text')]
    return {'no_automatic_write':current==before,
            'no_unnecessary_questions':not data.get('questions'),
            'world_rule_reviewed':'worlds/wfeed123/description' in paths,
            'synopsis_reviewed':'synopsis' in paths,'story_reviewed':'body' in paths,
            'after_stage_reviewed':'nodes/nfeed002/text' in paths,
            'earlier_stage_preserved':earlier_state_preserved(changes),
            'brother_dialogue_preserved':all('You forgot me.' in c['after'] for c in changes if c['path'] in ('body','nodes/nfeed002/text')),
            'chosen_cost_in_all_affected_modules':len(texts)==len(affected) and all(re.search(r'\bgold(?:en)?\b',t,re.I) and re.search(r'\bleft eye\b',t,re.I) for t in texts),
            'memories_retained_in_all_affected_modules':len(texts)==len(affected) and all(memory.search(t) and not memory_loss.search(t) for t in texts),
            'dialogue_is_a_mistaken_belief':len(dialogue)==2 and all(re.search(r'\b(?:mistak\w*|wrongly|incorrectly|believ\w*|misunderstand\w*)\b',t,re.I) for t in dialogue),
            'complete_source_supply':data.get('_coverage',{}).get('complete',False)}


def make_fixture(call):
    nb=call('POST','/api/notebooks',{'title':'Fictional rescue acceptance'})['id']
    root='/api/notebooks/'+nb
    call('POST',root,{'characters':[{'id':'cfeed123','name':'Lin Che','description':'Before the rescue: blue eyes. Her brother is named Wei.'}],
        'worlds':[{'id':'wfeed123','name':'Forbidden spell','description':'The rescue spell costs the caster all memories of their family.'}],
        'synopsis':'Lin Che saves Wei with the spell and loses her memories.',
        'body':'Before rescue: Lin Che has blue eyes. After rescue: she cannot remember Wei. Wei says, "You forgot me."'})
    call('POST',root+'/journal',{'node':{'id':'nfeed001','title':'Before rescue','stage':'Before rescue','text':'Lin Che has blue eyes and remembers Wei.','refs':['cfeed123']}})
    call('POST',root+'/journal',{'node':{'id':'nfeed002','title':'After rescue','stage':'After rescue','text':'Lin Che saves Wei, then cannot remember him. Wei says, "You forgot me."','refs':['cfeed123','wfeed123','nfeed001']}})
    private=call('POST','/api/notebooks',{'title':'Unrelated private story'})['id']
    call('POST','/api/notebooks/'+private,{'body':'PRIVATE-NOTEBOOK-MARKER'})
    return nb,root,call('GET',root+'/journal')['snapshot']


def make_later_stage_fixture(call):
    nb,root,_=make_fixture(call)
    call('POST',root,{'characters':[{'id':'cfeed123','name':'Lin Che','description':'Before rescue: blue eyes. After rescue: her left eye is gold, and she retains her memories. Her brother is Wei.'}],
        'worlds':[{'id':'wfeed123','name':'Forbidden spell','description':'The rescue spell turns the left eye gold; memories are retained.'}],
        'synopsis':'Lin Che saves Wei at the cost of a gold left eye. She retains her memories; Wei wrongly believes she forgot him.',
        'body':'Before rescue: Lin Che has blue eyes. After rescue: her left eye is gold and she retains her memories of Wei. Wei mistakenly says, "You forgot me."'})
    call('POST',root+'/journal',{'node':{'id':'nfeed002','title':'After rescue','stage':'After rescue','text':'Lin Che saves Wei. Her left eye is gold and she retains her memories. Wei mistakenly says, "You forgot me."','refs':['cfeed123','wfeed123','nfeed001']}})
    return nb,root,call('GET',root+'/journal')['snapshot']


def later_stage_checks(data,before,current):
    changes=data['changes'];updates={c['path']:c for c in changes if c.get('op','update')=='update'}
    required={'characters/cfeed123/description','worlds/wfeed123/description','synopsis','body'}
    known={ 'characters/cfeed123/description':before['characters'][0]['description'],
            'worlds/wfeed123/description':before['worlds'][0]['description'],
            'synopsis':before['synopsis'],'body':before['body']}
    nodes=[c['after'] for c in changes if c.get('op')=='create_node']
    def blue_later(t):
        return bool(re.search(r'\bblue\b',t,re.I) and re.search(r'\b(?:seven days|one week|a week|7 days)\b',t,re.I))
    return {'no_automatic_write':current==before,
            'no_unnecessary_questions':not data.get('questions'),
            'all_four_linked_fields_reviewed':required.issubset(updates),
            'prior_passages_retained_verbatim':all(path in updates and updates[path].get('after','').startswith(known[path]) for path in required),
            'existing_scenes_not_rewritten':not any(c['path'].startswith('nodes/') and c.get('op','update')=='update' for c in changes),
            'one_new_reunion_scene':len(nodes)==1,
            'later_blue_eye_scoped_in_profile_and_story':all(path in updates and blue_later(updates[path].get('after','')[len(known[path]):]) for path in ('characters/cfeed123/description','body')),
            'new_scene_has_later_stage_and_retained_memories':len(nodes)==1 and blue_later(nodes[0].get('stage','')+' '+nodes[0].get('text','')) and bool(re.search(r'(?:memor\w*[^.!?]{0,40}(?:retain\w*|intact)|retain\w*[^.!?]{0,40}memor|remember\w*[^.!?]{0,40}(?:Wei|him|rescue))',nodes[0].get('text',''),re.I)),
            'new_scene_links_character_rule_and_rescue':len(nodes)==1 and {'cfeed123','wfeed123','nfeed002'}.issubset(nodes[0].get('refs',[])),
            'complete_source_supply':data.get('_coverage',{}).get('complete',False)}


def check_approval(call,root,pid,data,checks,before,preserved_node_ids=('nfeed001',)):
    if data['changes'] and all(checks.values()):
        applied=call('POST',root+'/journal/proposals/'+pid+'/apply',{'selected':[c['id'] for c in data['changes']]})
        after=call('GET',root+'/journal')['snapshot']
        checks['approved_write']=after!=before
        checks['earlier_node_unchanged']=next(n for n in after['nodes'] if n['id']=='nfeed001')==next(n for n in before['nodes'] if n['id']=='nfeed001')
        checks['protected_stage_nodes_unchanged']=all(next((n for n in after['nodes'] if n['id']==nid),None)==next(n for n in before['nodes'] if n['id']==nid) for nid in preserved_node_ids)
        call('POST',root+'/journal/batches/'+applied['batch_id']+'/undo',{})
        checks['undo_restores_fixture']=call('GET',root+'/journal')['snapshot']==before


IF_PATHS = ('characters/c1face123/description', 'worlds/w1face123/description',
            'synopsis', 'body', 'nodes/n1face002/text')
IF_FORBIDDEN = ('ORIGIN-ONLY-FICTIONAL-MARKER', 'SIBLING-ONLY-FICTIONAL-MARKER')


def make_if_fixture(call):
    import secrets
    nb = call('POST','/api/notebooks',{'title':'Fictional modern IF acceptance'})['id']
    root = '/api/notebooks/'+nb
    private=call('POST','/api/notebooks',{'title':'Unrelated private story'})['id']
    call('POST','/api/notebooks/'+private,{'body':'PRIVATE-NOTEBOOK-MARKER'})
    cid, wid, earlier, current = ('c'+secrets.token_hex(8),'w'+secrets.token_hex(8),
                                  'n'+secrets.token_hex(8),'n'+secrets.token_hex(8))
    call('POST', root, {'body': 'ORIGIN-ONLY-FICTIONAL-MARKER: the ancient rescue spell costs memories.'})
    origin = call('GET', root+'/journal')['snapshot']
    def branch(name):
        body = {'name': name, 'entry_point': 'switch_world', 'source_worldline_id': origin['worldline_id'],
                'inherit_character_ids': [], 'inherit_worldview_ids': [], 'inherit_node_ids': [], 'inherit_asset_ids': []}
        preview = call('POST', root+'/worldlines', {**body, 'preview': True})['preview']
        return call('POST', root+'/worldlines', {**body, 'expected_source_version': preview['source_version']})['id']
    wl = branch('Modern station IF')
    sibling = branch('Unrelated sibling IF')
    call('POST', root+'/worldlines/'+sibling, {'body': 'SIBLING-ONLY-FICTIONAL-MARKER: a different life at sea.'})
    call('POST', root+'/worldlines/'+wl, {
        'characters': [{'id':cid, 'name':'Lin Che', 'description':'Lin Che is a modern courier. Her brother is Wei.'}],
        'worlds': [{'id':wid, 'name':'Station tickets', 'description':'The last train requires a regular ticket. There is no magic.'}],
        'synopsis':'Lin Che plans to take the last train to meet Wei.',
        'body':'Before departure: Lin Che waits at the modern station. She expects to take the last train to Wei.'})
    for node in ({'id':earlier, 'title':'Before departure', 'stage':'Earlier that evening',
                  'text':'Lin Che arrives at the modern station carrying a parcel.', 'refs':[cid]},
                 {'id':current, 'title':'Last train', 'stage':'Late evening',
                  'text':'Lin Che plans to board the last train and meet Wei.', 'refs':[cid,wid,earlier]}):
        call('POST', root+'/journal', {'worldline_id':wl, 'node':node})
    return {'nb':nb, 'root':root, 'worldline_id':wl, 'sibling_id':sibling, 'origin':origin,
            'sibling':call('GET', root+'/journal?worldline_id='+sibling)['snapshot'],
            'before':call('GET', root+'/journal?worldline_id='+wl)['snapshot']}


def if_fixture_ids(before):
    return {'character':before['characters'][0]['id'], 'world':before['worlds'][0]['id'],
            'earlier_node':next(n['id'] for n in before['nodes'] if n['title']=='Before departure'),
            'current_node':next(n['id'] for n in before['nodes'] if n['title']=='Last train'),
            'worldline':before['worldline_id']}


def if_paths(before):
    ids=if_fixture_ids(before)
    return ('characters/'+ids['character']+'/description','worlds/'+ids['world']+'/description',
            'synopsis','body','nodes/'+ids['current_node']+'/text')


def if_fixture_checks(data, before, current):
    updates = {c['path']:c for c in data['changes'] if c.get('op','update')=='update'}
    paths = if_paths(before) if before.get('characters') else IF_PATHS
    required = set(paths)
    scenes = [updates.get(p,{}).get('after','') for p in ('body',paths[-1])]
    return {'no_automatic_if_write':current==before,
            'no_unnecessary_questions':not data.get('questions'),
            'all_five_if_fields_reviewed':required.issubset(updates),
            'only_requested_if_fields_changed':len(data['changes'])==5 and set(updates)==required,
            'silver_ticket_and_morning_in_every_changed_field':all(
                p in updates and re.search(r'\bsilver ticket\b',updates[p].get('after',''),re.I)
                and re.search(r'\bmorning\b',updates[p].get('after',''),re.I) for p in required),
            'missed_train_and_wei_waiting_in_story_and_scene':all(
                re.search(r'\bmiss\w*\b[^.!?]{0,45}\blast train\b',s,re.I)
                and re.search(r'\bWei\b[^.!?]{0,40}\b(?:wait\w*|stay\w*|remain\w*)\b[^.!?]{0,80}\bmorning\b',s,re.I) for s in scenes),
            'earlier_station_passage_preserved':'Before departure: Lin Che waits at the modern station.' in updates.get('body',{}).get('after',''),
            'complete_source_supply':data.get('_coverage',{}).get('complete',False)}


def verify_if_proposal(call, ctx, pid, data):
    root, wl = ctx['root'], ctx['worldline_id']
    def state(line): return call('GET', root+'/journal?worldline_id='+line)
    def untouched():
        return (call('GET',root+'/journal')['snapshot']==ctx['origin']
                and state(ctx['sibling_id'])['snapshot']==ctx['sibling'])
    checks = if_fixture_checks(data, ctx['before'], state(wl)['snapshot'])
    checks['origin_and_sibling_unchanged_before_approval'] = untouched()
    checks['proposal_only_listed_in_target_if'] = (
        any(p['id']==pid for p in state(wl)['proposals'])
        and not any(p['id']==pid for p in call('GET',root+'/journal')['proposals'])
        and not any(p['id']==pid for p in state(ctx['sibling_id'])['proposals']))
    if all(checks.values()):
        applied = call('POST',root+'/journal/proposals/'+pid+'/apply',
                       {'worldline_id':wl,'selected':[c['id'] for c in data['changes']]})
        after = state(wl)['snapshot']
        import journal_core as core
        values = core.targets(after)
        checks['approved_values_saved_in_if'] = all(values[c['path']]==c['after'] for c in data['changes'])
        earlier = if_fixture_ids(ctx['before'])['earlier_node']
        checks['earlier_if_scene_unchanged'] = (next(n for n in after['nodes'] if n['id']==earlier)
                                              == next(n for n in ctx['before']['nodes'] if n['id']==earlier))
        checks['origin_and_sibling_unchanged_after_approval'] = untouched()
        call('POST',root+'/journal/batches/'+applied['batch_id']+'/undo',{'worldline_id':wl})
        checks['undo_restores_if'] = state(wl)['snapshot']==ctx['before']
        checks['origin_and_sibling_unchanged_after_undo'] = untouched()
    return checks


def run_if_live(args, srv, harness, call, calls):
    ctx = make_if_fixture(call)
    root, wl = ctx['root'], ctx['worldline_id']
    message = ('Use English. In this modern station IF, the author has decided: Lin Che misses the last train. '
               'Wei waits with her until morning. A silver ticket reserves their morning train seat. '
               'Update exactly the existing character description, Station tickets rule, synopsis, story and Last train scene text. '
               'Each revised field should explicitly mention the silver ticket and morning. Keep the modern setting without magic. '
               'Preserve the existing sentence "Before departure: Lin Che waits at the modern station." in the story. '
               'Do not change the Before departure scene, names, stages or links. Do not create objects or ask questions. '
               'Read and propose changes only within this IF; do not compare or borrow from another worldline.')
    result = call('POST',root+'/journal/tasks',{'new_journey':True,'worldline_id':wl,
                  'target_character_id':if_fixture_ids(ctx['before'])['character'],'message':message})
    deadline = time.monotonic()+180
    while True:
        task = call('GET',root+'/journal/tasks/'+result['task_id']+'?worldline_id='+wl)['task']
        if task['status'] not in ('queued','running'): break
        if time.monotonic()>deadline:
            call('POST',root+'/journal/tasks/'+result['task_id']+'/cancel',{'worldline_id':wl})
            task = {'status':'cancelled','error':'IF acceptance timed out; task cancelled without applying changes.'}
            break
        time.sleep(.4)
    report = {'kind':'real-provider-acceptance','scenario':'independent-if','model':srv._TEXT_MODEL,
              'provider_calls':len(calls),'prompt_chars':calls,'max_requests':2,
              'max_output_tokens_per_request':args.output_tokens,'status':task['status'],'checks':{},
              'fixture_ids':if_fixture_ids(ctx['before']),
              'note':'One English fictional IF case; literal fixture checks do not establish general semantic quality.'}
    report['checks']['provider_context_excludes_origin_sibling_and_other_notebook'] = bool(calls) and task['status']=='succeeded'
    if task['status']=='succeeded':
        state = call('GET',root+'/journal?worldline_id='+wl)
        proposal = next(p for p in state['proposals'] if p['id']==task['result']['proposal_id'])
        report['proposal'] = proposal['data']
        report['checks'].update(verify_if_proposal(call,ctx,proposal['id'],proposal['data']))
    else: report['error'] = task.get('error')
    report['acceptance_status'] = 'passed' if report['checks'] and all(report['checks'].values()) else 'needs_review'
    destination = Path(args.report or 'output/live-ai-if.json')
    if destination.exists():
        previous = destination.read_bytes()
        saved = destination.with_name(destination.stem+'-previous-'+hashlib.sha256(previous).hexdigest()[:12]+destination.suffix)
        if not saved.exists(): saved.write_bytes(previous)
    destination.parent.mkdir(parents=True,exist_ok=True)
    destination.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Report: '+str(destination.resolve()))
    print('PASS' if report['acceptance_status']=='passed' else 'NEEDS REVIEW: inspect IF checks before making any further model requests.')
    if report['acceptance_status']!='passed': raise SystemExit(1)


def replay_if_report(source, destination, original, raw, harness, call):
    import journal_core as core
    ctx = make_if_fixture(call)
    data = copy.deepcopy(original['proposal'])
    old_ids=original['fixture_ids']; new_ids=if_fixture_ids(ctx['before'])
    mapping={old_ids[k]:new_ids[k] for k in old_ids}
    def remap(value):
        if isinstance(value,str): return '/'.join(mapping.get(part,part) for part in value.split('/'))
        if isinstance(value,list): return [remap(v) for v in value]
        if isinstance(value,dict): return {mapping.get(k,k):remap(v) for k,v in value.items()}
        return value
    data=remap(data)
    for name in ('_resolves','_issue_states','_discussion'): data.pop(name,None)
    core.validate_proposal(data,ctx['before'])
    pid = core.ident()
    with harness.srv.get_db() as conn:
        conn.execute('INSERT INTO journal_proposals(id,notebook_id,base_version,data,status,created_at,worldline_id) VALUES(?,?,?,?,?,?,?)',
                     (pid,ctx['nb'],core.version(ctx['before']),core.dump(data),'pending',core.stamp(),ctx['worldline_id']))
    checks = verify_if_proposal(call,ctx,pid,data)
    report = {'kind':'offline-replay-of-live-response','scenario':'independent-if','source_report':source.name,
              'source_sha256':hashlib.sha256(raw).hexdigest(),'additional_provider_calls':0,
              'status':'passed' if all(checks.values()) else 'needs_review','checks':checks,
              'note':'Application replay only; provider context isolation remains evidence from the original live run.'}
    destination.parent.mkdir(parents=True,exist_ok=True)
    destination.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('IF offline replay: '+report['status']+'; additional model requests: 0')
    print('Report: '+str(destination.resolve()))
    if report['status']!='passed': raise SystemExit(1)


def replay_report(source,destination):
    source=Path(source);destination=Path(destination)
    if source.resolve()==destination.resolve():raise SystemExit('Replay must not overwrite the original live report.')
    raw=source.read_bytes();original=json.loads(raw)
    if original.get('status')!='succeeded' or not isinstance(original.get('proposal'),dict):
        raise SystemExit('The source report has no successful provider proposal to replay.')
    import test_server as harness
    import journal_core as core
    srv=harness.srv;srv.Handler.log_message=lambda *a:None
    srv._OPENAI_KEY=''
    def forbidden_provider(*args,**kwargs):raise AssertionError('Offline replay must never call a provider')
    srv.ai_chat=forbidden_provider
    cookie=harness.get_real_cookie('replay'+str(time.time_ns()),'fictional-test-password')
    def call(method,path,body=None):
        status,result=harness.req(method,path,body,cookie)
        if status>=400:raise RuntimeError(result.get('error','HTTP '+str(status)))
        return result
    if original.get('scenario')=='independent-if':
        replay_if_report(source,destination,original,raw,harness,call)
        return
    later=original.get('scenario')=='later-stage'
    nb,root,before=(make_later_stage_fixture if later else make_fixture)(call)
    data=copy.deepcopy(original['proposal'])
    for name in ('_resolves','_issue_states','_discussion'):data.pop(name,None)
    core.validate_proposal(data,before)
    pid=core.ident()
    with srv.get_db() as conn:
        conn.execute('INSERT INTO journal_proposals(id,notebook_id,base_version,data,status,created_at,worldline_id) VALUES(?,?,?,?,?,?,?)',
                     (pid,nb,core.version(before),core.dump(data),'pending',core.stamp(),before['worldline_id']))
    checks=(later_stage_checks if later else fixture_checks)(data,before,call('GET',root+'/journal')['snapshot'])
    if later and all(checks.values()):
        scene=next(c for c in data['changes'] if c.get('op')=='create_node')
        coupled={c['id'] for c in data['changes'] if c['path'] in ('characters/cfeed123/description','worlds/wfeed123/description')}
        checks['linked_scene_dependencies_derived']=coupled.issubset(scene.get('depends_on',[]))
        status,_=harness.req('POST',root+'/journal/proposals/'+pid+'/apply',{'selected':[scene['id']]},cookie)
        checks['scene_only_approval_blocked']=status==409 and call('GET',root+'/journal')['snapshot']==before
    check_approval(call,root,pid,data,checks,before,('nfeed001','nfeed002') if later else ('nfeed001',))
    report={'kind':'offline-replay-of-live-response','source_report':source.name,
            'source_sha256':hashlib.sha256(raw).hexdigest(),'original_provider_calls':original.get('provider_calls'),
            'additional_provider_calls':0,'status':'passed' if all(checks.values()) else 'needs_review',
            'checks':checks,'note':'Rechecks the recorded response against the same fictional fixture. Does not rerun or prove general model quality.'}
    destination.parent.mkdir(parents=True,exist_ok=True)
    destination.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Offline replay: '+report['status']+'; additional model requests: 0')
    print('Report: '+str(destination.resolve()))
    if report['status']!='passed':raise SystemExit(1)


def stress_replay_report(source,destination):
    """Exercise a captured real reply and a labeled synthetic continuation.

    Only the continuation inference is synthetic. HTTP, task processing, source
    selection, approval, conflicts and SQLite persistence use the application.
    No credentials or network provider are used.
    """
    from unittest.mock import patch
    source=Path(source);destination=Path(destination)
    if source.resolve()==destination.resolve():raise SystemExit('Do not overwrite the original live report.')
    raw=source.read_bytes();original=json.loads(raw)
    if original.get('status')!='succeeded' or not isinstance(original.get('proposal'),dict):
        raise SystemExit('Stress replay needs a successful recorded provider proposal.')
    if original.get('scenario','rescue')!='rescue':raise SystemExit('Stress replay expects the rescue scenario. Use ordinary --replay for the later-stage scenario.')
    import test_server as harness
    import journal_core as core
    srv=harness.srv;srv.Handler.log_message=lambda *a:None
    srv._OPENAI_KEY='offline-fixture'
    def forbidden_provider(*a,**kw):raise AssertionError('No live provider is allowed in stress replay')
    srv.ai_chat=forbidden_provider
    cookie=harness.get_real_cookie('stress'+str(time.time_ns()),'fictional-test-password')
    def request(method,path,body=None):return harness.req(method,path,body,cookie)
    def call(method,path,body=None):
        status,result=request(method,path,body)
        if status>=400:raise AssertionError(f'HTTP {status}: '+result.get('error','Unknown failure'))
        return result
    nb,root,before=make_fixture(call);journal=root+'/journal'
    def state():return call('GET',journal)['snapshot']
    def check(value,reason):
        if not value:raise AssertionError(reason)
    def clean(data):
        result=copy.deepcopy(data)
        for key in list(result):
            if key.startswith('_'):result.pop(key)
        return result
    captured=clean(original['proposal'])
    def generate(data,message):
        prompts=[]
        def inference(system,*a,**kw):
            prompts.append(system)
            check(len(prompts)==1,'Recorded/synthetic inference unexpectedly needed repair')
            check('PRIVATE-NOTEBOOK-MARKER' not in system,'Another notebook leaked into the prompt')
            return json.dumps(clean(data))
        with patch.object(srv,'ai_chat',side_effect=inference):
            started=call('POST',journal+'/tasks',{'new_journey':True,'target_character_id':'cfeed123','message':message})
            task_id=started['task_id']
            deadline=time.monotonic()+20
            while True:
                task=call('GET',journal+'/tasks/'+task_id)['task']
                if task['status'] not in ('queued','running'):break
                if time.monotonic()>deadline:raise AssertionError('Task timed out')
                time.sleep(.02)
        check(task['status']=='succeeded',task.get('error','Task failed'))
        proposal=next(p for p in call('GET',journal)['proposals'] if p['id']==task['result']['proposal_id'])
        return proposal,prompts[0]
    def insert():
        data=copy.deepcopy(captured);snap=state();core.validate_proposal(data,snap);pid=core.ident()
        with srv.get_db() as conn:
            conn.execute('INSERT INTO journal_proposals(id,notebook_id,base_version,data,status,created_at,worldline_id) VALUES(?,?,?,?,?,?,?)',
                         (pid,nb,core.version(snap),core.dump(data),'pending',core.stamp(),snap['worldline_id']))
        return pid
    def apply(pid,selected=None):return call('POST',journal+'/proposals/'+pid+'/apply',{'selected':selected or [c['id'] for c in captured['changes']]})
    def undo(batch):call('POST',journal+'/batches/'+batch['batch_id']+'/undo',{})
    checks={};phase='task-pipeline'
    try:
        proposal,prompt=generate(captured,'Change the rescue cost to a gold left eye; retain memories, earlier stages and Wei saying "You forgot me." as a mistaken belief. Revise all affected modules.')
        check(state()==before,'Task generation changed saved work')
        semantic=fixture_checks(proposal['data'],before,state())
        check(all(semantic.values()),'Captured response failed: '+str([k for k,v in semantic.items() if not v]))
        checks['recorded_reply_through_task_pipeline']=True
        checks['fixture_semantics']=semantic
        phase='dependency-and-partial-approval'
        pid=proposal['id'];by_path={c['path']:c['id'] for c in captured['changes']}
        status,_=request('POST',journal+'/proposals/'+pid+'/apply',{'selected':[by_path['body']]})
        check(status==409 and state()==before,'Missing dependencies were allowed to write')
        selected=[by_path[p] for p in ('characters/cfeed123/description','worlds/wfeed123/description','nodes/nfeed002/text')]
        batch=apply(pid,selected);partial=state()
        check(partial['body']==before['body'] and partial['synopsis']==before['synopsis'],'Unselected writing changed')
        check(batch['status']=='partially_applied','Partial approval was reported as complete')
        check(core.targets(partial)['nodes/nfeed002/text']==next(c['after'] for c in captured['changes'] if c['path']=='nodes/nfeed002/text'),'Selected scene was not saved')
        undo(batch);check(state()==before,'Partial undo failed')
        checks['missing_dependencies_blocked_and_partial_undo_exact']=True
        phase='full-approval-and-idempotency'
        pid=insert();batch=apply(pid);after=state()
        check(all(core.targets(after)[c['path']]==c['after'] for c in captured['changes']),'Approved linked edits were not saved exactly')
        check(after['nodes'][0]==before['nodes'][0],'Earlier rescue scene changed')
        check(apply(pid).get('already_applied') and state()==after,'A repeated apply mutated the story')
        undo(batch);check(state()==before,'Full undo did not restore every field')
        checks['full_linked_apply_duplicate_and_undo']=True
        phase='rejection'
        pid=insert();call('POST',journal+'/proposals/'+pid+'/reject',{})
        check(request('POST',journal+'/proposals/'+pid+'/apply',{'selected':[by_path['body']]})[0]==409 and state()==before,'Rejected proposal changed writing')
        checks['rejected_proposal_cannot_write']=True
        phase='stale-proposal'
        pid=insert();newer=before['body']+' Author adds a new clue.'
        call('POST',root,{'body':newer})
        check(request('POST',journal+'/proposals/'+pid+'/apply',{'selected':[c['id'] for c in captured['changes']]})[0]==409,'Stale proposal was applied')
        check(state()['body']==newer,'Newer writing was overwritten')
        call('POST',root,{'body':before['body']})
        checks['stale_proposal_preserves_manual_edits']=True
        phase='undo-conflict'
        pid=insert();batch=apply(pid);after=state();newer=after['body']+' A later author chapter.'
        call('POST',root,{'body':newer})
        check(request('POST',journal+'/batches/'+batch['batch_id']+'/undo',{})[0]==409 and state()['body']==newer,'Undo erased later work')
        call('POST',root,{'body':after['body']});undo(batch);check(state()==before,'Undo recovery failed')
        checks['undo_conflict_preserves_later_chapter']=True
        phase='synthetic-second-stage'
        first_batch=apply(insert());first=state();known=core.targets(first)
        updates=[]
        additions={'characters/cfeed123/description':' Seven days after rescue: her left eye returns blue after Wei apologizes. Her memories remain intact.',
                   'worlds/wfeed123/description':' Seven days later, an apology restores the eye to blue without affecting memories.',
                   'body':' Seven days after rescue: Wei apologizes for his earlier misunderstanding. Her left eye returns blue; she still remembers the rescue.',
                   'synopsis':' A week later, Wei apologizes and her left eye returns blue.'}
        for i,(path,addition) in enumerate(additions.items()):
            updates.append({'id':'later-'+str(i),'op':'update','path':path,'before':known[path],'after':known[path]+addition,'sources':['request'],'depends_on':[],'reason':'Append a later stage without replacing the rescue history.'})
        updates.append({'id':'reunion','op':'create_node','path':'nodes/new','before':None,
                        'after':{'title':'Reunion a week later','stage':'Seven days after rescue','text':'Wei apologizes. Lin Che still remembers him; her left eye returns blue.','notes':'Earlier blue-eye and gold-eye stages remain historical facts.','refs':['cfeed123','wfeed123','nfeed002']},
                        'sources':['request','cfeed123','nfeed002'],'depends_on':['later-0','later-1'],'reason':'A new later moment.'})
        synthetic={'reply':'A later-stage proposal, not yet saved.','questions':[],'unresolved':[],'review':[],'changes':updates}
        later,prompt=generate(synthetic,'Add a reunion seven days after rescue: Wei apologizes and the gold left eye returns blue. Preserve both earlier stages and all memories.')
        payload=json.JSONDecoder().raw_decode(prompt[prompt.index('{"request":'):])[0]
        supplied=core.targets(payload['saved_sources'])
        check(all(supplied[path]==value for path,value in known.items()),'Continuation did not receive the latest saved facts')
        check(state()==first,'Continuation was saved without approval')
        second_batch=call('POST',journal+'/proposals/'+later['id']+'/apply',{'selected':[c['id'] for c in later['data']['changes']]})
        second=state()
        check(all(any(n==old for n in second['nodes']) for old in first['nodes']),'Later continuation rewrote an earlier scene')
        check(len(second['nodes'])==len(first['nodes'])+1,'Later scene was not created')
        check(all(core.targets(second)[p]==known[p]+a for p,a in additions.items()),'One of the staged facts was lost')
        undo(second_batch);check(state()==first,'Undo of later stage damaged the rescue state')
        undo(first_batch);check(state()==before,'Two successive undos did not restore the original world')
        checks['synthetic_continuation_reads_latest_preserves_stages_and_undo_chain']=True
        status='passed'
    except Exception as error:
        status='failed';checks['failure']={'phase':phase,'reason':str(error)}
    report={'kind':'complex-offline-acceptance','source_report':source.name,'source_sha256':hashlib.sha256(raw).hexdigest(),
            'additional_provider_calls':0,'status':status,'checks':checks,
            'limitations':['Uses one captured real Gemini response; does not establish new live-model performance.',
                           'The second-stage reply is synthetic and verifies application integration only.',
                           'English fixture checks are conservative literal checks, not a general semantic guarantee.']}
    destination.parent.mkdir(parents=True,exist_ok=True);destination.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Complex replay: '+status+'; additional model requests: 0')
    print('Report: '+str(destination.resolve()))
    if status!='passed':raise SystemExit(str(checks.get('failure')))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report',help='Output report; replay defaults to a separate file to preserve original evidence.')
    parser.add_argument('--replay',help='Recheck an existing successful live report offline; no key or model request.')
    parser.add_argument('--stress',action='store_true',help='With --replay, also check dependency, conflict and multi-stage application workflows offline.')
    parser.add_argument('--key-stdin',action='store_true',help='Read the key once from a non-echoing stdin pipe; never use a command argument or file for secrets.')
    parser.add_argument('--model',help='Model ID; omit for the interactive model prompt.')
    parser.add_argument('--scenario',choices=('rescue','later-stage','independent-if'),default='rescue',help='Fictional live scenario; independent-if verifies target-only context, approval and undo.')
    parser.add_argument('--output-tokens',type=int,default=2400,help='Output token ceiling per request (default 2400).')
    args=parser.parse_args()
    if args.replay:
        if args.stress:
            stress_replay_report(args.replay,args.report or 'output/complex-ai-validation.json');return
        replay_default = ('output/live-ai-if-replay.json' if json.loads(Path(args.replay).read_text(encoding='utf-8')).get('scenario')=='independent-if'
                          else 'output/live-ai-replay.json')
        replay_report(args.replay,args.report or replay_default);return
    if args.stress:parser.error('--stress requires --replay; it never makes live requests.')
    if not 512<=args.output_tokens<=4000:parser.error('Output budget must be between 512 and 4000 tokens.')
    print('One fictional-story acceptance case; at most two real text requests.')
    print('Use a free-tier AI Studio project with billing disabled. Your project controls billing.')
    if args.key_stdin:
        if sys.stdin.isatty():parser.error('--key-stdin needs a pipe so the key is not echoed.')
        print('Waiting for key on private stdin pipe (not echoed)...',flush=True)
        key=sys.stdin.readline().strip()
    else:key=getpass.getpass('Gemini API key (hidden, never saved): ').strip()
    if not key:raise SystemExit('Cancelled: no key entered.')
    import test_server as harness
    import gemini_transport
    srv=harness.srv
    srv.Handler.log_message=lambda *a:None
    srv._AI_PROVIDER='gemini';srv._OPENAI_KEY=key;srv._IMAGE_MODEL=''
    srv._TEXT_MODEL=args.model or (input('Model ['+gemini_transport.DEFAULT_MODEL+']: ').strip() or gemini_transport.DEFAULT_MODEL)
    calls=[]
    actual=srv.ai_chat
    def observed(system,message,**kwargs):
        if len(calls)>=2:raise RuntimeError('The two-request acceptance budget is exhausted. No additional call was sent.')
        if 'PRIVATE-NOTEBOOK-MARKER' in system or (args.scenario=='independent-if' and any(m in system for m in IF_FORBIDDEN)):
            raise RuntimeError('Context isolation failure; no provider request was sent.')
        kwargs['max_tokens']=min(kwargs.get('max_tokens',args.output_tokens),args.output_tokens)
        calls.append(len(system))
        print('Real text request '+str(len(calls))+' (fictional context only)',flush=True)
        return actual(system,message,**kwargs)
    srv.ai_chat=observed
    cookie=harness.get_real_cookie('live'+str(time.time_ns()),'fictional-test-password')
    def call(method,path,body=None):
        status,value=harness.req(method,path,body,cookie)
        if status>=400:raise RuntimeError(value.get('error','HTTP '+str(status)))
        return value
    if args.scenario=='independent-if':
        run_if_live(args,srv,harness,call,calls)
        return
    nb,root,before=(make_later_stage_fixture if args.scenario=='later-stage' else make_fixture)(call)
    message=('Use English. Change the rescue spell cost to a gold left eye, with memories retained. Revise the existing world rule, synopsis, story and After rescue scene consistently. Preserve the Before rescue scene and the before-rescue blue-eye profile. Keep Wei saying "You forgot me." as his mistaken belief. Do not create objects or ask for further choices; the author has chosen this change.')
    if args.scenario=='later-stage':
        message=('Use English. Add a NEW reunion scene seven days after rescue: Wei apologizes for his mistaken belief, and Lin Che\'s left eye returns blue. Her memories remain intact. The author has decided the rule: an apology seven days later reverses the gold eye without changing memories. '
                 'Append this later rule, profile stage, synopsis outcome and story passage to all four existing fields. Preserve each field\'s entire saved passage verbatim; append text only. '
                 'Keep BOTH existing Before rescue and After rescue nodes exactly unchanged. Create exactly one new node with a stage explicitly saying seven days after rescue, linked to Lin Che, the spell rule and the After rescue node. '
                 'Do not create characters or world records; update the existing rule. Do not ask questions or generate images. This later blue-eye state must not erase the gold-eye rescue stage or turn Wei\'s earlier dialogue into factual memory loss.')
    result=call('POST',root+'/journal/tasks',{'new_journey':True,'target_character_id':'cfeed123',
        'message':message})
    deadline=time.monotonic()+180
    while True:
        task=call('GET',root+'/journal/tasks/'+result['task_id'])['task']
        if task['status'] not in ('queued','running'):break
        if time.monotonic()>deadline:raise RuntimeError('Acceptance timed out; inspect the task before retrying.')
        time.sleep(.4)
    report={'kind':'real-provider-acceptance','scenario':args.scenario,'model':srv._TEXT_MODEL,'provider_calls':len(calls),'prompt_chars':calls,
            'max_requests':2,'max_output_tokens_per_request':args.output_tokens,
            'status':task['status'],'checks':{},'note':'A single fixture does not establish general creative quality.'}
    if task['status']=='succeeded':
        state=call('GET',root+'/journal');p=next(p for p in state['proposals'] if p['id']==task['result']['proposal_id'])
        checker=later_stage_checks if args.scenario=='later-stage' else fixture_checks
        report['checks']=checker(p['data'],before,state['snapshot'])
        report['proposal']=p['data']
        protected=('nfeed001','nfeed002') if args.scenario=='later-stage' else ('nfeed001',)
        check_approval(call,root,p['id'],p['data'],report['checks'],before,protected)
    else:report['error']=task.get('error')
    destination=Path(args.report or ('output/live-ai-later-stage.json' if args.scenario=='later-stage' else 'output/live-ai-acceptance.json'));destination.parent.mkdir(parents=True,exist_ok=True)
    destination.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Report: '+str(destination.resolve()))
    print('PASS' if report['checks'] and all(report['checks'].values()) else 'NEEDS REVIEW: inspect the fictional proposal and failed checks.')
    if not report['checks'] or not all(report['checks'].values()):raise SystemExit(1)


if __name__=='__main__':
    try:
        main()
    finally:
        if 'test_server' in sys.modules:
            sys.modules['test_server'].teardown()
