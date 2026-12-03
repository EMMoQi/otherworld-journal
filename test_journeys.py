"""End-to-end creative journeys, provider failures and context limits.

Real HTTP/application/SQLite boundaries; only provider inference is mocked.
No author data or remote calls. Run: python -W error::ResourceWarning test_journeys.py
"""
import copy
import contextlib
import importlib.util
import io
import json
import tempfile
import threading
from pathlib import Path
import unittest
from unittest.mock import patch

import context_policy
import test_journal as flows

srv = flows.srv
_acceptance_spec=importlib.util.spec_from_file_location('live_acceptance',Path(__file__).with_name('verify-live-ai.py'))
acceptance=importlib.util.module_from_spec(_acceptance_spec)
_acceptance_spec.loader.exec_module(acceptance)


class Journeys(unittest.TestCase):
    setUp = flows.Workflows.setUp
    call = flows.Workflows.call
    state = flows.Workflows.state
    poll = flows.Workflows.poll

    def generate(self, output, message='Develop the rescue event', **options):
        with patch.object(srv, '_OPENAI_KEY', 'test'), patch.object(srv, 'ai_chat', return_value=json.dumps(output)) as model:
            status, result = self.call('POST',self.path+'/tasks', {'message':message, **options})
            self.assertEqual(status,202,result)
            task=self.poll(result['task_id'])
        return task,model

    def draft(self, changes):
        return {'reply':'Review these connected developments.','questions':[], 'unresolved':[], 'review':[], 'changes':changes}

    def test_later_stage_live_cli_fixture_approval_and_undo_without_real_provider(self):
        def inference(system,*args,**kwargs):
            payload=json.JSONDecoder().raw_decode(system[system.index('{"request":'):])[0]
            known=flows.core.targets(payload['saved_sources'])
            paths=['characters/cfeed123/description','worlds/wfeed123/description','synopsis','body']
            changes=[{'id':'later'+str(i),'op':'update','path':p,'before':known[p],
                      'after':known[p]+' Seven days after rescue: Wei apologizes; her left eye returns blue and memories are retained.',
                      'sources':['request'],'depends_on':[]} for i,p in enumerate(paths)]
            changes.append({'id':'reunion','op':'create_node','path':'nodes/new','before':None,
                            'after':{'title':'Reunion','stage':'Seven days after rescue','text':'Her left eye returns blue; memories retained. Wei apologizes.','notes':'The earlier stages remain.','refs':['cfeed123','wfeed123','nfeed002']},
                            'sources':['request','nfeed002'],'depends_on':['later0','later1']})
            return json.dumps(self.draft(changes))
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'fixture-only.json'
            with patch.object(acceptance.sys,'argv',['verify-live-ai.py','--scenario','later-stage','--model','fixture','--report',str(output)]), \
                    patch.object(acceptance.getpass,'getpass',return_value='test-only'), \
                    patch.multiple(srv,_OPENAI_KEY='',_AI_PROVIDER='gemini',_TEXT_MODEL='fixture',_IMAGE_MODEL=''), \
                    patch.object(srv,'ai_chat',side_effect=inference) as model,contextlib.redirect_stdout(io.StringIO()):
                acceptance.main()
            report=json.loads(output.read_text(encoding='utf-8'))
            self.assertEqual(report['scenario'],'later-stage')
            self.assertTrue(all(report['checks'].values()),report)
            self.assertEqual(model.call_count,1)
            self.assertTrue(report['checks']['protected_stage_nodes_unchanged'])

    def test_if_live_cli_and_offline_replay_without_real_provider(self):
        def inference(system,*args,**kwargs):
            self.assertFalse(any(m in system for m in acceptance.IF_FORBIDDEN))
            self.assertNotIn('PRIVATE-NOTEBOOK-MARKER',system)
            self.assertLessEqual(kwargs['max_tokens'],2400)
            payload=json.JSONDecoder().raw_decode(system[system.index('{"request":'):])[0]
            known=flows.core.targets(payload['saved_sources'])
            changes=[{'id':'if'+str(i),'op':'update','path':path,'before':known[path],
                      'after':known[path]+' Lin Che misses the last train; Wei waits with her until morning. A silver ticket reserves their morning train seat.',
                      'sources':['request'],'depends_on':[]} for i,path in enumerate(acceptance.if_paths(payload['saved_sources']))]
            return json.dumps(self.draft(changes))
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'mock-if.json'
            replay=Path(directory)/'mock-if-replay.json'
            with patch.object(acceptance.sys,'argv',['verify-live-ai.py','--scenario','independent-if','--model','fixture','--report',str(output)]), \
                    patch.object(acceptance.getpass,'getpass',return_value='test-only'), \
                    patch.multiple(srv,_OPENAI_KEY='',_AI_PROVIDER='gemini',_TEXT_MODEL='fixture',_IMAGE_MODEL=''), \
                    patch.object(srv,'ai_chat',side_effect=inference) as model,contextlib.redirect_stdout(io.StringIO()):
                acceptance.main()
                report=json.loads(output.read_text(encoding='utf-8'))
                self.assertEqual(report['scenario'],'independent-if')
                self.assertEqual(report['acceptance_status'],'passed',report)
                self.assertTrue(report['checks']['undo_restores_if'])
                self.assertTrue(report['checks']['origin_and_sibling_unchanged_after_approval'])
                self.assertEqual(model.call_count,1)
                acceptance.replay_report(output,replay)
                checked=json.loads(replay.read_text(encoding='utf-8'))
                self.assertEqual(checked['status'],'passed',checked)
                self.assertEqual(checked['additional_provider_calls'],0)

    def test_if_live_cli_refuses_contaminated_context_before_provider_call(self):
        original=acceptance.make_if_fixture
        def contaminated(call):
            ctx=original(call)
            call('POST',ctx['root']+'/worldlines/'+ctx['worldline_id'],
                 {'body':ctx['before']['body']+' ORIGIN-ONLY-FICTIONAL-MARKER'})
            ctx['before']=call('GET',ctx['root']+'/journal?worldline_id='+ctx['worldline_id'])['snapshot']
            return ctx
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'mock-blocked-if.json'
            with patch.object(acceptance.sys,'argv',['verify-live-ai.py','--scenario','independent-if','--model','fixture','--report',str(output)]), \
                    patch.object(acceptance.getpass,'getpass',return_value='test-only'), \
                    patch.object(acceptance,'make_if_fixture',side_effect=contaminated), \
                    patch.multiple(srv,_OPENAI_KEY='',_AI_PROVIDER='gemini',_TEXT_MODEL='fixture',_IMAGE_MODEL=''), \
                    patch.object(srv,'ai_chat') as provider,contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaises(SystemExit):acceptance.main()
                provider.assert_not_called()
            report=json.loads(output.read_text(encoding='utf-8'))
            self.assertEqual(report['provider_calls'],0)
            self.assertEqual(report['status'],'failed')
            self.assertFalse(report['checks']['provider_context_excludes_origin_sibling_and_other_notebook'])

    def test_if_acceptance_rejects_missing_links_and_wrong_decision(self):
        before={'body':'Before departure: Lin Che waits at the modern station.'}
        data={'questions':[],'_coverage':{'complete':True},'changes':[
            {'op':'update','path':path,'after':before['body']+' Lin Che misses the last train. Wei waits until morning. A silver ticket reserves a morning seat.'}
            for path in acceptance.IF_PATHS]}
        self.assertTrue(all(acceptance.if_fixture_checks(data,before,before).values()))
        bad=copy.deepcopy(data);bad['changes'].pop()
        self.assertFalse(acceptance.if_fixture_checks(bad,before,before)['all_five_if_fields_reviewed'])
        bad=copy.deepcopy(data);bad['changes'][0]['after']='A gold eye pays for the last train.'
        self.assertFalse(acceptance.if_fixture_checks(bad,before,before)['silver_ticket_and_morning_in_every_changed_field'])
        bad=copy.deepcopy(data);bad['changes'].append({'path':'nodes/n1face001/text','after':'Rewritten history'})
        self.assertFalse(acceptance.if_fixture_checks(bad,before,before)['only_requested_if_fields_changed'])

    def test_new_rule_and_stage_scene_preview_apply_reload_and_undo(self):
        before=self.state()['snapshot']
        changes=[{'id':'rule','op':'create_world','path':'worlds/new','before':None,
                  'after':{'name':'Forbidden spell','description':'The rescue costs one blue eye, not memories.'},
                  'sources':['request'],'reason':'Author changed the cost','depends_on':[]},
                 {'id':'rescue','op':'create_node','path':'nodes/new','before':None,
                  'after':{'title':'After the rescue','text':'Lin Che remembers her brother. Her left eye is gold.',
                           'stage':'After rescue','notes':'Her brother believes she forgot him. Keep the earlier blue-eye artwork.',
                           'refs':[self.cid,'rule']},
                  'sources':['request',self.cid],'reason':'A new state, without replacing earlier stages','depends_on':['rule']}]
        task,model=self.generate(self.draft(changes))
        self.assertEqual(task['status'],'succeeded',task)
        self.assertEqual(self.state()['snapshot'],before)
        p=self.state()['proposals'][0];rule,scene=p['data']['changes']
        self.assertIn(rule['path'].split('/')[1],scene['after']['refs'])
        self.assertEqual(self.call('POST',self.path+'/proposals/'+p['id']+'/apply',{'selected':['rescue']})[0],409)
        status,result=self.call('POST',self.path+'/proposals/'+p['id']+'/apply',{'selected':['rule','rescue']})
        self.assertEqual(status,200,result)
        saved=self.state()['snapshot']
        self.assertEqual(saved['characters'][0]['description'],'Blue eyes')
        self.assertEqual(saved['nodes'][0]['stage'],'After rescue')
        self.assertIn('Forbidden spell',[w['name'] for w in saved['worlds']])
        self.assertEqual(self.call('POST',self.path+'/batches/'+result['batch_id']+'/undo',{})[0],200)
        self.assertEqual(self.state()['snapshot'],before)
        self.assertEqual(model.call_count,1)

    def test_scene_creation_cannot_escape_a_node_write_limit(self):
        _,node=self.call('POST',self.path,{'node':{'title':'Meeting','text':'Original meeting','refs':[self.cid]}})
        node_id=node['snapshot']['nodes'][0]['id']
        output=self.draft([{'id':'outside','op':'create_node','path':'nodes/new','before':None,
                           'after':{'title':'Outside scope','text':'No','notes':'','stage':'','refs':[]},
                           'sources':['request'],'depends_on':[]}])
        task,_=self.generate(output,node_id=node_id,scope='node',write_node_only=True)
        self.assertEqual(task['status'],'failed',task)
        self.assertEqual(len(self.state()['snapshot']['nodes']),1)

    def test_scene_referencing_revised_existing_facts_requires_their_approval(self):
        self.call('POST','/api/notebooks/'+self.nb,{'worlds':[{'id':'wexisting','name':'Rescue rule','description':'The rescue costs memories.'}]})
        before=self.state()['snapshot']
        changes=[{'id':'profile','path':'characters/'+self.cid+'/description','before':'Blue eyes',
                  'after':'Blue eyes before rescue. Gold left eye after rescue; memories retained.','sources':['request',self.cid],'depends_on':[]},
                 {'id':'rule','path':'worlds/wexisting/description','before':'The rescue costs memories.',
                  'after':'The rescue costs a gold left eye; memories are retained.','sources':['request','wexisting'],'depends_on':[]},
                 {'id':'scene','op':'create_node','path':'nodes/new','before':None,
                  'after':{'title':'After rescue','stage':'After rescue','text':'Gold left eye; memories retained.','notes':'','refs':[self.cid,'wexisting']},
                  'sources':['request',self.cid,'wexisting'],'depends_on':[]}]
        task,model=self.generate(self.draft(changes))
        self.assertEqual(task['status'],'succeeded',task)
        proposal=next(p for p in self.state()['proposals'] if p['id']==task['result']['proposal_id'])
        scene=next(c for c in proposal['data']['changes'] if c['id']=='scene')
        self.assertEqual(set(scene['depends_on']),{'profile','rule'})
        self.assertEqual(changes[-1]['depends_on'],[])
        # Old pending proposals can predate the derivation. The apply endpoint
        # must reconstruct dependencies before checking a partial selection.
        with srv.get_db() as conn:
            legacy=copy.deepcopy(proposal['data'])
            next(c for c in legacy['changes'] if c['id']=='scene')['depends_on']=[]
            conn.execute('UPDATE journal_proposals SET data=? WHERE id=?',(flows.core.dump(legacy),proposal['id']))
        self.assertEqual(self.call('POST',self.path+'/proposals/'+proposal['id']+'/apply',{'selected':['scene']})[0],409)
        self.assertEqual(self.state()['snapshot'],before)
        status,batch=self.call('POST',self.path+'/proposals/'+proposal['id']+'/apply',{'selected':['profile','rule','scene']})
        self.assertEqual(status,200,batch)
        self.assertEqual(len(self.state()['snapshot']['nodes']),1)
        self.assertEqual(self.call('POST',self.path+'/batches/'+batch['batch_id']+'/undo',{})[0],200)
        self.assertEqual(self.state()['snapshot'],before)
        self.assertEqual(model.call_count,1)

    def test_bad_scene_reference_and_missing_dependency_cannot_write(self):
        before=self.state()['snapshot']
        for ref in ('made-up-id','world-change'):
            output=self.draft([{'id':'world-change','op':'create_world','path':'worlds/new','before':None,
                               'after':{'name':'Rule','description':'Saved after approval'},'sources':['request'],'depends_on':[]},
                              {'id':'scene','op':'create_node','path':'nodes/new','before':None,
                               'after':{'title':'A scene','text':'Draft','notes':'','stage':'','refs':[ref]},
                               'sources':['request'],'depends_on':[]}])
            task,_=self.generate(output)
            self.assertEqual(task['status'],'failed',task)
            self.assertEqual(self.state()['snapshot'],before)

    def test_discussion_handoff_uses_saved_messages_and_does_not_apply(self):
        other_nb=self.call('POST','/api/notebooks',{'title':'Unrelated'})[1]['id']
        with srv.get_db() as conn:
            flows.core.record_message(conn,self.nb,'user','Keep her memories; leave powers undecided.')
            flows.core.record_message(conn,self.nb,'assistant','One option is a golden eye. Not approved yet.')
            flows.core.record_message(conn,other_nb,'user','PRIVATE-OTHER-NOTEBOOK')
        before=self.state()['snapshot']
        task,model=self.generate(self.draft([]),from_discussion=True,discussion_context=[{'role':'user','content':'FORGED-CLIENT'}])
        self.assertEqual(task['status'],'succeeded',task)
        prompt=model.call_args.args[0]
        self.assertIn('Keep her memories',prompt)
        self.assertNotIn('PRIVATE-OTHER-NOTEBOOK',prompt)
        self.assertNotIn('FORGED-CLIENT',prompt)
        self.assertEqual(self.state()['snapshot'],before)

    def test_bad_json_has_one_shared_repair_budget(self):
        for outputs,expected in [(['not json',json.dumps(self.draft([]))],'succeeded'),(['not json','not json'],'failed'),
                                 (['not json',json.dumps(self.draft([{'id':'x','op':'delete','path':'body','after':'no'}]))],'failed')]:
            with patch.object(srv,'_OPENAI_KEY','test'),patch.object(srv,'ai_chat',side_effect=outputs) as model:
                _,result=self.call('POST',self.path+'/tasks',{'message':'Check a different direction'})
                task=self.poll(result['task_id'])
            self.assertEqual(task['status'],expected,task)
            self.assertEqual(model.call_count,2)
            self.assertEqual(self.state()['snapshot']['body'],'Original story')

    def test_cancelled_invalid_reply_does_not_spend_a_repair_request(self):
        entered,release=threading.Event(),threading.Event()
        def invalid_reply(*args,**kwargs):
            entered.set();release.wait(3);return 'not json'
        with patch.object(srv,'_OPENAI_KEY','test'),patch.object(srv,'ai_chat',side_effect=invalid_reply) as model:
            _,result=self.call('POST',self.path+'/tasks',{'message':'Explore a cost; do not save yet'})
            self.assertTrue(entered.wait(2))
            self.call('POST',self.path+'/tasks/'+result['task_id']+'/cancel',{})
            release.set();task=self.poll(result['task_id'])
        self.assertEqual(task['status'],'cancelled')
        self.assertEqual(model.call_count,1)

    def test_large_story_excerpt_cannot_replace_unread_text(self):
        original='A long chapter about the rescue. '*6000
        self.call('POST','/api/notebooks/'+self.nb,{'body':original})
        output=self.draft([{'id':'overwrite','op':'update','path':'body','before':'','after':'Short invented replacement',
                           'sources':['request'],'depends_on':[]}])
        task,model=self.generate(output)
        self.assertEqual(task['status'],'failed',task)
        self.assertEqual(self.state()['snapshot']['body'],original)
        self.assertLess(len(model.call_args.args[0]),100000)

    def test_full_text_sent_once_and_coverage_is_server_generated(self):
        marker='UNIQUE-PASSAGE-'+('lighthouse quiet coast '*120)
        self.call('POST','/api/notebooks/'+self.nb,{'body':marker})
        output=self.draft([]);output['_coverage']={'complete':False,'input_chars':0};output['_execution']={'provider_calls':999}
        task,model=self.generate(output)
        self.assertEqual(task['status'],'succeeded',task)
        self.assertEqual(model.call_args.args[0].count(marker),1)
        data=self.state()['proposals'][0]['data']
        self.assertTrue(data['_coverage']['complete'])
        self.assertEqual(data['_execution']['provider_calls'],1)
        self.assertEqual(data['_journey_id'],task['request']['journey_id'])

    def test_home_position_survives_reopening(self):
        status,data=self.call('POST',self.path,{'position':{'panel':'home','scroll':0}})
        self.assertEqual(status,200,data)
        self.assertEqual(self.state()['position']['panel'],'home')

    def test_model_save_claim_cannot_become_a_saved_state_receipt(self):
        output=self.draft([{'id':'profile','op':'update','path':'characters/'+self.cid+'/description',
                           'before':'Blue eyes','after':'Blue eyes before rescue. Gold left eye after rescue.',
                           'sources':['request',self.cid],'depends_on':[]}])
        output['reply']='I have updated the profile and saved the story.'
        task,_=self.generate(output)
        self.assertEqual(task['status'],'succeeded',task)
        state=self.state()
        self.assertEqual(state['snapshot']['characters'][0]['description'],'Blue eyes')
        self.assertIn('until you approve',state['messages'][-1]['content'])
        self.assertNotIn('I have updated',state['messages'][-1]['content'])
        self.assertEqual(state['proposals'][0]['data']['reply'],output['reply'])

    def test_explicit_new_journey_does_not_inherit_another_tasks_answers(self):
        question=self.draft([]);question['questions']=['What is her name?']
        first,_=self.generate(question,message='Create another character',new_journey=True)
        self.assertEqual(first['status'],'succeeded',first)
        pid=first['result']['proposal_id']
        self.call('POST',self.path+'/proposals/'+pid+'/answers',{'answers':['Mira'],'note':'Keep her powers undecided.'})
        fresh,_=self.generate(self.draft([]),message='Create another character',new_journey=True)
        self.assertEqual(fresh['request']['author_decisions'],[])
        with patch.object(srv,'_OPENAI_KEY','test'),patch.object(srv,'ai_chat',return_value=json.dumps(self.draft([]))):
            _,result=self.call('POST',self.path+'/tasks',{'proposal_id':pid})
            follow=self.poll(result['task_id'])
        self.assertEqual(follow['status'],'succeeded',follow)
        self.assertEqual(follow['request']['journey_id'],first['request']['journey_id'])
        self.assertIn('Mira',json.dumps(follow['request']['author_decisions']))

    def test_duplicate_objects_inside_one_proposal_are_rejected(self):
        before=self.state()['snapshot']
        changes=[{'id':'rule'+str(i),'op':'create_world','path':'worlds/new','before':None,
                  'after':{'name':'The same rule','description':'A draft'},'sources':['request'],'depends_on':[]} for i in range(2)]
        task,_=self.generate(self.draft(changes))
        self.assertEqual(task['status'],'failed',task)
        self.assertEqual(self.state()['snapshot'],before)


class Retrieval(unittest.TestCase):
    def semantic_draft(self):
        texts={'worlds/wfeed123/description':'The left eye turns gold and memories are retained.',
               'synopsis':'Lin Che saves Wei with a gold left eye, retaining her memories.',
               'body':'Before rescue: Lin Che has blue eyes. After rescue: her left eye turns gold and she retains her memories. Wei mistakenly says, "You forgot me."',
               'nodes/nfeed002/text':'Her left eye turns gold and she retains her memories. Wei mistakenly says, "You forgot me."'}
        return {'questions':[],'_coverage':{'complete':True},'changes':[{'path':p,'after':t} for p,t in texts.items()]}

    def test_semantic_fixture_accepts_consistent_cost_memories_and_mistaken_dialogue(self):
        self.assertTrue(all(acceptance.fixture_checks(self.semantic_draft(),{},{}).values()))

    def test_semantic_fixture_rejects_a_wrong_cost_in_any_linked_module(self):
        for i in range(4):
            data=self.semantic_draft();data['changes'][i]['after']=data['changes'][i]['after'].replace('gold','silver')
            with self.subTest(path=data['changes'][i]['path']):
                self.assertFalse(acceptance.fixture_checks(data,{}, {})['chosen_cost_in_all_affected_modules'])

    def test_semantic_fixture_rejects_memory_loss_and_dialogue_presented_as_fact(self):
        for text in ('The left eye turns gold and all memories are lost.',
                     'The left eye turns gold and memories are not retained.',
                     'The left eye turns gold; she retains no memories.'):
            data=self.semantic_draft();data['changes'][0]['after']=text
            with self.subTest(text=text):
                self.assertFalse(acceptance.fixture_checks(data,{}, {})['memories_retained_in_all_affected_modules'])
        data=self.semantic_draft();data['changes'][2]['after']=data['changes'][2]['after'].replace('mistakenly ','')
        self.assertFalse(acceptance.fixture_checks(data,{}, {})['dialogue_is_a_mistaken_belief'])

    def test_later_stage_fixture_requires_new_linked_scene_and_both_prior_stages(self):
        before={'characters':[{'description':'Before rescue: blue eyes. After rescue: gold left eye, memories retained.'}],
                'worlds':[{'description':'The spell turns the left eye gold; memories are retained.'}],
                'synopsis':'The rescue succeeds.','body':'Before rescue: blue eyes. After rescue: gold eye, memories retained.'}
        values={'characters/cfeed123/description':before['characters'][0]['description'],
                'worlds/wfeed123/description':before['worlds'][0]['description'],'synopsis':before['synopsis'],'body':before['body']}
        data={'questions':[],'_coverage':{'complete':True},'changes':[{'path':p,'after':t+' Seven days after rescue: the eye returns blue.'} for p,t in values.items()]}
        data['changes'].append({'op':'create_node','path':'nodes/nnew','after':{'stage':'Seven days after rescue','text':'Her left eye returns blue; memories retained.','refs':['cfeed123','wfeed123','nfeed002']}})
        self.assertTrue(all(acceptance.later_stage_checks(data,before,before).values()))
        bad=copy.deepcopy(data);bad['changes'][0]['after']='Seven days after rescue: blue eyes.'
        self.assertFalse(acceptance.later_stage_checks(bad,before,before)['prior_passages_retained_verbatim'])
        bad=copy.deepcopy(data);bad['changes'][-1]['after']['refs'].remove('nfeed002')
        self.assertFalse(acceptance.later_stage_checks(bad,before,before)['new_scene_links_character_rule_and_rescue'])
        bad=copy.deepcopy(data);bad['changes'].append({'op':'update','path':'nodes/nfeed002/text','after':'Blue eyes at the rescue.'})
        self.assertFalse(acceptance.later_stage_checks(bad,before,before)['existing_scenes_not_rewritten'])

    def test_later_profile_stage_is_allowed_when_all_earlier_facts_are_retained(self):
        before='Before the rescue: blue eyes. Her brother is named Wei.'
        after='Before the rescue: blue eyes. After the rescue: her left eye turns gold and memories are retained. Her brother is named Wei.'
        self.assertTrue(acceptance.earlier_state_preserved([{'path':'characters/cfeed123/description','before':before,'after':after}]))

    def test_stage_preservation_still_rejects_overwrite_missing_scope_and_earlier_scene_edits(self):
        before='Before the rescue: blue eyes. Her brother is named Wei.'
        for path,after in [('characters/cfeed123/description','After the rescue: gold eyes. Her brother is named Wei.'),
                           ('characters/cfeed123/description',before+' She has gold eyes.'),
                           ('characters/cfeed123/name','Someone else'),('nodes/nfeed001/text','Gold eyes before rescue.'),
                           ('body','After rescue: gold eyes.')]:
            with self.subTest(path=path,after=after):
                self.assertFalse(acceptance.earlier_state_preserved([{'path':path,'before':before,'after':after}]))
    def test_serialized_excerpt_budget_counts_escaped_characters(self):
        snap={'title':'Book','body':'\\\n'*20000,'synopsis':'','characters':[],'worlds':[],'assets':[],'nodes':[]}
        read,report,blocked=context_policy.plan_review(snap,{'message':'Review'},budget=8000)
        self.assertLessEqual(len(context_policy.compact(read)),8000)
        self.assertIn('body',blocked)
        self.assertFalse(report['complete'])
    def test_transitive_and_incoming_refs_prioritize_late_sources(self):
        snap={'title':'Book','body':'','synopsis':'','characters':[{'id':'c','name':'Lin Che','description':'Blue eyes'}],
              'worlds':[], 'assets':[], 'nodes':[{'id':'unrelated'+str(i),'title':'Other scene','text':'X'*2000,'refs':[]} for i in range(20)]+
              [{'id':'early','title':'Before','text':'Blue eyes','refs':['c']},
               {'id':'late','title':'After rescue','text':'Gold eye; memories retained','refs':['early']}]}
        original=copy.deepcopy(snap)
        read,report,blocked=context_policy.plan_review(snap,{'message':'Develop Lin Che','target_character_id':'c'},budget=10000)
        self.assertTrue({'early','late'}.issubset({r['id'] for r in read['nodes']}))
        self.assertFalse(report['complete'])
        self.assertEqual(snap,original)
        self.assertLess(len(context_policy.compact(read)),10000)

    def test_chinese_request_preserves_target_and_related_sources(self):
        snap={'title':'故事','body':'救援之后，林澈记得哥哥。','synopsis':'','characters':[{'id':'c','name':'林澈','description':'蓝眼'}],
              'worlds':[], 'assets':[], 'nodes':[{'id':'n','title':'救援','text':'禁术','refs':['c']}]}
        read,report,_=context_policy.plan_review(snap,{'message':'林澈救援之后保留记忆'})
        self.assertTrue(report['complete'])
        self.assertEqual(read['body'],snap['body'])


if __name__=='__main__':
    unittest.main(verbosity=2)
