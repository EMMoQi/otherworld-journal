"""Independent IF integration tests (Kiro).

Real HTTP requests against the test server, a disposable SQLite database and a
mocked provider. No author database, key or real model is used.
Run: python -W error::ResourceWarning test_worldlines.py
"""
import base64
import io
import json
import secrets
import threading
import time
import unittest
import urllib.error
import urllib.request
import zipfile
from unittest.mock import patch

import test_server as harness
import journal_core as core

srv = harness.srv
srv.Handler.log_message = lambda *args: None
PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAusB9Y9Zl1sAAAAASUVORK5CYII=')
PNG_B = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==')


class IndependentIF(unittest.TestCase):
    def setUp(self):
        self.cookie = harness.get_real_cookie('if' + secrets.token_hex(5), 'pass1234')
        self.other = harness.get_real_cookie('ifo' + secrets.token_hex(5), 'pass1234')
        self.nb = self.call('POST', '/api/notebooks', {'title': 'Fog Sea'})[1]['id']
        self.cid, self.wid = 'c' + secrets.token_hex(8), 'w' + secrets.token_hex(8)
        status, _ = self.call('POST', f'/api/notebooks/{self.nb}', {
            'body': 'ORIGIN-STORY: she does not recognise him.', 'synopsis': 'Origin synopsis',
            'characters': [{'id': self.cid, 'name': 'Lin Che', 'description': 'Blue eyes'}],
            'worlds': [{'id': self.wid, 'name': 'Spell cost', 'description': 'Memory is the price'}]})
        self.assertEqual(status, 200)
        self.journal = f'/api/notebooks/{self.nb}/journal'
        self.call('POST', self.journal, {'node': {'title': 'Rescue', 'text': 'She casts the spell', 'stage': 'Chapter 5', 'refs': [self.cid, self.wid]}})
        status, upload = self.multipart(f'/api/notebooks/{self.nb}/imports', 'notes.txt', b'origin notes', 'text/plain')
        self.assertEqual(status, 200, upload)
        self.asset = upload['saved'][0]['id']
        self.call('POST', self.journal, {'asset': {'id': self.asset, 'stage': 'Chapter 3', 'status': 'accepted', 'notes': 'Blue-eyed sketch'}})
        self.origin = self.lines()[0]['id']
        self.compare_path = f'/api/notebooks/{self.nb}/worldlines/compare'
        self.borrow_path = f'/api/notebooks/{self.nb}/worldlines/borrow'

    # ── helpers ──
    def other_notebook_line(self):
        other_nb = self.call('POST', '/api/notebooks', {'title': 'Elsewhere'})[1]['id']
        return self.call('GET', f'/api/notebooks/{other_nb}/worldlines')[1]['worldlines'][0]['id']

    def call(self, method, path, body=None, cookie=None):
        return harness.req(method, path, body, cookie or self.cookie)

    def lines(self):
        status, data = self.call('GET', f'/api/notebooks/{self.nb}/worldlines')
        self.assertEqual(status, 200, data)
        return data['worldlines']

    def line(self, wl_id):
        status, data = self.call('GET', f'/api/notebooks/{self.nb}/worldlines/{wl_id}')
        self.assertEqual(status, 200, data)
        return data

    def state(self, wl_id=None):
        path = self.journal + (f'?worldline_id={wl_id}' if wl_id else '')
        status, data = self.call('GET', path)
        self.assertEqual(status, 200, data)
        return data

    def origin_snapshot(self):
        with srv.get_db() as conn:
            return core.snapshot(conn, self.nb)

    def multipart(self, path, filename, content, mime, fields=None, cookie=None):
        boundary = 'if-boundary-' + secrets.token_hex(4)
        parts = b''
        for name, value in (fields or {}).items():
            parts += (f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n').encode()
        parts += (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{filename}"\r\n'
                  f'Content-Type: {mime}\r\n\r\n').encode() + content + f'\r\n--{boundary}--\r\n'.encode()
        request = urllib.request.Request(harness.BASE + path, data=parts, method='POST', headers={
            'Cookie': cookie or self.cookie, 'Content-Type': 'multipart/form-data; boundary=' + boundary})
        try:
            with urllib.request.urlopen(request, timeout=5) as response:
                return response.status, json.load(response)
        except urllib.error.HTTPError as error:
            return error.code, json.load(error)

    def raw_get(self, path, cookie=None):
        request = urllib.request.Request(harness.BASE + path, headers={'Cookie': cookie or self.cookie})
        try:
            with urllib.request.urlopen(request, timeout=5) as response:
                return response.status, response.read()
        except urllib.error.HTTPError as error:
            return error.code, error.read()

    def create_if(self, entry='switch_world', source=None, **choices):
        source = source or self.origin
        status, preview = self.call('POST', f'/api/notebooks/{self.nb}/worldlines',
                                    {'preview': True, 'entry_point': entry, 'source_worldline_id': source, **choices})
        self.assertEqual(status, 200, preview)
        body = {'entry_point': entry, 'source_worldline_id': source, 'name': choices.pop('name', 'IF ' + secrets.token_hex(2)),
                'expected_source_version': preview['preview']['source_version'], **choices}
        status, created = self.call('POST', f'/api/notebooks/{self.nb}/worldlines', body)
        self.assertEqual(status, 200, created)
        return created['id'], preview['preview']

    def poll(self, tid, wl_id=None):
        for _ in range(150):
            status, result = self.call('GET', f'{self.journal}/tasks/{tid}')
            self.assertEqual(status, 200, result)
            if result['task']['status'] not in ('queued', 'running'):
                return result['task']
            time.sleep(.02)
        self.fail('Task did not finish')

    # ── migration ──
    def test_legacy_notebook_migration_is_additive_and_idempotent(self):
        legacy, cid, iid, pid = core.ident(), 'c' + secrets.token_hex(8), core.ident(), core.ident()
        with srv.get_db() as conn:
            uid = conn.execute('SELECT user_id FROM notebooks WHERE id=?', (self.nb,)).fetchone()['user_id']
            conn.execute('INSERT INTO notebooks(id,user_id,title,synopsis,body,created_at,updated_at) VALUES(?,?,?,?,?,?,?)',
                         (legacy, uid, 'Old book', 'Old synopsis', 'Old body', core.stamp(), core.stamp()))
            conn.execute('INSERT INTO characters(id,notebook_id,name,description,portrait,portrait_mime,sort_order) VALUES(?,?,?,?,?,?,0)',
                         (cid, legacy, 'Old hero', 'Old profile', PNG, 'image/png'))
            conn.execute('INSERT INTO imports VALUES(?,?,?,?,?,?,?,?,?)', (iid, legacy, uid, 'old.txt', 'text/plain; charset=utf-8', 3, b'old', core.stamp(), None))
            conn.execute('INSERT INTO journal_proposals(id,notebook_id,base_version,data,status,created_at) VALUES(?,?,?,?,?,?)',
                         (pid, legacy, 'v', core.dump({'reply': 'pending', 'changes': []}), 'pending', core.stamp()))
        for _ in range(2):
            srv.init_db()
        with srv.get_db() as conn:
            origins = conn.execute('SELECT id FROM worldlines WHERE notebook_id=? AND is_origin=1', (legacy,)).fetchall()
            self.assertEqual(len(origins), 1)
            self.assertIsNone(conn.execute('SELECT 1 FROM wl_body WHERE notebook_id=?', (legacy,)).fetchone(),
                              'origin must not get a second text store')
            nb = conn.execute('SELECT title,synopsis,body FROM notebooks WHERE id=?', (legacy,)).fetchone()
            self.assertEqual(tuple(nb), ('Old book', 'Old synopsis', 'Old body'))
            self.assertEqual(bytes(conn.execute('SELECT portrait FROM characters WHERE id=?', (cid,)).fetchone()[0]), PNG)
            self.assertEqual(bytes(conn.execute('SELECT data FROM imports WHERE id=?', (iid,)).fetchone()[0]), b'old')
            self.assertEqual(conn.execute('SELECT status FROM journal_proposals WHERE id=?', (pid,)).fetchone()[0], 'pending')
            snap = core.snapshot(conn, legacy)
        self.assertEqual(snap['body'], 'Old body')
        self.assertEqual([a['id'] for a in snap['assets']], [iid])

    def test_origin_has_one_canonical_text_store(self):
        wl, _ = self.create_if()
        self.call('POST', f'/api/notebooks/{self.nb}', {'body': 'Edited origin'})
        with srv.get_db() as conn:
            self.assertIsNone(conn.execute('SELECT 1 FROM wl_body WHERE worldline_id=?', (self.origin,)).fetchone())
        self.assertEqual(self.origin_snapshot()['body'], 'Edited origin')
        self.assertEqual(self.line(wl)['snapshot']['body'], '')
        status, _ = self.call('POST', f'/api/notebooks/{self.nb}/worldlines/{self.origin}', {'body': 'shadow'})
        self.assertEqual(status, 400)
        self.assertEqual(self.origin_snapshot()['body'], 'Edited origin')

    # ── creation ──
    def test_both_entry_points_copy_only_the_previewed_snapshot(self):
        node = self.state()['snapshot']['nodes'][0]['id']
        with srv.get_db() as conn:
            conn.execute('UPDATE characters SET portrait=?,portrait_mime=? WHERE id=?', (PNG, 'image/png', self.cid))
        before = self.origin_snapshot()
        modern, plan = self.create_if('switch_world', inherit_asset_ids=[self.asset])
        self.assertEqual([c['title'] for c in plan['inherit']['characters']], ['Lin Che'])
        self.assertEqual(plan['inherit']['worlds'], [])
        self.assertTrue(any('No earlier version' in n for n in plan['notes']))
        decision, plan2 = self.create_if('change_decision', inherit_node_ids=[node], branch_note='She never casts the spell', keep_source_text=True)
        self.assertEqual([w['title'] for w in plan2['inherit']['worlds']], ['Spell cost'])
        m = self.line(modern)
        self.assertEqual(len(m['characters']), 1)
        self.assertNotEqual(m['characters'][0]['id'], self.cid)
        self.assertTrue(m['characters'][0]['has_portrait'])
        self.assertEqual(m['snapshot']['worlds'], [])
        self.assertEqual((m['snapshot']['synopsis'], m['snapshot']['body']), ('', ''))
        asset = m['snapshot']['assets'][0]
        self.assertEqual((asset['id'], asset['status']), (self.asset, 'reference'))
        self.assertEqual(asset['inherited_from']['status'], 'accepted')
        d = self.line(decision)
        self.assertEqual(d['worldline']['branch_note'], 'She never casts the spell')
        copied = next(n for n in d['snapshot']['nodes'] if n['title'] == 'Rescue')
        self.assertNotEqual(copied['id'], node)
        self.assertEqual(sorted(copied['refs']), sorted([d['snapshot']['characters'][0]['id'], d['snapshot']['worlds'][0]['id']]))
        reference = next(n for n in d['snapshot']['nodes'] if n['title'].startswith('Source reference'))
        self.assertIn('ORIGIN-STORY', reference['text'])
        self.assertIn('not part of this IF', reference['stage'])
        self.assertEqual(d['snapshot']['body'], '', 'source story is a reference, not this line\'s story')
        self.assertTrue(any(p['kind'] == 'nodes' and p['source_id'] == node for p in d['inherited']))
        self.assertEqual(self.origin_snapshot(), before)

    def test_if_can_branch_from_another_if(self):
        first, _ = self.create_if()
        self.call('POST', f'/api/notebooks/{self.nb}/worldlines/{first}', {'characters': [{'id': self.line(first)['characters'][0]['id'], 'name': 'Lin Che', 'description': 'Modern student'}]})
        second, plan = self.create_if('change_decision', source=first)
        self.assertEqual(plan['source']['id'], first)
        self.assertEqual(self.line(second)['characters'][0]['description'], 'Modern student')
        self.assertEqual(next(w for w in self.lines() if w['id'] == second)['source_worldline_id'], first)

    def test_stale_preview_is_refused_and_creates_nothing(self):
        status, preview = self.call('POST', f'/api/notebooks/{self.nb}/worldlines',
                                    {'preview': True, 'entry_point': 'switch_world', 'source_worldline_id': self.origin})
        self.call('POST', f'/api/notebooks/{self.nb}', {'characters': [{'id': self.cid, 'name': 'Lin Che', 'description': 'Gold eyes'}]})
        status, result = self.call('POST', f'/api/notebooks/{self.nb}/worldlines', {
            'entry_point': 'switch_world', 'source_worldline_id': self.origin, 'name': 'Stale',
            'expected_source_version': preview['preview']['source_version']})
        self.assertEqual(status, 409, result)
        self.assertEqual(len(self.lines()), 1)

    def test_invalid_selection_creates_no_partial_line(self):
        status, _ = self.call('POST', f'/api/notebooks/{self.nb}/worldlines', {
            'entry_point': 'switch_world', 'source_worldline_id': self.origin, 'name': 'Bad',
            'inherit_character_ids': [self.cid, 'c-not-in-source']})
        self.assertEqual(status, 400)
        status, _ = self.call('POST', f'/api/notebooks/{self.nb}/worldlines', {
            'entry_point': 'switch_world', 'source_worldline_id': self.origin, 'name': '  '})
        self.assertEqual(status, 400)
        with srv.get_db() as conn:
            for table in ('worldlines', 'wl_characters', 'wl_body', 'wl_nodes', 'wl_asset_links', 'wl_inheritance'):
                count = conn.execute(f'SELECT COUNT(*) FROM {table} WHERE notebook_id=?', (self.nb,)).fetchone()[0]
                self.assertEqual(count, 1 if table == 'worldlines' else 0, table)

    # ── isolation ──
    def test_every_module_is_isolated_between_lines(self):
        a, _ = self.create_if(inherit_worldview_ids=[self.wid], inherit_asset_ids=[self.asset])
        b, _ = self.create_if(inherit_worldview_ids=[self.wid], inherit_asset_ids=[self.asset])
        before_b, before_origin = self.line(b)['snapshot'], self.origin_snapshot()
        la = self.line(a)
        status, _ = self.call('POST', f'/api/notebooks/{self.nb}/worldlines/{a}', {
            'title': 'Fog Sea', 'synopsis': 'A synopsis', 'body': 'A story',
            'characters': [{'id': la['characters'][0]['id'], 'name': 'Lin Che', 'description': 'Courier'}],
            'worlds': [{'id': la['worlds'][0]['id'], 'name': 'Transit', 'description': 'Metro lines'}]})
        self.assertEqual(status, 200)
        self.assertEqual(self.call('POST', self.journal, {'worldline_id': a, 'node': {'title': 'Station', 'text': 'Metro', 'refs': [la['characters'][0]['id']]}})[0], 200)
        self.assertEqual(self.call('POST', self.journal, {'worldline_id': a, 'asset': {'id': self.asset, 'stage': 'Modern', 'status': 'candidate', 'notes': 'Recoloured'}})[0], 200)
        self.assertEqual(self.line(b)['snapshot'], before_b)
        self.assertEqual(self.origin_snapshot(), before_origin)
        self.call('POST', f'/api/notebooks/{self.nb}', {'body': 'Origin rewritten'})
        self.assertEqual(self.line(a)['snapshot']['body'], 'A story')
        self.assertEqual(self.line(b)['snapshot']['body'], '')
        origin_asset = next(x for x in self.origin_snapshot()['assets'] if x['id'] == self.asset)
        self.assertEqual((origin_asset['status'], origin_asset['notes']), ('accepted', 'Blue-eyed sketch'))

    def test_if_save_validates_everything_before_writing(self):
        a, _ = self.create_if()
        self.call('POST', f'/api/notebooks/{self.nb}/worldlines/{a}', {'body': 'Kept'})
        for payload in ({'title': ' ', 'body': 'Lost'}, {'body': 'Lost', 'characters': [None]},
                        {'body': 'Lost', 'characters': [{'id': 'dup'}, {'id': 'dup'}]},
                        {'body': 'Lost', 'characters': [{'id': self.cid, 'name': 'Steal origin row'}]}):
            with self.subTest(payload=payload):
                self.assertIn(self.call('POST', f'/api/notebooks/{self.nb}/worldlines/{a}', payload)[0], (400, 409))
        self.assertEqual(self.line(a)['snapshot']['body'], 'Kept')
        self.assertEqual(self.origin_snapshot()['characters'][0]['name'], 'Lin Che')

    def test_origin_save_cannot_claim_if_records(self):
        a, _ = self.create_if()
        if_char = self.line(a)['characters'][0]['id']
        status, _ = self.call('POST', f'/api/notebooks/{self.nb}', {'body': 'Must not commit', 'characters': [{'id': if_char, 'name': 'X'}]})
        self.assertEqual(status, 409)
        self.assertNotEqual(self.origin_snapshot()['body'], 'Must not commit')
        self.assertEqual(self.line(a)['characters'][0]['name'], 'Lin Che')

    def test_legacy_null_journal_rows_belong_to_origin_only(self):
        a, _ = self.create_if()
        with srv.get_db() as conn:
            core.record_message(conn, self.nb, 'user', 'legacy origin chat')
            conn.execute('INSERT INTO journal_proposals(id,notebook_id,base_version,data,status,created_at) VALUES(?,?,?,?,?,?)',
                         (core.ident(), self.nb, 'v', core.dump({'reply': 'legacy', 'changes': []}), 'pending', core.stamp()))
        self.call('POST', self.journal, {'draft': {'message': 'origin draft'}, 'position': {'panel': 'body', 'scroll': 10}})
        if_state = self.state(a)
        self.assertEqual((if_state['messages'], if_state['proposals'], if_state['draft'], if_state['position']), ([], [], {}, {}))
        self.assertEqual(if_state['worldline_id'], a)
        origin = self.state(self.origin)
        self.assertEqual([m['content'] for m in origin['messages']], ['legacy origin chat'])
        self.assertEqual(len(origin['proposals']), 1)
        self.assertEqual(self.state('origin')['draft'], {'message': 'origin draft'})
        self.call('POST', self.journal, {'worldline_id': a, 'draft': {'message': 'IF draft'}, 'position': {'panel': 'synopsis', 'scroll': 3}})
        self.assertEqual(self.state(a)['draft'], {'message': 'IF draft'})
        self.assertEqual(self.state()['draft'], {'message': 'origin draft'})

    # ── authorization ──
    def test_account_notebook_line_and_object_ownership_are_enforced(self):
        a, _ = self.create_if()
        la = self.line(a)
        other_nb = self.call('POST', '/api/notebooks', {'title': 'Second'})[1]['id']
        other_line = self.call('POST', f'/api/notebooks/{other_nb}/worldlines', {
            'entry_point': 'switch_world', 'source_worldline_id': self.call('GET', f'/api/notebooks/{other_nb}/worldlines')[1]['worldlines'][0]['id'], 'name': 'Other IF'})[1]['id']
        # Another account
        for method, path, body in (('GET', f'/api/notebooks/{self.nb}/worldlines/{a}', None),
                                   ('POST', f'/api/notebooks/{self.nb}/worldlines/{a}', {'body': 'x'}),
                                   ('POST', f'/api/notebooks/{self.nb}/worldlines/{a}/delete', {}),
                                   ('GET', self.journal + f'?worldline_id={a}', None)):
            with self.subTest(path=path):
                self.assertEqual(self.call(method, path, body, self.other)[0], 404)
        self.assertEqual(self.raw_get(f'/api/notebooks/{self.nb}/worldlines/{a}/portrait/{la["characters"][0]["id"]}', self.other)[0], 404)
        # A line of another notebook used here
        self.assertEqual(self.call('GET', f'/api/notebooks/{self.nb}/worldlines/{other_line}')[0], 403)
        self.assertEqual(self.call('GET', self.journal + f'?worldline_id={other_line}')[0], 403)
        self.assertEqual(self.call('POST', self.journal, {'worldline_id': other_line, 'tags': []})[0], 403)
        self.assertEqual(self.call('POST', f'/api/notebooks/{self.nb}/worldlines', {
            'entry_point': 'switch_world', 'source_worldline_id': other_line, 'name': 'Hijack'})[0], 403)
        # Objects of another line
        self.assertEqual(self.call('POST', self.journal, {'worldline_id': a, 'node': {'title': 'Leak', 'refs': [self.cid]}})[0], 400)
        self.assertEqual(self.call('POST', self.journal, {'worldline_id': a, 'asset': {'id': self.asset, 'status': 'reference'}})[0], 404)
        origin_node = self.state()['snapshot']['nodes'][0]['id']
        self.assertEqual(self.call('POST', self.journal, {'worldline_id': a, 'node': {'id': origin_node, 'title': 'Overwrite'}})[0], 409)
        self.assertEqual(self.state()['snapshot']['nodes'][0]['title'], 'Rescue')
        status, _ = self.multipart(f'/api/notebooks/{self.nb}/imports', 'x.txt', b'x', 'text/plain', {'worldline_id': a, 'character_id': self.cid})
        self.assertEqual(status, 400)
        self.assertEqual(self.call('POST', f'/api/notebooks/{self.nb}/imports/{self.asset}/delete?worldline_id={a}')[0], 404)
        with patch.object(srv, '_OPENAI_KEY', 'test-only'), patch.object(srv, 'ai_chat') as chat:
            self.assertEqual(self.call('POST', '/api/ai/chat', {'message': 'Read', 'notebook_id': self.nb, 'worldline_id': other_line})[0], 403)
            chat.assert_not_called()

    # ── creative workflow inside an IF ──
    def if_with_story(self):
        a, _ = self.create_if()
        la = self.line(a)
        char = la['characters'][0]['id']
        self.call('POST', f'/api/notebooks/{self.nb}/worldlines/{a}', {
            'body': 'IF-STORY: they meet at the metro.', 'synopsis': 'IF synopsis',
            'characters': [{'id': char, 'name': 'Lin Che', 'description': 'Courier'}]})
        return a, char

    def test_review_task_reads_only_the_if_and_applies_and_undoes_there(self):
        a, char = self.if_with_story()
        before_origin = self.origin_snapshot()
        output = {'reply': 'Prepared IF changes.', 'questions': [], 'unresolved': [], 'review': [], 'changes': [
            {'id': 'profile', 'op': 'update', 'path': f'characters/{char}/description', 'before': 'Courier', 'after': 'Courier who keeps her memory',
             'reason': 'Author request', 'sources': ['request', char], 'depends_on': []},
            {'id': 'rule', 'op': 'create_world', 'path': 'worlds/new', 'before': None, 'after': {'name': 'Metro curfew', 'description': 'Trains stop at midnight'},
             'reason': 'Author request', 'sources': ['request'], 'depends_on': []},
            {'id': 'scene', 'op': 'create_node', 'path': 'nodes/new', 'before': None, 'after': {'title': 'Last train', 'text': 'She runs', 'notes': '', 'stage': 'Reunion', 'refs': [char, 'rule']},
             'reason': 'Author request', 'sources': ['request'], 'depends_on': ['rule']}]}
        with patch.object(srv, '_OPENAI_KEY', 'test'), patch.object(srv, 'ai_chat', return_value=json.dumps(output)) as provider:
            status, created = self.call('POST', f'{self.journal}/tasks', {'message': 'Develop the reunion', 'worldline_id': a})
            self.assertEqual(status, 202, created)
            task = self.poll(created['task_id'])
        self.assertEqual(task['status'], 'succeeded', task)
        prompt = provider.call_args.args[0]
        self.assertIn('IF-STORY', prompt)
        self.assertNotIn('ORIGIN-STORY', prompt)
        self.assertNotIn('Memory is the price', prompt)
        self.assertEqual(self.state()['proposals'], [], 'IF proposal must not appear in the origin')
        proposal = self.state(a)['proposals'][0]
        self.assertEqual(proposal['worldline_id'], a)
        scene = next(c for c in proposal['data']['changes'] if c['id'] == 'scene')
        self.assertIn('profile', scene['depends_on'], 'scene referencing an updated character depends on it')
        status, applied = self.call('POST', f'{self.journal}/proposals/{proposal["id"]}/apply', {'selected': ['profile', 'rule', 'scene']})
        self.assertEqual(status, 200, applied)
        snap = self.line(a)['snapshot']
        self.assertEqual(snap['characters'][0]['description'], 'Courier who keeps her memory')
        self.assertEqual([w['name'] for w in snap['worlds']], ['Metro curfew'])
        new_scene = next(n for n in snap['nodes'] if n['title'] == 'Last train')
        self.assertEqual(sorted(new_scene['refs']), sorted([char, snap['worlds'][0]['id']]))
        self.assertEqual(self.origin_snapshot(), before_origin)
        self.assertEqual(self.state(a)['batches'][0]['worldline_id'], a)
        self.assertEqual(self.call('POST', f'{self.journal}/batches/{applied["batch_id"]}/undo', {})[0], 200)
        snap = self.line(a)['snapshot']
        self.assertEqual(snap['characters'][0]['description'], 'Courier')
        self.assertEqual(snap['worlds'], [])
        self.assertFalse(any(n['title'] == 'Last train' for n in snap['nodes']))
        self.assertEqual(self.origin_snapshot(), before_origin)

    def test_answers_resolve_and_later_stay_on_the_proposal_line(self):
        a, char = self.if_with_story()
        first = {'reply': 'Questions', 'questions': ['What is her job?'], 'unresolved': ['Check the metro rule'], 'changes': []}
        with patch.object(srv, '_OPENAI_KEY', 'test'), patch.object(srv, 'ai_chat', return_value=json.dumps(first)):
            _, created = self.call('POST', f'{self.journal}/tasks', {'message': 'Develop her job', 'worldline_id': a})
            pid = self.poll(created['task_id'])['result']['proposal_id']
        self.assertEqual(self.call('POST', f'{self.journal}/proposals/{pid}/answers', {'answers': ['Courier'], 'note': '', 'worldline_id': a})[0], 200)
        self.assertEqual(self.call('POST', f'{self.journal}/proposals/{pid}/issue', {'kind': 'unresolved', 'index': 0, 'action': 'defer'})[0], 200)
        with patch.object(srv, '_OPENAI_KEY', 'test'), patch.object(srv, 'ai_chat') as provider:
            status, _ = self.call('POST', f'{self.journal}/tasks', {'proposal_id': pid, 'worldline_id': self.origin})
            self.assertEqual(status, 409, 'a follow-up cannot be sent from another line')
            provider.assert_not_called()
        resolved = {'reply': 'Saved', 'questions': [], 'unresolved': [], 'changes': [],
                    'resolution': {'state': 'already_satisfied', 'explanation': 'The job is saved.', 'evidence': [{'source': char, 'quote': 'Courier'}]}}
        with patch.object(srv, '_OPENAI_KEY', 'test'), patch.object(srv, 'ai_chat', return_value=json.dumps(resolved)):
            _, created = self.call('POST', f'{self.journal}/tasks', {'proposal_id': pid, 'resolve_issue': {'kind': 'questions', 'index': 0}, 'worldline_id': a})
            task = self.poll(created['task_id'])
        self.assertEqual(task['status'], 'succeeded', task)
        self.assertEqual(task['request']['worldline_id'], a)
        source = next(p for p in self.state(a)['proposals'] if p['id'] == pid)
        self.assertEqual(source['data']['_issue_states']['questions:0']['status'], 'resolved')
        self.assertEqual(source['data']['_issue_states']['unresolved:0']['status'], 'deferred')
        self.assertEqual(self.state()['proposals'], [])

    def test_late_origin_task_result_never_enters_an_if(self):
        entered, release = threading.Event(), threading.Event()
        def delayed(*args, **kwargs):
            entered.set(); release.wait(3)
            return json.dumps({'reply': 'Late origin idea', 'questions': ['Origin question?'], 'changes': []})
        with patch.object(srv, '_OPENAI_KEY', 'test'), patch.object(srv, 'ai_chat', side_effect=delayed):
            _, created = self.call('POST', f'{self.journal}/tasks', {'message': 'Origin review'})
            self.assertTrue(entered.wait(2))
            a, _ = self.create_if()
            self.call('POST', f'/api/notebooks/{self.nb}/worldlines/{a}', {'body': 'IF moved on'})
            release.set()
            task = self.poll(created['task_id'])
        self.assertEqual(task['status'], 'succeeded', task)
        self.assertEqual(self.state(a)['proposals'], [])
        self.assertEqual(self.state(a)['messages'], [])
        self.assertEqual(self.state()['proposals'][0]['data']['reply'], 'Late origin idea')
        self.assertEqual(self.line(a)['snapshot']['body'], 'IF moved on')

    def test_chat_reads_and_records_only_the_sending_line(self):
        a, _ = self.if_with_story()
        with patch.object(srv, '_OPENAI_KEY', 'test-only'), patch.object(srv, 'ai_chat', return_value='IF suggestion') as chat:
            status, result = self.call('POST', '/api/ai/chat', {'message': 'Ideas?', 'notebook_id': self.nb, 'worldline_id': a})
        self.assertEqual(status, 200, result)
        prompt = chat.call_args.args[0]
        self.assertIn('IF-STORY', prompt)
        self.assertNotIn('ORIGIN-STORY', prompt)
        self.assertEqual(result['context_sent']['worldline_id'], a)
        self.assertEqual([m['content'] for m in self.state(a)['messages']], ['Ideas?', 'IF suggestion'])
        self.assertEqual(self.state()['messages'], [])
        with patch.object(srv, '_OPENAI_KEY', 'test-only'), patch.object(srv, 'ai_chat', return_value='Origin reply') as chat:
            self.call('POST', '/api/ai/chat', {'message': 'Origin?', 'notebook_id': self.nb})
        self.assertEqual(chat.call_args.args[2], [], 'origin history must not include IF messages')

    # ── portraits, candidates, files ──
    def test_if_portrait_upload_display_and_candidate_use_undo(self):
        a, char = self.if_with_story()
        status, result = self.multipart(f'/api/notebooks/{self.nb}/worldlines/{a}/portrait/{char}', 'p.png', PNG, 'image/png')
        self.assertEqual(status, 200, result)
        self.assertEqual(self.raw_get(f'/api/notebooks/{self.nb}/worldlines/{a}/portrait/{char}'), (200, PNG))
        self.assertTrue(self.line(a)['characters'][0]['has_portrait'])
        self.assertEqual(self.raw_get(f'/api/characters/{self.cid}/portrait')[0], 404, 'origin portrait untouched')
        self.assertEqual(self.raw_get(f'/api/characters/{char}/portrait')[0], 404, 'IF character is not served as origin')
        status, _ = self.call('POST', f'{self.journal}/images', {'kind': 'portrait', 'character_id': self.cid, 'worldline_id': a, 'b64': base64.b64encode(PNG_B).decode()})
        self.assertEqual(status, 404, 'origin character is not a portrait target inside the IF')
        status, candidate = self.call('POST', f'{self.journal}/images', {'kind': 'portrait', 'character_id': char, 'worldline_id': a, 'b64': base64.b64encode(PNG_B).decode()})
        self.assertEqual(status, 200, candidate)
        self.assertEqual(self.state()['images'], [])
        self.assertEqual(self.call('POST', f'{self.journal}/images/{candidate["candidate_id"]}/use', {'worldline_id': self.origin})[0], 409)
        self.assertEqual(self.call('POST', f'{self.journal}/images/{candidate["candidate_id"]}/use', {'worldline_id': a})[0], 200)
        self.assertEqual(self.raw_get(f'/api/notebooks/{self.nb}/worldlines/{a}/portrait/{char}')[1], PNG_B)
        self.assertTrue(self.state(a)['images'][0]['is_current'])
        self.assertEqual(self.call('POST', f'{self.journal}/images/{candidate["candidate_id"]}/undo', {'worldline_id': a})[0], 200)
        self.assertEqual(self.raw_get(f'/api/notebooks/{self.nb}/worldlines/{a}/portrait/{char}')[1], PNG)

    def test_if_upload_is_owned_by_the_line_and_hidden_from_origin(self):
        a, char = self.if_with_story()
        status, upload = self.multipart(f'/api/notebooks/{self.nb}/imports', 'metro.txt', b'metro notes', 'text/plain', {'worldline_id': a, 'character_id': char})
        self.assertEqual(status, 200, upload)
        fid = upload['saved'][0]['id']
        self.assertNotIn(fid, [i['id'] for i in self.call('GET', f'/api/notebooks/{self.nb}')[1]['notebook']['imports']])
        self.assertNotIn(fid, [x['id'] for x in self.origin_snapshot()['assets']])
        listing = self.line(a)['imports']
        self.assertEqual(next(i for i in listing if i['id'] == fid)['character_id'], char)
        self.assertIn(fid, [i['id'] for i in self.call('GET', f'/api/notebooks/{self.nb}/imports?worldline_id={a}')[1]['imports']])
        self.assertEqual(self.call('POST', f'/api/notebooks/{self.nb}/imports/{fid}/delete')[0], 404, 'origin cannot delete an IF-owned file')

    def test_shared_file_bytes_survive_until_the_last_line_releases_them(self):
        a, _ = self.create_if(inherit_asset_ids=[self.asset])
        status, result = self.call('POST', f'/api/notebooks/{self.nb}/imports/{self.asset}/delete')
        self.assertEqual((status, result.get('file')), (200, 'retained'))
        self.assertNotIn(self.asset, [x['id'] for x in self.origin_snapshot()['assets']])
        self.assertEqual(self.raw_get(f'/api/imports/{self.asset}/download'), (200, b'origin notes'))
        self.assertIn(self.asset, [x['id'] for x in self.line(a)['snapshot']['assets']])
        status, result = self.call('POST', f'/api/notebooks/{self.nb}/imports/{self.asset}/delete?worldline_id={a}')
        self.assertEqual((status, result.get('file')), (200, 'deleted'))
        self.assertEqual(self.raw_get(f'/api/imports/{self.asset}/download')[0], 404)

    def test_deleting_an_if_keeps_origin_and_files_other_lines_use(self):
        a, _ = self.create_if(inherit_asset_ids=[self.asset])
        b, _ = self.create_if(inherit_asset_ids=[self.asset])
        status, upload = self.multipart(f'/api/notebooks/{self.nb}/imports', 'own.txt', b'own', 'text/plain', {'worldline_id': a})
        own = upload['saved'][0]['id']
        before = self.origin_snapshot()
        self.assertEqual(self.call('POST', f'/api/notebooks/{self.nb}/worldlines/{a}/delete', {})[0], 200)
        self.assertEqual([w['id'] for w in self.lines()], [self.origin, b])
        self.assertEqual(self.origin_snapshot(), before)
        self.assertEqual(self.raw_get(f'/api/imports/{self.asset}/download')[0], 200)
        self.assertIn(self.asset, [x['id'] for x in self.line(b)['snapshot']['assets']])
        self.assertEqual(self.raw_get(f'/api/imports/{own}/download')[0], 404)
        self.assertEqual(self.call('POST', f'/api/notebooks/{self.nb}/worldlines/{self.origin}/delete', {})[0], 400)

    # ── export / restore ──
    def export(self):
        status, blob = self.raw_get(f'{self.journal}/export')
        self.assertEqual(status, 200)
        return blob

    def restore(self, blob):
        boundary = 'restore-' + secrets.token_hex(4)
        data = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="p.zip"\r\nContent-Type: application/zip\r\n\r\n'.encode()
                + blob + f'\r\n--{boundary}--\r\n'.encode())
        request = urllib.request.Request(harness.BASE + '/api/journal/restore', data=data, method='POST',
                                         headers={'Cookie': self.cookie, 'Content-Type': 'multipart/form-data; boundary=' + boundary})
        try:
            with urllib.request.urlopen(request, timeout=5) as response:
                return response.status, json.load(response)
        except urllib.error.HTTPError as error:
            return error.code, json.load(error)

    def test_export_restore_maps_every_line_and_reference(self):
        node = self.state()['snapshot']['nodes'][0]['id']
        a, _ = self.create_if('change_decision', inherit_node_ids=[node], inherit_asset_ids=[self.asset], branch_note='No spell')
        la = self.line(a)
        char = la['characters'][0]['id']
        self.call('POST', f'/api/notebooks/{self.nb}/worldlines/{a}', {'body': 'IF body', 'characters': [{'id': char, 'name': 'Lin Che', 'description': 'Kept memory'}]})
        self.multipart(f'/api/notebooks/{self.nb}/worldlines/{a}/portrait/{char}', 'p.png', PNG, 'image/png')
        _, own = self.multipart(f'/api/notebooks/{self.nb}/imports', 'if-only.txt', b'if only', 'text/plain', {'worldline_id': a})
        with patch.object(srv, '_OPENAI_KEY', 'test-only'), patch.object(srv, 'ai_chat', return_value='IF reply'):
            self.call('POST', '/api/ai/chat', {'message': 'IF chat', 'notebook_id': self.nb, 'worldline_id': a})
        origin_before = self.origin_snapshot()
        status, restored = self.restore(self.export())
        self.assertEqual(status, 200, restored)
        new_nb = restored['notebook_id']
        lines = self.call('GET', f'/api/notebooks/{new_nb}/worldlines')[1]['worldlines']
        self.assertEqual([w['is_origin'] for w in lines], [1, 0])
        new_origin, new_if = lines[0]['id'], lines[1]['id']
        self.assertNotIn(new_if, (a, self.origin))
        self.assertEqual((lines[1]['source_worldline_id'], lines[1]['entry_point'], lines[1]['branch_note']), (new_origin, 'change_decision', 'No spell'))
        _, line = self.call('GET', f'/api/notebooks/{new_nb}/worldlines/{new_if}')
        snap = line['snapshot']
        self.assertEqual(snap['body'], 'IF body')
        self.assertEqual(snap['characters'][0]['description'], 'Kept memory')
        new_char = snap['characters'][0]['id']
        self.assertNotEqual(new_char, char)
        self.assertTrue(line['characters'][0]['has_portrait'])
        copied = next(n for n in snap['nodes'] if n['title'] == 'Rescue')
        self.assertIn(new_char, copied['refs'])
        self.assertEqual(len(snap['assets']), 2)
        self.assertTrue(all(x['id'] not in (self.asset, own['saved'][0]['id']) for x in snap['assets']))
        self.assertEqual(next(x for x in snap['assets'] if x['filename'] == 'notes.txt')['status'], 'reference')
        _, restored_origin = self.call('GET', f'/api/notebooks/{new_nb}/journal')
        self.assertEqual(restored_origin['snapshot']['body'], origin_before['body'])
        self.assertEqual([x['filename'] for x in restored_origin['snapshot']['assets']], ['notes.txt'])
        self.assertEqual(restored_origin['messages'], [])
        _, restored_if = self.call('GET', f'/api/notebooks/{new_nb}/journal?worldline_id={new_if}')
        self.assertEqual([m['content'] for m in restored_if['messages']], ['IF chat', 'IF reply'])
        self.assertEqual(self.origin_snapshot(), origin_before)

    def test_version_one_archive_still_restores_as_origin(self):
        blob = self.export()
        source = zipfile.ZipFile(io.BytesIO(blob))
        manifest = json.loads(source.read('manifest.json'))
        manifest['version'] = 1
        for key in ('worldlines', 'if_snapshots'):
            manifest.pop(key, None)
        out = io.BytesIO()
        with zipfile.ZipFile(out, 'w') as target:
            target.writestr('manifest.json', json.dumps(manifest))
            for name in source.namelist():
                if name != 'manifest.json':
                    target.writestr(name, source.read(name))
        source.close()
        status, restored = self.restore(out.getvalue())
        self.assertEqual(status, 200, restored)
        lines = self.call('GET', f'/api/notebooks/{restored["notebook_id"]}/worldlines')[1]['worldlines']
        self.assertEqual([w['is_origin'] for w in lines], [1])

    # ── explicit wrong-line requests: refused, no side effect ──
    def test_wrong_line_task_read_and_cancel_are_refused_without_effect(self):
        a, _ = self.create_if()
        entered, release = threading.Event(), threading.Event()
        def delayed(*args, **kwargs):
            entered.set(); release.wait(3)
            return json.dumps({'reply': 'Origin result', 'questions': [], 'changes': []})
        with patch.object(srv, '_OPENAI_KEY', 'test'), patch.object(srv, 'ai_chat', side_effect=delayed):
            _, created = self.call('POST', f'{self.journal}/tasks', {'message': 'Origin review'})
            tid = created['task_id']
            self.assertTrue(entered.wait(2))
            self.assertEqual(self.call('GET', f'{self.journal}/tasks/{tid}?worldline_id={a}')[0], 409)
            self.assertEqual(self.call('POST', f'{self.journal}/tasks/{tid}/cancel', {'worldline_id': a})[0], 409)
            self.assertEqual(self.call('POST', f'{self.journal}/tasks/{tid}/cancel?worldline_id={a}', {})[0], 409)
            status, same = self.call('GET', f'{self.journal}/tasks/{tid}?worldline_id={self.origin}')
            self.assertEqual((status, same['task']['status']), (200, 'running'), 'wrong-line cancel had no effect')
            release.set()
            task = self.poll(tid)
        self.assertEqual(task['status'], 'succeeded', task)
        self.assertEqual(len(self.state()['proposals']), 1)
        self.assertEqual(self.state(a)['tasks'], [])

    def test_wrong_line_image_requests_are_refused_without_effect(self):
        a, _ = self.create_if()
        status, made = self.call('POST', f'{self.journal}/images', {'kind': 'cover', 'b64': base64.b64encode(PNG).decode()})
        self.assertEqual(status, 200, made)
        iid = made['candidate_id']
        for action in ('discard', 'use', 'undo'):
            with self.subTest(action=action):
                self.assertEqual(self.call('POST', f'{self.journal}/images/{iid}/{action}', {'worldline_id': a})[0], 409)
        self.assertEqual(self.raw_get(f'{self.journal}/images/{iid}?worldline_id={a}')[0], 409)
        image = self.state()['images'][0]
        self.assertEqual((image['id'], image['status']), (iid, 'candidate'))
        self.assertIsNone(self.state()['snapshot']['cover_id'])
        self.assertEqual(self.raw_get(f'{self.journal}/images/{iid}'), (200, PNG), 'an image tag without a line still loads')
        self.assertEqual(self.raw_get(f'{self.journal}/images/{iid}?worldline_id={self.origin}'), (200, PNG))
        self.assertEqual(self.call('POST', f'{self.journal}/images/{iid}/discard', {'worldline_id': self.origin})[0], 200)
        self.assertEqual(self.state()['images'][0]['status'], 'discarded')

    def test_wrong_line_proposal_and_batch_actions_are_refused_without_effect(self):
        a, char = self.if_with_story()
        output = {'reply': 'Edit', 'questions': [], 'unresolved': [], 'review': [], 'changes': [
            {'id': 'p', 'op': 'update', 'path': f'characters/{char}/description', 'before': 'Courier', 'after': 'Night courier',
             'reason': 'Request', 'sources': ['request', char], 'depends_on': []}]}
        with patch.object(srv, '_OPENAI_KEY', 'test'), patch.object(srv, 'ai_chat', return_value=json.dumps(output)):
            _, created = self.call('POST', f'{self.journal}/tasks', {'message': 'Develop her', 'worldline_id': a})
            pid = self.poll(created['task_id'])['result']['proposal_id']
        wrong = {'worldline_id': self.origin}
        for action, body in (('reject', {}), ('edit', {'changes': [{'id': 'p', 'after': 'Hijacked'}]}),
                             ('apply', {'selected': ['p']}), ('answers', {'answers': [], 'note': 'x'}),
                             ('issue', {'kind': 'unresolved', 'index': 0, 'action': 'defer'})):
            with self.subTest(action=action):
                self.assertEqual(self.call('POST', f'{self.journal}/proposals/{pid}/{action}', {**body, **wrong})[0], 409)
        proposal = self.state(a)['proposals'][0]
        self.assertEqual(proposal['status'], 'pending')
        self.assertEqual(proposal['data']['changes'][0]['after'], 'Night courier')
        self.assertNotIn('_discussion', proposal['data'])
        self.assertEqual(self.line(a)['characters'][0]['description'], 'Courier')
        status, applied = self.call('POST', f'{self.journal}/proposals/{pid}/apply', {'selected': ['p'], 'worldline_id': a})
        self.assertEqual(status, 200, applied)
        self.assertEqual(self.call('POST', f'{self.journal}/proposals/{pid}/apply', {'selected': ['p'], **wrong})[0], 409,
                         'the early "already applied" reply is also line-checked')
        self.assertEqual(self.call('POST', f'{self.journal}/batches/{applied["batch_id"]}/undo', wrong)[0], 409)
        self.assertEqual(self.line(a)['characters'][0]['description'], 'Night courier')
        self.assertEqual(self.state(a)['batches'][0]['status'], 'applied')
        self.assertEqual(self.call('POST', f'{self.journal}/batches/{applied["batch_id"]}/undo', {'worldline_id': a})[0], 200)
        self.assertEqual(self.line(a)['characters'][0]['description'], 'Courier')
        self.assertEqual(self.call('POST', f'{self.journal}/batches/{applied["batch_id"]}/undo', wrong)[0], 409,
                         'the early "already undone" reply is also line-checked')

    def test_wrong_line_followup_with_existing_request_id_is_refused(self):
        a, _ = self.if_with_story()
        first = {'reply': 'Name?', 'questions': ['Her name?'], 'changes': []}
        with patch.object(srv, '_OPENAI_KEY', 'test'), patch.object(srv, 'ai_chat', return_value=json.dumps(first)):
            _, created = self.call('POST', f'{self.journal}/tasks', {'message': 'Develop', 'worldline_id': a})
            pid = self.poll(created['task_id'])['result']['proposal_id']
        self.call('POST', f'{self.journal}/proposals/{pid}/answers', {'answers': ['Lin'], 'note': '', 'worldline_id': a})
        rid = core.ident()
        with patch.object(srv, '_OPENAI_KEY', 'test'), patch.object(srv, 'ai_chat', return_value=json.dumps({'reply': 'ok', 'changes': []})) as provider:
            _, created = self.call('POST', f'{self.journal}/tasks', {'proposal_id': pid, 'request_id': rid, 'worldline_id': a})
            self.poll(created['task_id'])
            calls = provider.call_count
            status, _ = self.call('POST', f'{self.journal}/tasks', {'proposal_id': pid, 'request_id': rid, 'worldline_id': self.origin})
            self.assertEqual(status, 409)
            self.assertEqual(provider.call_count, calls)

    # ── restore keeps drafts, positions and their references ──
    def test_restore_keeps_drafts_positions_and_remaps_their_references(self):
        node = self.state()['snapshot']['nodes'][0]['id']
        self.call('POST', self.journal, {'draft': {'message': 'Origin plan', 'target_character_id': self.cid, 'node_id': node, 'scope': 'node', 'write_node_only': True},
                                         'position': {'panel': 'synopsis', 'scroll': 40}})
        a, _ = self.create_if('change_decision', inherit_node_ids=[node], name='Branch A')
        la = self.line(a)
        if_char, if_node = la['characters'][0]['id'], la['snapshot']['nodes'][0]['id']
        self.call('POST', self.journal, {'worldline_id': a, 'draft': {'message': 'Unsaved IF plan', 'target_character_id': if_char, 'node_id': if_node, 'scope': 'node'},
                                         'position': {'panel': 'body', 'scroll': 123}})
        b, _ = self.create_if(name='Branch B')
        self.call('POST', self.journal, {'worldline_id': b, 'draft': {'message': 'Dangling', 'node_id': 'n-gone', 'scope': 'node', 'write_node_only': True}})
        status, restored = self.restore(self.export())
        self.assertEqual(status, 200, restored)
        new_nb = restored['notebook_id']
        lines = self.call('GET', f'/api/notebooks/{new_nb}/worldlines')[1]['worldlines']
        by_name = {w['name']: w['id'] for w in lines if not w['is_origin']}
        self.assertEqual(sorted(by_name), ['Branch A', 'Branch B'])
        new_a, new_b = by_name['Branch A'], by_name['Branch B']
        self.assertNotIn(new_a, (a, b))
        _, origin_state = self.call('GET', f'/api/notebooks/{new_nb}/journal')
        restored_char = origin_state['snapshot']['characters'][0]['id']
        restored_node = origin_state['snapshot']['nodes'][0]['id']
        self.assertEqual(origin_state['draft'], {'message': 'Origin plan', 'target_character_id': restored_char, 'node_id': restored_node,
                                                 'scope': 'node', 'write_node_only': True})
        self.assertEqual(origin_state['position'], {'panel': 'synopsis', 'scroll': 40})
        self.assertNotEqual(restored_char, self.cid)
        _, if_state = self.call('GET', f'/api/notebooks/{new_nb}/journal?worldline_id={new_a}')
        self.assertEqual(if_state['draft']['message'], 'Unsaved IF plan')
        self.assertEqual(if_state['draft']['target_character_id'], if_state['snapshot']['characters'][0]['id'])
        self.assertEqual(if_state['draft']['node_id'], if_state['snapshot']['nodes'][0]['id'])
        self.assertNotIn(if_state['draft']['target_character_id'], (if_char, restored_char))
        self.assertEqual(if_state['position'], {'panel': 'body', 'scroll': 123})
        _, b_state = self.call('GET', f'/api/notebooks/{new_nb}/journal?worldline_id={new_b}')
        self.assertEqual(b_state['draft'], {'message': 'Dangling', 'node_id': None, 'scope': 'all', 'write_node_only': False})
        self.assertEqual(b_state['position'], {})
        # The source notebook is unchanged by export and restore.
        self.assertEqual(self.state(a)['draft']['node_id'], if_node)

    def test_restore_rejects_a_malformed_archived_position_without_creating_a_notebook(self):
        self.call('POST', self.journal, {'position': {'panel': 'body', 'scroll': 5}})
        source = zipfile.ZipFile(io.BytesIO(self.export()))
        manifest = json.loads(source.read('manifest.json'))
        manifest['tables']['journal_positions'][0]['data'] = json.dumps({'panel': 'elsewhere', 'scroll': -1})
        out = io.BytesIO()
        with zipfile.ZipFile(out, 'w') as target:
            target.writestr('manifest.json', json.dumps(manifest))
            for name in source.namelist():
                if name != 'manifest.json':
                    target.writestr(name, source.read(name))
        source.close()
        before = len(self.call('GET', '/api/notebooks')[1]['notebooks'])
        status, _ = self.restore(out.getvalue())
        self.assertEqual(status, 400)
        self.assertEqual(len(self.call('GET', '/api/notebooks')[1]['notebooks']), before)

    # ── file downloads that name a line are checked against that line ──
    def test_download_with_an_explicit_worldline_is_checked_against_that_line(self):
        a, _ = self.create_if(inherit_asset_ids=[self.asset])
        b, _ = self.create_if()
        _, own = self.multipart(f'/api/notebooks/{self.nb}/imports', 'own.txt', b'if only', 'text/plain', {'worldline_id': a})
        own = own['saved'][0]['id']
        def url(fid, wl=None):
            return f'/api/imports/{fid}/download' + (f'?worldline_id={wl}' if wl else '')
        self.assertEqual(self.raw_get(url(self.asset)), (200, b'origin notes'), 'older links that name no line still work')
        for wl in (self.origin, 'origin', a):
            with self.subTest(line=wl):
                self.assertEqual(self.raw_get(url(self.asset, wl)), (200, b'origin notes'))
        self.assertEqual(self.raw_get(url(self.asset, b))[0], 409, 'this IF never inherited the file')
        self.assertEqual(self.raw_get(url(own, a)), (200, b'if only'))
        for wl in (self.origin, 'origin', b):
            with self.subTest(line=wl):
                self.assertEqual(self.raw_get(url(own, wl))[0], 409)
        self.assertEqual(self.raw_get(url(self.asset, self.other_notebook_line()))[0], 403)
        self.assertEqual(self.raw_get(url(self.asset, 'x' * 100))[0], 400)
        self.assertEqual(self.raw_get(url(self.asset), self.other)[0], 404)
        self.assertEqual(self.raw_get(url(self.asset, self.origin), self.other)[0], 404)

    # ── cross-IF comparison and borrowing ──
    def borrow_setup(self):
        """Branch A: Lin Che as a courier, a new Guide (with portrait), a metro rule and a scene linking all three."""
        a, _ = self.create_if('change_decision', name='Branch A')
        la = self.line(a)
        a_char, spell = la['characters'][0]['id'], la['worlds'][0]['id']
        guide, metro = 'wc' + secrets.token_hex(8), 'ww' + secrets.token_hex(8)
        status, _ = self.call('POST', f'/api/notebooks/{self.nb}/worldlines/{a}', {
            'body': 'IF-STORY: they meet at the metro.',
            'characters': [{'id': a_char, 'name': 'Lin Che', 'description': 'Courier'},
                           {'id': guide, 'name': 'Guide', 'description': 'Knows the tunnels'}],
            'worlds': [{'id': spell, 'name': 'Spell cost', 'description': 'Memory is the price'},
                       {'id': metro, 'name': 'Metro curfew', 'description': 'Trains stop at midnight'}]})
        self.assertEqual(status, 200)
        self.assertEqual(self.multipart(f'/api/notebooks/{self.nb}/worldlines/{a}/portrait/{guide}', 'g.png', PNG, 'image/png')[0], 200)
        self.assertEqual(self.call('POST', self.journal, {'worldline_id': a, 'node': {
            'title': 'Last train', 'text': 'She runs', 'stage': 'Reunion', 'refs': [a_char, metro, guide]}})[0], 200)
        return a, a_char, guide, metro

    def compare(self, source, target, cookie=None):
        status, result = self.call('GET', f'{self.compare_path}?source_worldline_id={source}&target_worldline_id={target}', cookie=cookie)
        self.assertEqual(status, 200, result)
        return result['comparison']

    def test_compare_reads_two_chosen_lines_and_changes_nothing(self):
        a, _ = self.create_if('change_decision', name='Branch A')
        a_char = self.line(a)['characters'][0]['id']
        self.call('POST', f'/api/notebooks/{self.nb}/worldlines/{a}', {
            'body': 'IF-STORY', 'characters': [{'id': a_char, 'name': 'Lin Che', 'description': 'Courier'}]})
        self.call('POST', self.journal, {'worldline_id': a, 'node': {'title': 'Station', 'text': 'Metro', 'refs': [a_char]}})
        b, _ = self.create_if('change_decision', name='Branch B')
        before = (self.origin_snapshot(), self.line(a)['snapshot'], self.line(b)['snapshot'])
        result = self.compare(a, self.origin)
        self.assertEqual((result['source']['id'], result['target']['id']), (a, self.origin))
        char = result['modules']['characters'][0]
        self.assertEqual((char['status'], char['match'], char['differing_fields']), ('different', 'history', ['description']))
        self.assertEqual((char['source']['id'], char['target']['id']), (a_char, self.cid))
        self.assertEqual((char['source']['fields']['description'], char['target']['fields']['description']), ('Courier', 'Blue eyes'))
        self.assertTrue(char['borrowable'])
        self.assertEqual([w['status'] for w in result['modules']['worlds']], ['same'])
        nodes = {n['status']: (n['source'] or n['target'])['title'] for n in result['modules']['nodes']}
        self.assertEqual(nodes, {'only_in_source': 'Station', 'only_in_target': 'Rescue'})
        self.assertEqual([x['status'] for x in result['modules']['assets']], ['only_in_target'])
        self.assertFalse(result['modules']['assets'][0]['borrowable'], 'files are compared, not borrowed')
        self.assertEqual((result['text']['body']['status'], result['text']['body']['borrowable']), ('different', True))
        self.assertEqual((result['text']['synopsis']['status'], result['text']['synopsis']['borrowable']), ('different', False),
                         'an empty source text is not offered as a replacement')
        self.assertTrue(any('not errors' in note for note in result['notes']))
        # Sibling IFs match through the record they both inherited.
        self.assertEqual(self.compare(a, b)['modules']['characters'][0]['match'], 'history')
        self.assertEqual(before, (self.origin_snapshot(), self.line(a)['snapshot'], self.line(b)['snapshot']))
        for wl in (None, a, b):
            state = self.state(wl)
            self.assertEqual((state['proposals'], state['tasks'], state['batches']), ([], [], []))
        for query, expected in ((f'source_worldline_id={a}&target_worldline_id={a}', 400),
                                (f'source_worldline_id={a}', 400),
                                (f'source_worldline_id={a}&target_worldline_id={self.other_notebook_line()}', 403)):
            with self.subTest(query=query):
                self.assertEqual(self.call('GET', f'{self.compare_path}?{query}')[0], expected)
        self.assertEqual(self.call('GET', f'{self.compare_path}?source_worldline_id={a}&target_worldline_id={self.origin}', cookie=self.other)[0], 404)
        self.assertEqual(self.call('POST', self.compare_path, {})[0], 405)

    def test_borrow_prepares_one_target_proposal_and_never_writes_the_source(self):
        a, a_char, guide, metro = self.borrow_setup()
        b, _ = self.create_if('switch_world', name='Branch B')
        b_char = self.line(b)['characters'][0]['id']
        node = next(n for n in self.line(a)['snapshot']['nodes'] if n['title'] == 'Last train')['id']
        result = self.compare(a, b)
        source_before, origin_before, target_before = self.line(a)['snapshot'], self.origin_snapshot(), self.line(b)['snapshot']
        status, borrowed = self.call('POST', self.borrow_path, {
            'source_worldline_id': a, 'target_worldline_id': b,
            'expected_source_version': result['source']['version'], 'expected_target_version': result['target']['version'],
            'items': [{'kind': 'nodes', 'source_id': node}, {'kind': 'characters', 'source_id': a_char}, {'kind': 'worlds', 'source_id': metro}]})
        self.assertEqual(status, 200, borrowed)
        self.assertEqual(borrowed['worldline_id'], b)
        self.assertEqual(self.line(b)['snapshot'], target_before, 'borrowing proposes; it does not write')
        self.assertEqual(self.line(a)['snapshot'], source_before)
        self.assertEqual(self.origin_snapshot(), origin_before)
        self.assertEqual((self.state(a)['proposals'], self.state()['proposals']), ([], []))
        proposal = self.state(b)['proposals'][0]
        self.assertEqual((proposal['id'], proposal['status'], proposal['worldline_id']), (borrowed['proposal_id'], 'pending', b))
        data = proposal['data']
        self.assertEqual((data['_borrow']['source_worldline_id'], data['_borrow']['target_worldline_id']), (a, b))
        self.assertEqual(data['_borrow']['source_version'], result['source']['version'])
        by_op = {c['op']: c for c in data['changes']}
        self.assertEqual(sorted(by_op), ['create_node', 'create_world', 'update'])
        profile, rule, scene = by_op['update'], by_op['create_world'], by_op['create_node']
        self.assertEqual((profile['path'], profile['before'], profile['after']), (f'characters/{b_char}/description', 'Blue eyes', 'Courier'))
        self.assertEqual(profile['borrowed_from'], {'worldline_id': a, 'kind': 'characters', 'id': a_char, 'field': 'description'})
        self.assertEqual(rule['after'], {'name': 'Metro curfew', 'description': 'Trains stop at midnight'})
        rule_id = rule['path'].split('/')[1]
        self.assertEqual(sorted(scene['after']['refs']), sorted([b_char, rule_id]), 'links point at the target line, never at source IDs')
        self.assertEqual(sorted(scene['depends_on']), sorted([rule['id'], profile['id']]))
        self.assertTrue(any('Guide' in note for note in data['unresolved']), data['unresolved'])
        apply = f'{self.journal}/proposals/{proposal["id"]}/apply'
        every = [c['id'] for c in data['changes']]
        self.assertEqual(self.call('POST', apply, {'selected': [scene['id']], 'worldline_id': b})[0], 409, 'dependencies still apply')
        self.assertEqual(self.call('POST', apply, {'selected': every, 'worldline_id': a})[0], 409, 'not approvable from the source line')
        status, applied = self.call('POST', apply, {'selected': every, 'worldline_id': b})
        self.assertEqual(status, 200, applied)
        snap = self.line(b)['snapshot']
        self.assertEqual(snap['characters'][0]['description'], 'Courier')
        self.assertEqual([w['name'] for w in snap['worlds']], ['Metro curfew'])
        created = next(n for n in snap['nodes'] if n['title'] == 'Last train')
        self.assertEqual(sorted(created['refs']), sorted([b_char, snap['worlds'][0]['id']]))
        self.assertEqual(self.line(a)['snapshot'], source_before)
        self.assertEqual(self.origin_snapshot(), origin_before)
        self.assertEqual(self.call('POST', f'{self.journal}/batches/{applied["batch_id"]}/undo', {'worldline_id': b})[0], 200)
        self.assertEqual(self.line(b)['snapshot'], target_before)
        self.assertEqual(self.line(a)['snapshot'], source_before)

    def test_borrow_refuses_stale_comparisons_wrong_lines_and_empty_selections(self):
        a, a_char, guide, metro = self.borrow_setup()
        b, _ = self.create_if('switch_world', name='Branch B')
        result = self.compare(a, b)
        other_line = self.other_notebook_line()
        base = {'source_worldline_id': a, 'target_worldline_id': b}
        cases = [({'items': []}, 400),
                 ({'items': [{'kind': 'assets', 'source_id': self.asset}]}, 400),
                 ({'items': [{'kind': 'characters', 'source_id': self.cid}]}, 400),
                 ({'items': [{'kind': 'worlds', 'source_id': metro}, {'kind': 'worlds', 'source_id': metro}]}, 400),
                 ({'items': [{'kind': 'characters', 'source_id': a_char, 'target_id': 'wc-missing'}]}, 400),
                 ({'items': [{'kind': 'characters', 'source_id': a_char, 'fields': ['name']}]}, 400),
                 ({'items': [{'kind': 'synopsis'}]}, 400),
                 ({'target_worldline_id': a, 'items': [{'kind': 'body'}]}, 400),
                 ({'target_worldline_id': None, 'items': [{'kind': 'body'}]}, 400),
                 ({'target_worldline_id': other_line, 'items': [{'kind': 'body'}]}, 403),
                 ({'expected_source_version': 'stale', 'items': [{'kind': 'body'}]}, 409),
                 ({'expected_target_version': 'stale', 'items': [{'kind': 'body'}]}, 409)]
        for body, expected in cases:
            with self.subTest(body=body):
                self.assertEqual(self.call('POST', self.borrow_path, {**base, **body})[0], expected)
        self.assertEqual(self.call('POST', self.borrow_path, {**base, 'items': [{'kind': 'body'}]}, self.other)[0], 404)
        # The source or the target changed after the comparison.
        self.call('POST', f'/api/notebooks/{self.nb}/worldlines/{a}', {'body': 'A moved on'})
        stale = {**base, 'items': [{'kind': 'body'}], 'expected_source_version': result['source']['version'],
                 'expected_target_version': result['target']['version']}
        self.assertEqual(self.call('POST', self.borrow_path, stale)[0], 409)
        fresh = self.compare(a, b)
        self.call('POST', f'/api/notebooks/{self.nb}/worldlines/{b}', {'synopsis': 'B moved on'})
        stale.update(expected_source_version=fresh['source']['version'], expected_target_version=fresh['target']['version'])
        self.assertEqual(self.call('POST', self.borrow_path, stale)[0], 409)
        for wl in (None, a, b):
            self.assertEqual(self.state(wl)['proposals'], [], 'a refused borrow leaves no proposal anywhere')

    def test_borrowed_proposals_follow_target_versions_and_do_not_copy_portraits(self):
        a, a_char, guide, metro = self.borrow_setup()
        b, _ = self.create_if('switch_world', name='Branch B')
        base = {'source_worldline_id': a, 'target_worldline_id': b}
        _, new_char = self.call('POST', self.borrow_path, {**base, 'items': [{'kind': 'characters', 'source_id': guide}]})
        _, story = self.call('POST', self.borrow_path, {**base, 'items': [{'kind': 'body'}]})
        _, profile = self.call('POST', self.borrow_path, {**base, 'items': [{'kind': 'characters', 'source_id': a_char}]})
        self.assertTrue(any('portrait' in note for note in new_char['unresolved']), new_char)
        proposals = {p['id']: p for p in self.state(b)['proposals']}
        self.assertEqual(len(proposals), 3)
        change = proposals[new_char['proposal_id']]['data']['changes'][0]
        self.assertEqual((change['op'], change['after']['name']), ('create_character', 'Guide'))
        source_after_borrow = self.line(a)['snapshot']
        # The source moving on does not alter what the author was shown.
        self.call('POST', f'/api/notebooks/{self.nb}/worldlines/{a}', {'body': 'Rewritten later in A'})
        def apply(result):
            return self.call('POST', f'{self.journal}/proposals/{result["proposal_id"]}/apply', {'selected': ['borrow-1'], 'worldline_id': b})
        self.assertEqual(apply(story)[0], 200)
        self.assertEqual(self.line(b)['snapshot']['body'], 'IF-STORY: they meet at the metro.')
        # The target changed (story applied), so the older profile proposal is now expired.
        self.assertEqual(apply(profile)[0], 409)
        self.assertEqual(self.line(b)['characters'][0]['description'], 'Blue eyes')
        self.assertEqual(apply(new_char)[0], 200)
        added = next(c for c in self.line(b)['characters'] if c['name'] == 'Guide')
        self.assertFalse(added['has_portrait'])
        self.assertEqual(self.raw_get(f'/api/notebooks/{self.nb}/worldlines/{b}/portrait/{added["id"]}')[0], 404)
        self.assertEqual(self.raw_get(f'/api/notebooks/{self.nb}/worldlines/{a}/portrait/{guide}'), (200, PNG))
        source_now = self.line(a)['snapshot']
        self.assertEqual(source_now['characters'], source_after_borrow['characters'])
        self.assertEqual(source_now['body'], 'Rewritten later in A')

    def test_text_export_is_per_line(self):
        a, _ = self.if_with_story()
        _, text = self.raw_get(f'{self.journal}/text?worldline_id={a}')
        self.assertIn(b'IF-STORY', text)
        self.assertNotIn(b'ORIGIN-STORY', text)
        _, text = self.raw_get(f'{self.journal}/text')
        self.assertIn(b'ORIGIN-STORY', text)


if __name__ == '__main__':
    try:
        result = unittest.main(exit=False, verbosity=2)
    finally:
        harness.teardown()
    raise SystemExit(0 if result.result.wasSuccessful() else 1)
