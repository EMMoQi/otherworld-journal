"""Workflow integration tests using disposable SQLite and mocked provider calls."""
import base64
import io
import json
import secrets
import threading
import time
import unittest
import urllib.request
import zipfile
from unittest.mock import patch

import test_server as harness
import journal_core as core

srv = harness.srv
srv.Handler.log_message = lambda *args: None
PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAusB9Y9Zl1sAAAAASUVORK5CYII=')


class Workflows(unittest.TestCase):
    def setUp(self):
        self.cookie = harness.get_real_cookie('flow'+secrets.token_hex(5), 'pass1234')
        self.other = harness.get_real_cookie('other'+secrets.token_hex(5), 'pass1234')
        self.nb = self.call('POST', '/api/notebooks', {'title':'创作手账'})[1]['id']
        self.path = '/api/notebooks/'+self.nb+'/journal'
        self.cid = 'c'+secrets.token_hex(8)
        self.call('POST','/api/notebooks/'+self.nb, {'body':'Original story', 'synopsis':'Original synopsis', 'characters':[{'id':self.cid,'name':'林澈','description':'Blue eyes'}]})

    def call(self, method, path, body=None, cookie=None):
        return harness.req(method,path,body,cookie or self.cookie)

    def state(self):
        status, data = self.call('GET',self.path)
        self.assertEqual(status,200, data)
        return data

    def test_gemini_images_allow_upload_but_block_generation_and_edit(self):
        with patch.object(srv, '_AI_PROVIDER', 'gemini'), patch.object(srv, '_OPENAI_KEY', 'gemini-test'), \
                patch.object(srv.openai_transport, 'edit_image') as edit, \
                patch.object(srv.openai_transport, 'image') as generate:
            status, uploaded = self.call('POST', self.path+'/images', {
                'kind': 'cover', 'b64': base64.b64encode(PNG).decode(), 'prompt': 'uploaded art'})
            self.assertEqual(status, 200, uploaded)
            candidate = self.state()['images'][0]
            status, result = self.call('POST', self.path+'/images', {
                'kind': 'cover', 'prompt': 'draw a cover'})
            self.assertGreaterEqual(status, 400, result)
            status, result = self.call('POST', self.path+'/images', {
                'kind': 'cover', 'prompt': 'edit cover', 'edit_id': candidate['id']})
            self.assertEqual(status, 503, result)
            self.assertIn('text-only', result['error'])
            self.assertEqual(len(self.state()['images']), 1)
            edit.assert_not_called()
            generate.assert_not_called()

    def proposal(self, changes=None):
        with srv.get_db() as conn:
            snap=core.snapshot(conn,self.nb)
            data={'reply':'A proposal', 'questions':[], 'review':[{'source':'body','finding':'Review body'}], 'unresolved':['Picture needs review'], 'changes':changes if changes is not None else [
                {'id':'a','path':'characters/'+self.cid+'/description','before':'Blue eyes','after':'Gold eyes','sources':[self.cid],'depends_on':[],'reason':'New state'},
                {'id':'b','path':'body','before':'Original story','after':'Revised story','sources':['body',self.cid],'depends_on':['a'],'reason':'Match description'}]}
            core.validate_proposal(data,snap)
            pid=core.ident()
            conn.execute('INSERT INTO journal_proposals(id,notebook_id,base_version,data,status,created_at) VALUES(?,?,?,?,?,?)',(pid,self.nb,core.version(snap),core.dump(data),'pending',core.stamp()))
        return pid

    def poll(self, tid):
        for _ in range(100):
            status,result=self.call('GET',self.path+'/tasks/'+tid)
            self.assertEqual(status,200,result)
            if result['task']['status'] not in ('queued','running'):return result['task']
            time.sleep(.02)
        self.fail('Task did not finish')

    def test_partial_dependencies_idempotency_and_undo(self):
        pid=self.proposal()
        before=self.state()['snapshot']
        status,_=self.call('POST',self.path+'/proposals/'+pid+'/apply',{'selected':['b']})
        self.assertEqual(status,409)
        self.assertEqual(self.state()['snapshot'],before)
        status,result=self.call('POST',self.path+'/proposals/'+pid+'/apply',{'selected':['a']})
        self.assertEqual(status,200,result);self.assertEqual(result['status'],'partially_applied')
        after=self.state()['snapshot'];self.assertEqual(after['characters'][0]['description'],'Gold eyes');self.assertEqual(after['body'],'Original story')
        status,retry=self.call('POST',self.path+'/proposals/'+pid+'/apply',{'selected':['a','b']})
        self.assertEqual(status,200);self.assertTrue(retry['already_applied'])
        self.assertEqual(self.state()['snapshot'],after)
        status,_=self.call('POST',self.path+'/batches/'+result['batch_id']+'/undo',{})
        self.assertEqual(status,200);self.assertEqual(self.state()['snapshot'],before)

    def test_expired_and_newer_edits_are_protected(self):
        pid=self.proposal()
        self.call('POST','/api/notebooks/'+self.nb,{'body':'A newer edit'})
        self.assertEqual(self.call('POST',self.path+'/proposals/'+pid+'/apply',{'selected':['a']})[0],409)
        self.assertEqual(self.state()['snapshot']['body'],'A newer edit')

    def test_undo_refuses_to_erase_later_work(self):
        pid=self.proposal()
        _,result=self.call('POST',self.path+'/proposals/'+pid+'/apply',{'selected':['a','b']})
        self.call('POST','/api/notebooks/'+self.nb,{'body':'Later chapter'})
        self.assertEqual(self.call('POST',self.path+'/batches/'+result['batch_id']+'/undo',{})[0],409)
        self.assertEqual(self.state()['snapshot']['body'],'Later chapter')

    def test_reject_and_cross_account_cannot_write(self):
        pid=self.proposal();before=self.state()['snapshot']
        self.assertEqual(self.call('POST',self.path+'/proposals/'+pid+'/apply',{'selected':['a']},self.other)[0],404)
        self.assertEqual(self.call('POST',self.path+'/proposals/'+pid+'/reject',{})[0],200)
        self.assertEqual(self.call('POST',self.path+'/proposals/'+pid+'/apply',{'selected':['a']})[0],409)
        self.assertEqual(self.state()['snapshot'],before)

    def test_candidate_edit_does_not_write_until_approval(self):
        pid=self.proposal()
        self.assertEqual(self.call('POST',self.path+'/proposals/'+pid+'/edit',{'changes':[{'id':'a','after':'Green eyes'}]})[0],200)
        self.assertEqual(self.state()['snapshot']['characters'][0]['description'],'Blue eyes')
        self.call('POST',self.path+'/proposals/'+pid+'/apply',{'selected':['a']})
        self.assertEqual(self.state()['snapshot']['characters'][0]['description'],'Green eyes')

    def character_creation(self, name='Isabell'):
        return {'id':'new-character','op':'create_character','path':'characters/new','before':None,
                'after':{'name':name,'description':'A vampire and protector of her country. Country and powers: undecided.'},
                'sources':['request'],'depends_on':[],'reason':'The author requested a new character.'}

    def generate_creation(self, **scope):
        output=json.dumps({'reply':'Here is a character draft for your approval.','questions':[], 'changes':[self.character_creation()]})
        with patch.object(srv,'_OPENAI_KEY','test'),patch.object(srv,'ai_chat',return_value=output):
            status,created=self.call('POST',self.path+'/tasks',{'message':'Create Isabell as a vampire protector.',**scope})
            self.assertEqual(status,202,created)
            task=self.poll(created['task_id'])
        return task

    def test_ai_character_creation_preview_edit_apply_idempotency_and_undo(self):
        before=self.state()['snapshot']
        task=self.generate_creation();self.assertEqual(task['status'],'succeeded',task)
        proposal=self.state()['proposals'][0];change=proposal['data']['changes'][0]
        self.assertRegex(change['path'],r'^characters/c[a-f0-9]{32}$')
        self.assertEqual(self.state()['snapshot'],before)
        edited={'name':'Isabell','description':'A cautious vampire protector. Powers and country are still undecided.'}
        status,_=self.call('POST',self.path+'/proposals/'+proposal['id']+'/edit',{'changes':[{'id':change['id'],'after':edited}]})
        self.assertEqual(status,200)
        self.assertEqual(self.state()['snapshot'],before)
        status,applied=self.call('POST',self.path+'/proposals/'+proposal['id']+'/apply',{'selected':[change['id']]})
        self.assertEqual(status,200,applied)
        characters=self.state()['snapshot']['characters']
        self.assertEqual(len(characters),len(before['characters'])+1)
        created=next(c for c in characters if c['id']==change['path'].split('/')[1])
        self.assertEqual(created['description'],edited['description'])
        self.assertEqual(next(c for c in characters if c['id']==self.cid),before['characters'][0])
        self.assertEqual(self.call('POST',self.path+'/proposals/'+proposal['id']+'/apply',{'selected':[change['id']]})[0],200)
        self.assertEqual(len(self.state()['snapshot']['characters']),len(characters))
        status,result=self.call('POST',self.path+'/batches/'+applied['batch_id']+'/undo',{})
        self.assertEqual(status,200,result)
        self.assertEqual(self.state()['snapshot'],before)

    def test_ai_character_creation_reject_and_cross_account_leave_story_unchanged(self):
        before=self.state()['snapshot'];self.assertEqual(self.generate_creation()['status'],'succeeded')
        proposal=self.state()['proposals'][0]
        self.assertEqual(self.call('POST',self.path+'/proposals/'+proposal['id']+'/apply',{'selected':['new-character']},self.other)[0],404)
        self.assertEqual(self.call('POST',self.path+'/proposals/'+proposal['id']+'/reject',{})[0],200)
        self.assertEqual(self.state()['snapshot'],before)

    def test_ai_character_creation_cannot_escape_node_scope(self):
        self.call('POST',self.path,{'node':{'title':'Scene','text':'At sea','refs':[]}})
        before=self.state()['snapshot'];node=before['nodes'][0]
        task=self.generate_creation(scope='node',node_id=node['id'],write_node_only=True)
        self.assertEqual(task['status'],'failed',task)
        self.assertIn('outside this review scope',task['error'])
        self.assertEqual(self.state()['snapshot'],before)
        self.assertEqual(self.state()['proposals'],[])

    def test_character_creation_and_story_edit_require_dependency_and_undo_together(self):
        create=self.character_creation();create['path']='characters/c'+core.ident()
        body={'id':'story','path':'body','before':'Original story','after':'Isabell watches over the coast.',
              'sources':['request'],'depends_on':['new-character']}
        pid=self.proposal([body,create]);before=self.state()['snapshot']
        self.assertEqual(self.call('POST',self.path+'/proposals/'+pid+'/apply',{'selected':['story']})[0],409)
        status,applied=self.call('POST',self.path+'/proposals/'+pid+'/apply',{'selected':['story','new-character']})
        self.assertEqual(status,200,applied)
        self.assertEqual(self.state()['snapshot']['body'],body['after'])
        self.assertEqual(self.call('POST',self.path+'/batches/'+applied['batch_id']+'/undo',{})[0],200)
        self.assertEqual(self.state()['snapshot'],before)

    def test_creation_undo_preserves_later_character_edits(self):
        self.generate_creation();proposal=self.state()['proposals'][0]
        _,applied=self.call('POST',self.path+'/proposals/'+proposal['id']+'/apply',{'selected':['new-character']})
        characters=self.state()['snapshot']['characters']
        profiles=[{'id':c['id'],'name':c['name'],'description':c['description']} for c in characters]
        profiles[-1]['description']='Later manual development'
        self.call('POST','/api/notebooks/'+self.nb,{'characters':profiles})
        self.assertEqual(self.call('POST',self.path+'/batches/'+applied['batch_id']+'/undo',{})[0],409)
        self.assertEqual(len(self.state()['snapshot']['characters']),len(characters))

    def test_creation_requires_named_profile_and_cannot_overwrite_an_existing_id(self):
        before=self.state()['snapshot']
        for after in ({'name':'','description':'Draft'}, {'name':'Isabell','description':'Draft','notebook_id':'other'}):
            change=self.character_creation();change['path']='characters/c'+core.ident();change['after']=after
            with self.assertRaises(core.Problem):core.validate_proposal({'changes':[change]},before)
        change=self.character_creation();change['path']='characters/'+self.cid
        with self.assertRaises(core.Problem):core.validate_proposal({'changes':[change]},before)

    def test_answers_can_turn_a_character_question_into_a_creation_draft(self):
        first=json.dumps({'reply':'What is her name?','questions':['What is her name?'],'changes':[]})
        second=json.dumps({'reply':'Here is Isabell for approval.','questions':[],'changes':[self.character_creation()]})
        with patch.object(srv,'_OPENAI_KEY','test'),patch.object(srv,'ai_chat',side_effect=[first,second]) as provider:
            _,created=self.call('POST',self.path+'/tasks',{'message':'Create a new female vampire protector.'})
            original=self.poll(created['task_id']);pid=original['result']['proposal_id']
            self.call('POST',self.path+'/proposals/'+pid+'/answers',{'answers':['Isabell'],'note':'Country and powers undecided.'})
            _,created=self.call('POST',self.path+'/tasks',{'proposal_id':pid})
            updated=self.poll(created['task_id']);self.assertEqual(updated['status'],'succeeded',updated)
            self.assertIn('Isabell',provider.call_args.args[0])
            self.assertIn('"character_creation_allowed":true',provider.call_args.args[0])
        proposal=next(p for p in self.state()['proposals'] if p['id']==updated['result']['proposal_id'])
        self.assertEqual(proposal['data']['changes'][0]['op'],'create_character')
        self.assertEqual(len(self.state()['snapshot']['characters']),1)

    def test_creation_rolls_back_with_failed_image_batch_and_protects_later_artwork(self):
        self.generate_creation();proposal=self.state()['proposals'][0]
        before=self.state()['snapshot'];new_id=proposal['data']['changes'][0]['path'].split('/')[1]
        _,image=self.call('POST',self.path+'/images',{'kind':'cover','b64':base64.b64encode(PNG).decode()})
        candidate=self.state()['images'][0]['id']
        with patch.object(core,'apply_image',side_effect=RuntimeError('Image acceptance failed')):
            status,_=self.call('POST',self.path+'/proposals/'+proposal['id']+'/apply',{'selected':['new-character'],'image_ids':[candidate]})
        self.assertEqual(status,502)
        self.assertEqual(self.state()['snapshot'],before)
        status,applied=self.call('POST',self.path+'/proposals/'+proposal['id']+'/apply',{'selected':['new-character']})
        self.assertEqual(status,200,applied)
        status,_=self.call('POST',self.path+'/images',{'kind':'portrait','character_id':new_id,'b64':base64.b64encode(PNG).decode()})
        self.assertEqual(status,200)
        status,result=self.call('POST',self.path+'/batches/'+applied['batch_id']+'/undo',{})
        self.assertEqual(status,409,result)
        self.assertTrue(any(c['id']==new_id for c in self.state()['snapshot']['characters']))

    def issue_proposal(self):
        output=json.dumps({'reply':'Details to check.','questions':['What is her name?','What are her powers?'],
                           'changes':[],'unresolved':['Check that her role is recorded.']})
        with patch.object(srv,'_OPENAI_KEY','test'),patch.object(srv,'ai_chat',return_value=output):
            _,created=self.call('POST',self.path+'/tasks',{'message':'Develop the character profile.'})
            task=self.poll(created['task_id'])
        self.assertEqual(task['status'],'succeeded',task)
        return task['result']['proposal_id']

    def check_issue(self, pid, output, kind='questions', index=0):
        with patch.object(srv,'_OPENAI_KEY','test'),patch.object(srv,'ai_chat',return_value=json.dumps(output)) as provider:
            status,result=self.call('POST',self.path+'/tasks',{'proposal_id':pid,'resolve_issue':{'kind':kind,'index':index}})
            self.assertEqual(status,202,result)
            task=self.poll(result['task_id'])
        return task,provider.call_args

    def test_resolve_verifies_saved_evidence_instead_of_merely_closing_a_question(self):
        self.call('POST','/api/notebooks/'+self.nb,{'characters':[{'id':self.cid,'name':'Isabell','description':'Blue eyes'}]})
        pid=self.issue_proposal();before=self.state()['snapshot']
        output={'reply':'The name is recorded.','changes':[],'questions':[],'unresolved':[],
                'resolution':{'state':'already_satisfied','explanation':'The character already has a saved name.',
                              'evidence':[{'source':self.cid,'quote':'Isabell'}]}}
        task,_=self.check_issue(pid,output);self.assertEqual(task['status'],'succeeded',task)
        source=next(p for p in self.state()['proposals'] if p['id']==pid)
        self.assertEqual(source['data']['_issue_states']['questions:0']['status'],'resolved')
        self.assertNotEqual(source['data']['_issue_states'].get('questions:1',{}).get('status'),'resolved')
        self.assertEqual(self.state()['snapshot'],before)
        output['resolution']['evidence'][0]['quote']='Fabricated unsaved powers'
        task,_=self.check_issue(pid,output,index=1)
        self.assertEqual(task['status'],'failed')
        self.assertNotEqual(next(p for p in self.state()['proposals'] if p['id']==pid)['data'].get('_issue_states',{}).get('questions:1',{}).get('status'),'resolved')

    def test_missing_details_ask_permission_then_propose_and_require_explicit_approval(self):
        pid=self.issue_proposal();before=self.state()['snapshot']
        question={'reply':'The role is not saved.','questions':['Would you like me to add vampire protector to her profile?'],'changes':[],'unresolved':[],
                  'resolution':{'state':'needs_input','explanation':'Please decide whether this role belongs in her profile.','evidence':[]}}
        task,_=self.check_issue(pid,question,kind='unresolved');self.assertEqual(task['status'],'succeeded',task)
        child=task['result']['proposal_id'];self.assertEqual(self.state()['snapshot'],before)
        self.call('POST',self.path+'/proposals/'+child+'/answers',{'answers':['Yes, add it.'],'note':'Keep powers undecided.'})
        change={'id':'role','path':'characters/'+self.cid+'/description','before':'Blue eyes','after':'Blue eyes. Vampire protector. Powers undecided.','sources':['request',self.cid],'depends_on':[]}
        proposed={'reply':'Please approve the profile update.','questions':[],'changes':[change],'unresolved':[],
                  'resolution':{'state':'proposed','explanation':'Ready to add the requested role.','evidence':[]}}
        with patch.object(srv,'_OPENAI_KEY','test'),patch.object(srv,'ai_chat',return_value=json.dumps(proposed)):
            status,result=self.call('POST',self.path+'/tasks',{'proposal_id':child})
            self.assertEqual(status,202,result);updated=self.poll(result['task_id'])
        self.assertEqual(updated['status'],'succeeded',updated)
        source=next(p for p in self.state()['proposals'] if p['id']==pid)
        self.assertEqual(source['data']['_issue_states']['unresolved:0']['status'],'awaiting_approval')
        self.assertEqual(self.state()['snapshot'],before)
        status,applied=self.call('POST',self.path+'/proposals/'+updated['result']['proposal_id']+'/apply',{'selected':['role']})
        self.assertEqual(status,200,applied)
        source=next(p for p in self.state()['proposals'] if p['id']==pid)
        self.assertEqual(source['data']['_issue_states']['unresolved:0']['status'],'resolved')
        self.assertEqual(self.call('POST',self.path+'/batches/'+applied['batch_id']+'/undo',{})[0],200)
        source=next(p for p in self.state()['proposals'] if p['id']==pid)
        self.assertEqual(source['data']['_issue_states']['unresolved:0']['status'],'open')

    def test_later_persists_excludes_question_from_followup_and_does_not_call_ai(self):
        pid=self.issue_proposal()
        with patch.object(srv,'ai_chat') as provider:
            status,_=self.call('POST',self.path+'/proposals/'+pid+'/issue',{'kind':'questions','index':1,'action':'defer'})
            self.assertEqual(status,200);provider.assert_not_called()
            self.assertEqual(self.call('POST',self.path+'/proposals/'+pid+'/issue',{'kind':'questions','index':0,'action':'resolved'})[0],400)
            self.assertEqual(self.call('POST',self.path+'/proposals/'+pid+'/issue',{'kind':'questions','index':0,'action':'defer'},self.other)[0],404)
        self.call('POST',self.path+'/proposals/'+pid+'/answers',{'answers':['Isabell',''],'note':''})
        with patch.object(srv,'_OPENAI_KEY','test'),patch.object(srv,'ai_chat',return_value='{"reply":"Draft","changes":[]}'):
            _,result=self.call('POST',self.path+'/tasks',{'proposal_id':pid})
            task=self.poll(result['task_id'])
        self.assertEqual(task['request']['followup']['questions'],['What is her name?'])
        source=next(p for p in self.state()['proposals'] if p['id']==pid)
        self.assertEqual(source['data']['_issue_states']['questions:1']['status'],'deferred')
        self.assertEqual(self.call('POST',self.path+'/proposals/'+pid+'/issue',{'kind':'questions','index':1,'action':'resume'})[0],200)

    def test_deferring_during_a_check_prevents_a_late_response_reopening_it(self):
        pid=self.issue_proposal();entered,release=threading.Event(),threading.Event()
        def delayed(*args,**kwargs):
            entered.set();release.wait(3)
            return json.dumps({'reply':'One question','questions':['Add her role?'],'changes':[],'unresolved':[],
                'resolution':{'state':'needs_input','explanation':'Should this be saved?','evidence':[]}})
        with patch.object(srv,'_OPENAI_KEY','test'),patch.object(srv,'ai_chat',side_effect=delayed):
            _,result=self.call('POST',self.path+'/tasks',{'proposal_id':pid,'resolve_issue':{'kind':'unresolved','index':0}})
            self.assertTrue(entered.wait(2))
            self.call('POST',self.path+'/proposals/'+pid+'/issue',{'kind':'unresolved','index':0,'action':'defer'})
            release.set();task=self.poll(result['task_id'])
        self.assertEqual(task['status'],'cancelled',task)
        source=next(p for p in self.state()['proposals'] if p['id']==pid)
        self.assertEqual(source['data']['_issue_states']['unresolved:0']['status'],'deferred')
        self.assertEqual(len(self.state()['proposals']),1)

    def test_resolve_rechecks_if_saved_work_changes_during_generation(self):
        pid=self.issue_proposal();entered,release=threading.Event(),threading.Event()
        def delayed(*args,**kwargs):
            entered.set();release.wait(3)
            return json.dumps({'reply':'Found the current profile.','questions':[],'changes':[],'unresolved':[],
                'resolution':{'state':'already_satisfied','explanation':'The profile exists.','evidence':[{'source':self.cid,'quote':'Blue eyes'}]}})
        with patch.object(srv,'_OPENAI_KEY','test'),patch.object(srv,'ai_chat',side_effect=delayed):
            _,result=self.call('POST',self.path+'/tasks',{'proposal_id':pid,'resolve_issue':{'kind':'unresolved','index':0}})
            self.assertTrue(entered.wait(2))
            self.call('POST','/api/notebooks/'+self.nb,{'body':'A new manual edit'})
            release.set();task=self.poll(result['task_id'])
        self.assertEqual(task['status'],'failed',task)
        self.assertIn('Saved records changed',task['error'])
        source=next(p for p in self.state()['proposals'] if p['id']==pid)
        self.assertNotEqual(source['data'].get('_issue_states',{}).get('unresolved:0',{}).get('status'),'resolved')

    def isabell_context(self):
        message='Create a female character with long red hair, dark skin, grey eyes, black clothes and boots.'
        old={'reply':'The author must use Add Character because the character path is not available.',
             'questions':['What is her name?','What is her role?'],
             'unresolved':['Character list path is not available for direct writing; author must use Add Character.'],'changes':[]}
        with patch.object(srv,'_OPENAI_KEY','test'),patch.object(srv,'ai_chat',return_value=json.dumps(old)):
            _,created=self.call('POST',self.path+'/tasks',{'message':message})
            task=self.poll(created['task_id'])
        pid=task['result']['proposal_id']
        self.call('POST',self.path+'/proposals/'+pid+'/answers',{'answers':['Isabell','She is a vampire protector. Country and powers are undecided.'],'note':''})
        isabell='c'+core.ident()
        self.call('POST','/api/notebooks/'+self.nb,{'characters':[
            {'id':self.cid,'name':'Existing character','description':'Blue eyes'},
            {'id':isabell,'name':'Isabell','description':''}]})
        # Reproduce the older saved tasks: these fields did not exist when the
        # author's original conversation and manual character were recorded.
        with srv.get_db() as conn:
            for row in conn.execute('SELECT id,request FROM journal_tasks WHERE notebook_id=?',(self.nb,)).fetchall():
                legacy=json.loads(row['request'])
                for field in ('root_message','author_decisions','target_character_id'):
                    legacy.pop(field,None)
                conn.execute('UPDATE journal_tasks SET request=? WHERE id=?',(json.dumps(legacy),row['id']))
        return message,pid,isabell

    def test_repeated_request_recovers_confirmed_name_and_updates_manually_created_profile(self):
        message,pid,isabell=self.isabell_context();before=self.state()['snapshot']
        output={'reply':'A profile update for Isabell.','questions':[],'changes':[{
            'id':'profile','path':'characters/'+isabell+'/description','before':'',
            'after':'Long red hair, dark skin, grey eyes, black clothes and boots. A vampire protector; country and powers remain undecided.',
            'sources':['request',isabell],'depends_on':[]}]}
        with patch.object(srv,'_OPENAI_KEY','test'),patch.object(srv,'ai_chat',return_value=json.dumps(output)) as provider:
            _,created=self.call('POST',self.path+'/tasks',{'message':message})
            task=self.poll(created['task_id'])
        self.assertEqual(task['status'],'succeeded',task)
        self.assertEqual(task['request']['target_character_id'],isabell)
        self.assertIn('vampire protector',provider.call_args.args[0])
        self.assertIn('"target_character":',provider.call_args.args[0])
        self.assertNotIn('The author must use Add Character because',provider.call_args.args[0])
        self.assertEqual(provider.call_args.kwargs['history'],[])
        self.assertEqual(self.state()['snapshot'],before)
        status,_=self.call('POST',self.path+'/proposals/'+task['result']['proposal_id']+'/apply',{'selected':['profile']})
        self.assertEqual(status,200)
        self.assertEqual(len(self.state()['snapshot']['characters']),2)
        self.assertIn('vampire protector',next(c for c in self.state()['snapshot']['characters'] if c['id']==isabell)['description'])

    def test_resolving_old_capability_note_redirects_unnamed_creation_to_existing_character(self):
        _,pid,isabell=self.isabell_context();before=self.state()['snapshot']
        create=self.character_creation(name='Unnamed')
        output={'reply':'Create a new character.','questions':[],'changes':[create],'unresolved':[],
                'resolution':{'state':'proposed','explanation':'Profile additions for approval.','evidence':[]}}
        task,call=self.check_issue(pid,output,kind='unresolved')
        self.assertEqual(task['status'],'succeeded',task)
        self.assertEqual(task['request']['target_character_id'],isabell)
        self.assertIn('historical_ai_note',task['request']['followup'])
        proposed=next(p for p in self.state()['proposals'] if p['id']==task['result']['proposal_id'])
        change=proposed['data']['changes'][0]
        self.assertEqual(change['op'],'update')
        self.assertEqual(change['path'],'characters/'+isabell+'/description')
        self.assertEqual(change['before'],'')
        self.assertEqual(self.state()['snapshot'],before)

    def test_existing_character_synopsis_and_story_edits_apply_and_undo_as_one_batch(self):
        _,_,isabell=self.isabell_context();before=self.state()['snapshot']
        changes=[{'id':'profile','path':'characters/'+isabell+'/description','before':'','after':'A vampire who protects the coast.','sources':['request',isabell],'depends_on':[]},
                 {'id':'outline','path':'synopsis','before':'Original synopsis','after':'Isabell must protect the coast.','sources':['synopsis','request'],'depends_on':['profile']},
                 {'id':'scene','path':'body','before':'Original story','after':'Isabell watches the shore.','sources':['body','request'],'depends_on':['outline']}]
        with patch.object(srv,'_OPENAI_KEY','test'),patch.object(srv,'ai_chat',return_value=json.dumps({'reply':'Connected edits.','changes':changes})) as provider:
            _,created=self.call('POST',self.path+'/tasks',{'message':'Develop Isabell and update related synopsis and story.','target_character_id':isabell})
            task=self.poll(created['task_id'])
        self.assertEqual(task['status'],'succeeded',task)
        self.assertIn('Original synopsis',provider.call_args.args[0]);self.assertIn('Original story',provider.call_args.args[0])
        pid=task['result']['proposal_id']
        self.assertEqual(self.call('POST',self.path+'/proposals/'+pid+'/apply',{'selected':['scene']})[0],409)
        status,applied=self.call('POST',self.path+'/proposals/'+pid+'/apply',{'selected':['profile','outline','scene']})
        self.assertEqual(status,200,applied)
        self.assertEqual(self.state()['snapshot']['body'],'Isabell watches the shore.')
        self.assertEqual(len(self.state()['snapshot']['characters']),2)
        self.assertEqual(self.call('POST',self.path+'/batches/'+applied['batch_id']+'/undo',{})[0],200)
        self.assertEqual(self.state()['snapshot'],before)

    def test_obsolete_model_capability_claim_gets_one_bounded_repair(self):
        _,_,isabell=self.isabell_context()
        bad=json.dumps({'reply':'The character path is not available for writing.','changes':[],'unresolved':[]})
        good=json.dumps({'reply':'Profile draft.','changes':[{'id':'profile','path':'characters/'+isabell+'/description','before':'','after':'A vampire protector.','sources':['request'],'depends_on':[]}]})
        with patch.object(srv,'_OPENAI_KEY','test'),patch.object(srv,'ai_chat',side_effect=[bad,good]) as provider:
            _,created=self.call('POST',self.path+'/tasks',{'message':'Fill the existing profile.','target_character_id':isabell})
            task=self.poll(created['task_id'])
        self.assertEqual(task['status'],'succeeded',task);self.assertEqual(provider.call_count,2)
        with patch.object(srv,'_OPENAI_KEY','test'),patch.object(srv,'ai_chat',return_value=bad) as provider:
            _,created=self.call('POST',self.path+'/tasks',{'message':'Revise the existing profile.','target_character_id':isabell})
            task=self.poll(created['task_id'])
        self.assertEqual(task['status'],'failed');self.assertEqual(provider.call_count,2)
        self.assertIn('obsolete access restriction',task['error'])

    def test_duplicate_and_placeholder_character_creation_are_rejected(self):
        self.isabell_context();before=self.state()['snapshot']
        for name in ('Isabell','Unnamed'):
            output=json.dumps({'reply':'New draft','changes':[self.character_creation(name)]})
            with patch.object(srv,'_OPENAI_KEY','test'),patch.object(srv,'ai_chat',return_value=output):
                _,created=self.call('POST',self.path+'/tasks',{'message':'A separate new character draft.'})
                task=self.poll(created['task_id'])
            self.assertEqual(task['status'],'failed',task)
            self.assertEqual(self.state()['snapshot'],before)

    def test_old_creation_draft_can_save_a_real_name_after_manual_character_removal(self):
        self.generate_creation();proposal=self.state()['proposals'][0]
        with srv.get_db() as conn:
            legacy=proposal['data'];legacy['changes'][0]['after']['name']='Unnamed'
            conn.execute('UPDATE journal_proposals SET data=? WHERE id=?',(json.dumps(legacy),proposal['id']))
        self.call('POST','/api/notebooks/'+self.nb,{'characters':[],'body':'Current manually saved story'})
        before=self.state()['snapshot']
        after={'name':'Isabell','description':'Long red hair, grey eyes, black clothing and boots.'}
        status,result=self.call('POST',self.path+'/proposals/'+proposal['id']+'/edit',{'changes':[{'id':'new-character','after':after}]})
        self.assertEqual(status,200,result)
        self.assertEqual(self.state()['snapshot'],before)
        fresh=next(p for p in self.state()['proposals'] if p['id']==proposal['id'])
        self.assertEqual(fresh['base_version'],self.state()['version'])
        status,applied=self.call('POST',self.path+'/proposals/'+proposal['id']+'/apply',{'selected':['new-character']})
        self.assertEqual(status,200,applied)
        self.assertEqual([c['name'] for c in self.state()['snapshot']['characters']],['Isabell'])
        self.assertEqual(self.state()['snapshot']['body'],'Current manually saved story')
        self.assertEqual(self.call('POST',self.path+'/proposals/'+proposal['id']+'/apply',{'selected':['new-character']})[0],200)
        self.assertEqual(len(self.state()['snapshot']['characters']),1)
        self.assertEqual(self.call('POST',self.path+'/batches/'+applied['batch_id']+'/undo',{})[0],200)
        self.assertEqual(self.state()['snapshot'],before)

    def test_revalidated_creation_still_rejects_a_name_added_after_generation(self):
        self.generate_creation();proposal=self.state()['proposals'][0]
        self.call('POST','/api/notebooks/'+self.nb,{'characters':[{'id':self.cid,'name':'Isabell','description':'Manually created'}]})
        before=self.state()['snapshot']
        status,_=self.call('POST',self.path+'/proposals/'+proposal['id']+'/edit',{'changes':[{'id':'new-character','after':{'name':'Isabell','description':'Proposed draft'}}]})
        self.assertEqual(status,409)
        self.assertEqual(self.call('POST',self.path+'/proposals/'+proposal['id']+'/apply',{'selected':['new-character']})[0],409)
        self.assertEqual(self.state()['snapshot'],before)

    def test_resolve_repairs_operation_then_requires_approval_to_update_character(self):
        pid=self.issue_proposal();before=self.state()['snapshot']
        good={'reply':'Review this profile update.','questions':[],'unresolved':[], 'review':[],
              'changes':[{'id':'role','op':'update','path':'characters/'+self.cid+'/description',
                          'before':'Blue eyes','after':'Blue eyes. Vampire protector; powers undecided.',
                          'reason':'Author requested this role','sources':['request',self.cid],'depends_on':[]}],
              'resolution':{'state':'proposed','explanation':'Add the confirmed role.','evidence':[]}}
        bad=json.loads(json.dumps(good));bad['changes'][0]['op']='replace'
        with patch.object(srv,'_OPENAI_KEY','test'),patch.object(srv,'ai_chat',side_effect=[json.dumps(bad),json.dumps(good)]) as provider:
            _,created=self.call('POST',self.path+'/tasks',{'proposal_id':pid,'resolve_issue':{'kind':'unresolved','index':0}})
            task=self.poll(created['task_id'])
        self.assertEqual(task['status'],'succeeded',task)
        self.assertEqual(provider.call_count,2)
        self.assertIn('OPERATION CORRECTION',provider.call_args.args[0])
        self.assertIs(provider.call_args.kwargs['structured'], True)
        prompt=provider.call_args.args[0]
        self.assertIn('OUTPUT JSON CONTRACT:',prompt)
        self.assertIn('\"enum\": [\"update\"]',prompt)
        self.assertEqual(self.state()['snapshot'],before)
        child=task['result']['proposal_id']
        status,result=self.call('POST',self.path+'/proposals/'+child+'/apply',{'selected':['role']})
        self.assertEqual(status,200,result)
        self.assertIn('Vampire protector',next(c for c in self.state()['snapshot']['characters'] if c['id']==self.cid)['description'])
        source=next(p for p in self.state()['proposals'] if p['id']==pid)
        self.assertEqual(source['data']['_issue_states']['unresolved:0']['status'],'resolved')

    def test_resolve_reaches_gemini_transport_using_compatible_json_mode(self):
        import io
        import gemini_transport
        pid=self.issue_proposal();before=self.state()['snapshot']
        output={'reply':'The role is not in the saved profile.',
                'questions':['Would you like me to add the vampire protector role?'],
                'changes':[],'review':[],'unresolved':[],
                'resolution':{'state':'needs_input','explanation':'Please confirm the missing profile detail.','evidence':[]}}
        response={'candidates':[{'finishReason':'STOP','content':{'parts':[{'text':json.dumps(output)}]}}]}
        original_urlopen=gemini_transport.urllib.request.urlopen
        requests=[]
        def fake_remote(request,*args,**kwargs):
            if getattr(request,'full_url','').startswith('https://generativelanguage.googleapis.com/'):
                requests.append(request)
                return io.BytesIO(json.dumps(response).encode())
            return original_urlopen(request,*args,**kwargs)
        with patch.object(srv,'_OPENAI_KEY','test'),patch.object(srv,'_AI_PROVIDER','gemini'),patch.object(gemini_transport.urllib.request,'urlopen',side_effect=fake_remote):
            _,created=self.call('POST',self.path+'/tasks',{'proposal_id':pid,'resolve_issue':{'kind':'unresolved','index':0}})
            task=self.poll(created['task_id'])
        self.assertEqual(task['status'],'succeeded',task)
        self.assertEqual(len(requests),1)
        payload=json.loads(requests[0].data)
        self.assertEqual(payload['generationConfig'],{'maxOutputTokens':8000,'temperature':0.7,'responseMimeType':'application/json'})
        self.assertIn('OUTPUT JSON CONTRACT:',payload['systemInstruction']['parts'][0]['text'])
        self.assertEqual(self.state()['snapshot'],before)
        child=next(p for p in self.state()['proposals'] if p['id']==task['result']['proposal_id'])
        self.assertEqual(child['data']['questions'],output['questions'])

    def test_operation_repair_is_bounded_and_cannot_bypass_write_validation(self):
        before=self.state()['snapshot']
        bad={'reply':'Draft','changes':[{'id':'a','op':'delete','path':'body','before':'Original story','after':'', 'sources':['request']}]}
        outside={'reply':'Draft','changes':[{'id':'a','op':'update','path':'characters/foreign/description','before':'','after':'New', 'sources':['request']}]}
        for repaired in (bad,outside):
            with self.subTest(repaired=repaired),patch.object(srv,'_OPENAI_KEY','test'),patch.object(srv,'ai_chat',side_effect=[json.dumps(bad),json.dumps(repaired)]) as provider:
                _,created=self.call('POST',self.path+'/tasks',{'message':'Review'})
                task=self.poll(created['task_id'])
            self.assertEqual(task['status'],'failed',task)
            self.assertEqual(provider.call_count,2)
            self.assertEqual(self.state()['proposals'],[])
            self.assertEqual(self.state()['snapshot'],before)

    def test_bad_source_alias_gets_one_repair_without_writing_saved_work(self):
        before=self.state()['snapshot']
        bad={'reply':'Draft','changes':[{'id':'a','path':'body','before':'Original story','after':'New story','sources':['story_text'],'depends_on':[]}]}
        good={'reply':'Draft','changes':[{'id':'a','path':'body','before':'Original story','after':'New story','sources':['body'],'depends_on':[]}]}
        with patch.object(srv,'_OPENAI_KEY','test'),patch.object(srv,'ai_chat',side_effect=[json.dumps(bad),json.dumps(good)]) as provider:
            _,created=self.call('POST',self.path+'/tasks',{'message':'Review the story.'})
            task=self.poll(created['task_id'])
        self.assertEqual(task['status'],'succeeded',task)
        self.assertEqual(provider.call_count,2)
        self.assertIn('SOURCE REFERENCE CORRECTION',provider.call_args.args[0])
        self.assertEqual(self.state()['snapshot'],before)

    def test_agent_task_is_persistent_and_never_applies_output(self):
        reply=json.dumps({'reply':'Proposal ready','questions':[], 'changes':[{'id':'a','path':'body','before':'Original story','after':'Candidate story','sources':['body'],'depends_on':[]}], 'review':[{'source':self.cid,'finding':'Kept character state'}],'unresolved':[]})
        with patch.object(srv,'_OPENAI_KEY','test-only'),patch.object(srv,'ai_chat',return_value=reply):
            status,result=self.call('POST',self.path+'/tasks',{'message':'Review this story'})
            self.assertEqual(status,202,result);task=self.poll(result['task_id'])
        self.assertEqual(task['status'],'succeeded',task)
        self.assertEqual(self.state()['snapshot']['body'],'Original story')
        self.assertEqual(len(self.state()['proposals']),1)
        self.assertEqual([m['role'] for m in self.state()['messages']],['user','assistant'])

    def test_answers_persist_and_followup_keeps_scope_until_explicit_approval(self):
        self.call('POST',self.path,{'node':{'title':'Selected scene','text':'At sea','refs':[]}})
        node=self.state()['snapshot']['nodes'][0]
        self.call('POST',self.path,{'node':{'title':'SECRET OTHER CHAPTER','text':'Never disclose this scene','refs':[]}})
        initial={'reply':'Please clarify.','questions':['Who is speaking?','What is her goal?'],'changes':[]}
        revised={'reply':'Suggested scene revision.','questions':[],'changes':[{'id':'a','path':'nodes/'+node['id']+'/text','before':'At sea','after':'Mira seeks the lighthouse.','sources':[node['id']],'depends_on':[]}]}
        with patch.object(srv,'_OPENAI_KEY','test'),patch.object(srv,'ai_chat',side_effect=[json.dumps(initial),json.dumps(revised)]) as provider:
            _,created=self.call('POST',self.path+'/tasks',{'message':'Review selected scene','scope':'node','node_id':node['id'],'write_node_only':True})
            old=self.poll(created['task_id']);self.assertEqual(old['status'],'succeeded',old)
            pid=old['result']['proposal_id']; before=self.state()['snapshot']
            status,_=self.call('POST',self.path+'/proposals/'+pid+'/answers',{'answers':['Mira','Find the lighthouse'],'note':'Keep the sea setting.'})
            self.assertEqual(status,200)
            saved=next(p for p in self.state()['proposals'] if p['id']==pid)
            self.assertEqual(saved['data']['_discussion']['answers'],['Mira','Find the lighthouse'])
            self.assertEqual(self.state()['snapshot'],before)
            request_id=core.ident()
            status,result=self.call('POST',self.path+'/tasks',{'proposal_id':pid,'scope':'all','node_id':None,'request_id':request_id})
            self.assertEqual(status,202,result)
            task=self.poll(result['task_id']);self.assertEqual(task['status'],'succeeded',task)
            self.assertEqual(task['request']['scope'],'node')
            self.assertTrue(task['request']['write_node_only'])
            self.assertEqual(task['request']['followup']['questions'],initial['questions'])
            prompt=provider.call_args.args[0]
            self.assertIn('Find the lighthouse',prompt)
            self.assertNotIn('SECRET OTHER CHAPTER',prompt)
            self.assertEqual(self.state()['snapshot'],before)
            status,retried=self.call('POST',self.path+'/tasks',{'proposal_id':pid,'request_id':request_id})
            self.assertEqual(status,202,retried);self.assertEqual(provider.call_count,2)
        self.assertEqual(next(p for p in self.state()['proposals'] if p['id']==pid)['status'],'superseded')
        self.assertEqual(self.call('POST',self.path+'/proposals/'+task['result']['proposal_id']+'/apply',{'selected':['a']})[0],200)
        self.assertEqual(next(n for n in self.state()['snapshot']['nodes'] if n['id']==node['id'])['text'],'Mira seeks the lighthouse.')

    def test_answer_drafts_reject_wrong_question_count_and_other_accounts(self):
        pid=self.proposal()
        status,_=self.call('POST',self.path+'/proposals/'+pid+'/answers',{'answers':['unmatched answer']})
        self.assertEqual(status,400)
        self.assertEqual(self.call('POST',self.path+'/proposals/'+pid+'/answers',{'answers':[],'note':'My note'},self.other)[0],404)
        with patch.object(srv,'_OPENAI_KEY','test'),patch.object(srv,'ai_chat') as provider:
            self.assertEqual(self.call('POST',self.path+'/tasks',{'proposal_id':pid},self.other)[0],404)
            provider.assert_not_called()

    def test_failed_followup_keeps_original_proposal_and_answers(self):
        initial=json.dumps({'reply':'Name?','questions':['Name?'],'changes':[]})
        with patch.object(srv,'_OPENAI_KEY','test'),patch.object(srv,'ai_chat',return_value=initial):
            _,created=self.call('POST',self.path+'/tasks',{'message':'Review'})
            old=self.poll(created['task_id']);pid=old['result']['proposal_id']
        self.call('POST',self.path+'/proposals/'+pid+'/answers',{'answers':['Mira'],'note':''})
        with patch.object(srv,'_OPENAI_KEY','test'),patch.object(srv,'ai_chat',side_effect=RuntimeError('Service unavailable')):
            _,created=self.call('POST',self.path+'/tasks',{'proposal_id':pid})
            self.assertEqual(self.poll(created['task_id'])['status'],'failed')
        proposal=next(p for p in self.state()['proposals'] if p['id']==pid)
        self.assertEqual(proposal['status'],'pending')
        self.assertEqual(proposal['data']['_discussion']['answers'],['Mira'])

    def test_invalid_agent_sources_fail_without_a_proposal(self):
        output=json.dumps({'reply':'bad','changes':[{'id':'x','path':'body','before':'Original story','after':'Bad','sources':['another-book'],'depends_on':[]}]})
        with patch.object(srv,'_OPENAI_KEY','test-only'),patch.object(srv,'ai_chat',return_value=output):
            _,result=self.call('POST',self.path+'/tasks',{'message':'Check'})
            task=self.poll(result['task_id'])
        self.assertEqual(task['status'],'failed');self.assertEqual(self.state()['proposals'],[])
        self.assertEqual(self.state()['snapshot']['body'],'Original story')

    def test_cancelled_task_cannot_publish_late_result(self):
        entered,release=threading.Event(),threading.Event()
        def delayed(*args, **kwargs):
            entered.set();release.wait(3)
            return json.dumps({'reply':'late','changes':[]})
        with patch.object(srv,'_OPENAI_KEY','test-only'),patch.object(srv,'ai_chat',side_effect=delayed):
            _,result=self.call('POST',self.path+'/tasks',{'message':'Review'})
            self.assertTrue(entered.wait(2))
            self.assertEqual(self.call('POST',self.path+'/tasks/'+result['task_id']+'/cancel',{})[0],200)
            release.set();time.sleep(.1)
            self.assertEqual(self.poll(result['task_id'])['status'],'cancelled')
        self.assertEqual(self.state()['proposals'],[])

    def test_node_scope_excludes_other_chapters(self):
        self.call('POST',self.path,{'node':{'title':'Chapter six','text':'Meeting scene','refs':[self.cid]}})
        self.call('POST',self.path,{'node':{'title':'Secret chapter','text':'SECRET-OTHER-CHAPTER'}})
        node=self.state()['snapshot']['nodes'][0]
        with patch.object(srv,'_OPENAI_KEY','test-only'),patch.object(srv,'ai_chat',return_value='{"reply":"Scoped","changes":[]}') as provider:
            _,result=self.call('POST',self.path+'/tasks',{'message':'Only check this chapter','scope':'node','node_id':node['id'],'write_node_only':True})
            task=self.poll(result['task_id'])
        self.assertEqual(task['status'],'succeeded',task)
        prompt=provider.call_args.args[0]
        self.assertNotIn('SECRET-OTHER-CHAPTER',prompt);self.assertIn('Meeting scene',prompt)

    def test_categories_preview_move_undo_and_delete_preserve_work(self):
        _,cat=self.call('POST','/api/journal/shelf/category',{'name':'Fantasy'})
        before=self.state()['snapshot']
        _,batch=self.call('POST','/api/journal/shelf/move',{'moves':[{'notebook_id':self.nb,'category_id':cat['id']}]})
        self.assertEqual(self.state()['snapshot'],before)
        self.assertEqual(self.call('POST','/api/journal/shelf/undo',{'batch_id':batch['batch_id']})[0],200)
        self.assertEqual(self.call('POST','/api/journal/shelf/category',{'id':cat['id'],'remove':True})[0],200)
        self.assertEqual(self.state()['snapshot'],before)

    def test_shelf_ai_suggestion_does_not_move_or_read_full_story(self):
        output=json.dumps({'moves':[{'notebook_id':self.nb,'category_name':'Fantasy','reason':'Synopsis'}],'unresolved':[]})
        with patch.object(srv,'_OPENAI_KEY','test-only'),patch.object(srv,'ai_chat',return_value=output) as provider:
            status,result=self.call('POST','/api/journal/shelf/suggest',{'notebook_ids':[self.nb]})
        self.assertEqual(status,200,result);self.assertNotIn('Original story',provider.call_args.args[0])
        _,shelf=self.call('GET','/api/journal/shelf');self.assertIsNone(shelf['books'][0]['category_id'])
        status,_=self.call('POST','/api/journal/shelf/move',{'moves':result['moves']})
        self.assertEqual(status,200)

    def test_image_candidate_is_not_applied_before_use_and_can_undo(self):
        body={'kind':'portrait','character_id':self.cid,'b64':base64.b64encode(PNG).decode()}
        status,image=self.call('POST',self.path+'/images',body);self.assertEqual(status,200,image)
        self.assertIsNone(self.state()['snapshot']['characters'][0]['portrait_mime'])

        self.assertEqual(self.call('POST',self.path+'/images/'+image['candidate_id']+'/use',{})[0],200)
        self.assertEqual(self.state()['snapshot']['characters'][0]['portrait_mime'],'image/png')
        self.assertEqual(self.call('POST',self.path+'/images/'+image['candidate_id']+'/undo',{})[0],200)
        self.assertIsNone(self.state()['snapshot']['characters'][0]['portrait_mime'])

    def test_text_and_image_apply_and_undo_are_one_batch(self):
        _,image=self.call('POST',self.path+'/images',{'kind':'portrait','character_id':self.cid,'b64':base64.b64encode(PNG).decode()})
        pid=self.proposal();before=self.state()['snapshot']
        status,result=self.call('POST',self.path+'/proposals/'+pid+'/apply',{'selected':['a'],'image_ids':[image['candidate_id']]})
        self.assertEqual(status,200,result)
        after=self.state()['snapshot'];self.assertEqual(after['characters'][0]['portrait_mime'],'image/png');self.assertEqual(after['characters'][0]['description'],'Gold eyes')
        self.assertEqual(self.call('POST',self.path+'/images/'+image['candidate_id']+'/undo',{})[0],409)
        self.assertEqual(self.call('POST',self.path+'/batches/'+result['batch_id']+'/undo',{})[0],200)
        self.assertEqual(self.state()['snapshot'],before)

    def test_image_failure_rolls_back_the_text_batch(self):
        pid=self.proposal();before=self.state()['snapshot']
        status,_=self.call('POST',self.path+'/proposals/'+pid+'/apply',{'selected':['a'],'image_ids':['missing']})
        self.assertEqual(status,409);self.assertEqual(self.state()['snapshot'],before)

    def test_task_retry_id_is_bound_and_idempotent(self):
        request_id=core.ident()
        with patch.object(srv,'_OPENAI_KEY','test-only'),patch.object(srv,'ai_chat',return_value='{"reply":"done","changes":[]}') as provider:
            _,first=self.call('POST',self.path+'/tasks',{'message':'Review','request_id':request_id})
            self.poll(first['task_id'])
            _,second=self.call('POST',self.path+'/tasks',{'message':'Review','request_id':request_id})
        self.assertEqual(first['task_id'],second['task_id']);self.assertEqual(provider.call_count,1)

    def test_review_draft_is_saved_without_modifying_formal_work(self):
        before=self.state()['snapshot']
        self.assertEqual(self.call('POST',self.path,{'draft':{'message':'A pending idea','scope':'all'}})[0],200)
        state=self.state();self.assertEqual(state['draft']['message'],'A pending idea');self.assertEqual(state['snapshot'],before)

    def test_natural_language_read_limit_requires_explicit_node_scope(self):
        with patch.object(srv,'_OPENAI_KEY','test-only'),patch.object(srv,'ai_chat') as provider:
            status,_=self.call('POST',self.path+'/tasks',{'message':'只看第6章，检查对话。'})
        self.assertEqual(status,400);provider.assert_not_called()

    def test_reading_position_and_text_export(self):
        self.assertEqual(self.call('POST',self.path,{'position':{'panel':'body','scroll':450}})[0],200)
        self.assertEqual(self.state()['position'],{'panel':'body','scroll':450})
        request=urllib.request.Request(harness.BASE+self.path+'/text',headers={'Cookie':self.cookie})
        with urllib.request.urlopen(request,timeout=5) as response:
            self.assertIn('markdown',response.headers['Content-Type'])
            self.assertIn('林澈',response.read().decode())

    def test_cover_upload_preview_apply_and_export_restore(self):
        status,image=self.call('POST',self.path+'/images',{'kind':'cover','b64':base64.b64encode(PNG).decode()})
        self.assertEqual(status,200)
        self.assertIsNone(self.state()['snapshot']['cover_id'])
        self.assertEqual(self.call('POST',self.path+'/images/'+image['candidate_id']+'/use',{})[0],200)
        request=urllib.request.Request(harness.BASE+self.path+'/export',headers={'Cookie':self.cookie})
        with urllib.request.urlopen(request,timeout=5) as response:blob=response.read()
        status,result=self.multipart('/api/journal/restore',blob)
        self.assertEqual(status,200,result)
        _,state=self.call('GET','/api/notebooks/'+result['notebook_id']+'/journal')
        self.assertIsNotNone(state['snapshot']['cover_id'])

    def multipart(self,path,blob,name='project.zip'):
        boundary='journal-test-boundary'
        data=(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{name}"\r\nContent-Type: application/zip\r\n\r\n'.encode()+blob+f'\r\n--{boundary}--\r\n'.encode())
        request=urllib.request.Request(harness.BASE+path,data=data,headers={'Cookie':self.cookie,'Content-Type':'multipart/form-data; boundary='+boundary},method='POST')
        try:
            with urllib.request.urlopen(request,timeout=5) as response:return response.status,json.load(response)
        except urllib.error.HTTPError as error:
            return error.code,json.load(error)

    def test_export_and_restore_create_new_project_preserving_original(self):
        self.assertFalse(self.state()['has_archive'])
        self.call('POST',self.path,{'node':{'title':'救援后','text':'Meeting','stage':'Chapter 6','refs':[self.cid]}})
        before=self.state()['snapshot']
        request=urllib.request.Request(harness.BASE+self.path+'/export',headers={'Cookie':self.cookie})
        with urllib.request.urlopen(request,timeout=5) as response:blob=response.read()
        status,result=self.multipart('/api/journal/restore',blob)
        self.assertEqual(status,200,result);self.assertNotEqual(result['notebook_id'],self.nb)
        _,restored=self.call('GET','/api/notebooks/'+result['notebook_id']+'/journal')
        self.assertTrue(restored['has_archive'])
        self.assertEqual(restored['snapshot']['body'],before['body'])
        self.assertEqual(restored['snapshot']['nodes'][0]['title'],'救援后')
        original=urllib.request.Request(harness.BASE+'/api/notebooks/'+result['notebook_id']+'/journal/original-archive',headers={'Cookie':self.cookie})
        with urllib.request.urlopen(original,timeout=5) as response:self.assertEqual(response.read(),blob)
        self.assertEqual(self.state()['snapshot'],before)

    def test_invalid_archive_and_unauthorized_workspace_are_rejected(self):
        self.assertEqual(self.multipart('/api/journal/restore',b'bad zip')[0],400)
        self.assertEqual(self.call('GET',self.path,cookie=self.other)[0],404)
        self.assertEqual(self.call('POST',self.path,{'worldline_id':'other-if','tags':[]})[0],403)

    def test_additive_schema_and_restart_recovery_preserve_saved_work(self):
        before=self.state()['snapshot'];tid=core.ident()
        with srv.get_db() as conn:
            conn.execute('INSERT INTO journal_tasks(id,notebook_id,request,status,result,error,created_at) VALUES(?,?,?,?,?,?,?)',(tid,self.nb,'{"message":"Saved pending request"}','running',None,None,core.stamp()))
        srv._RECOVERED_DATABASES.discard(srv.DB_PATH)
        srv.init_db()
        self.assertEqual(self.state()['snapshot'],before)
        task=self.poll(tid)
        self.assertEqual(task['status'],'failed');self.assertEqual(task['request']['message'],'Saved pending request')


if __name__=='__main__':
    try:
        result=unittest.main(exit=False,verbosity=2)
    finally:harness.teardown()
    raise SystemExit(0 if result.result.wasSuccessful() else 1)
