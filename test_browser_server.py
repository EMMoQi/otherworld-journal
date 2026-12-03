"""Private browser-test fixture. Temporary DB, deterministic inference, loopback only.

This is NOT an application launcher or a live model. Only test_browser.cjs uses it.
"""
import json
import os
import tempfile
import time
from http.server import ThreadingHTTPServer


def main():
    with tempfile.TemporaryDirectory(prefix='journal-browser-') as directory:
        os.environ['NOTEBOOK_DB_PATH'] = os.path.join(directory,'test.db')
        os.environ.pop('OPENAI_API_KEY',None)
        import server
        server.init_db()
        server._OPENAI_KEY = 'local-test-fixture'
        server._TEXT_MODEL = 'Deterministic test fixture (not a live AI)'
        server._IMAGE_MODEL = ''
        server._AI_PROVIDER = 'gemini'
        server.Handler.log_message = lambda *args: None

        def inference(instructions,message,*args,**options):
            # 'LATE-RESULT' marks a reply that arrives after the author has switched lines.
            time.sleep(1.5 if 'LATE-RESULT' in message else .15)
            if not options.get('structured'):
                return 'One unapproved option is that the rescue changes her eye colour. Her earlier blue-eyed portrait can remain historical.'
            start=instructions.index('{"request":')
            payload=json.JSONDecoder().raw_decode(instructions[start:])[0]
            character=next(iter(payload['saved_sources']['characters']),None)
            refs=[character['id']] if character else []
            return json.dumps({'reply':'Keep the earlier blue-eye state. These connected developments await approval.',
                'questions':[], 'unresolved':[], 'review':[{'source':'request','finding':'The author chose to retain her memories.'}],
                'changes':[{'id':'rule','op':'create_world','path':'worlds/new','before':None,
                            'after':{'name':'Rescue cost','description':'The spell changes her left eye to gold. Her memories remain.'},
                            'sources':['request'],'depends_on':[],'reason':'The changed rule makes the rescue consistent.'},
                           {'id':'scene','op':'create_node','path':'nodes/new','before':None,
                            'after':{'title':'After the rescue','text':'She remembers her brother. Her left eye is gold.',
                                     'stage':'After rescue','notes':'Her brother mistakes her silence for memory loss. Earlier blue-eye art stays historical.',
                                     'refs':refs+['rule']},'sources':['request'],'depends_on':['rule'],'reason':'Record a new stage without overwriting the past.'}]})
        server.ai_chat=inference
        with ThreadingHTTPServer(('127.0.0.1',0),server.Handler) as app:
            print('BROWSER_TEST_URL=http://127.0.0.1:'+str(app.server_port),flush=True)
            try:app.serve_forever()
            except KeyboardInterrupt:pass


if __name__=='__main__':main()
