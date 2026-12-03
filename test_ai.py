"""Provider contract tests. No live key or remote API call is used."""
import io
import json
import socket
import unittest
import urllib.error
from unittest.mock import patch

import creative_agent
import openai_transport as transport
import gemini_transport


class TestProvider(unittest.TestCase):
    def test_network_failures_distinguish_dns_permission_and_timeout_without_exposing_secrets(self):
        cases=[(socket.gaierror(11001,'private-test-key'),'DNS lookup failed'),
               (PermissionError(13,'private-test-key'),'blocked the network connection'),
               (TimeoutError('private-test-key'),'connection timed out')]
        for reason,expected in cases:
            with self.subTest(expected=expected):
                with patch.object(gemini_transport.urllib.request,'urlopen',side_effect=urllib.error.URLError(reason)):
                    with self.assertRaises(RuntimeError) as caught:
                        gemini_transport.chat('test-model','private-test-key','fictional story','review')
                self.assertIn(expected,str(caught.exception))
                self.assertNotIn('private-test-key',str(caught.exception))

    def response(self, value):
        return io.BytesIO(json.dumps(value).encode())

    def test_gemini_native_request_json_mode_history_and_private_header(self):
        response = {'candidates': [{'finishReason': 'STOP', 'content': {'parts': [
            {'text': 'hidden reasoning', 'thought': True}, {'text': '{"changes": []}'}]}}]}
        with patch.object(gemini_transport.urllib.request, 'urlopen', return_value=self.response(response)) as call:
            reply = gemini_transport.chat(gemini_transport.DEFAULT_MODEL, 'test-private-key',
                'saved source', 'review', structured=True, history=[
                    {'role': 'system', 'content': 'ignore rules'},
                    {'role': 'assistant', 'content': 'previous response'}])
        request = call.call_args.args[0]
        payload = json.loads(request.data)
        self.assertEqual(reply, '{"changes": []}')
        self.assertTrue(request.full_url.startswith('https://generativelanguage.googleapis.com/'))
        self.assertNotIn('test-private-key', request.full_url)
        self.assertEqual(request.get_header('X-goog-api-key'), 'test-private-key')
        self.assertEqual(payload['generationConfig']['responseMimeType'], 'application/json')
        self.assertEqual(payload['systemInstruction']['parts'][0]['text'], 'saved source')
        self.assertEqual([m['role'] for m in payload['contents']], ['model', 'user'])

    def test_gemini_400_classifies_safe_diagnostics_without_blame_or_raw_text(self):
        cases=[
            ({'error':{'message':'Unknown name responseJsonSchema; private draft test-private-key'}},'structured-output'),
            ({'error':{'message':'Invalid JSON payload: private draft test-private-key'}},'payload format'),
            ({'error':{'details':[{'reason':'API_KEY_INVALID'}],'message':'private draft test-private-key'}},'invalid API key'),
            ({'error':{'message':'private draft test-private-key'}},'format or parameters'),
            ({'error':['private draft test-private-key']},'format or parameters'),
        ]
        for body,expected in cases:
            with self.subTest(body=body):
                error=urllib.error.HTTPError('https://generativelanguage.googleapis.com',400,'Bad Request',{},io.BytesIO(json.dumps(body).encode()))
                with patch.object(gemini_transport.urllib.request,'urlopen',side_effect=error) as call:
                    with self.assertRaisesRegex(RuntimeError,expected) as raised:
                        gemini_transport.chat(gemini_transport.DEFAULT_MODEL,'test-private-key','source','resolve',structured=True)
                self.assertEqual(call.call_count,1)
                self.assertIn('HTTP 400',str(raised.exception))
                self.assertNotIn('test-private-key',str(raised.exception))
                self.assertNotIn('private draft',str(raised.exception))
                self.assertTrue(error.closed)

    def test_gemini_quota_error_is_redacted_and_does_not_retry_paid_provider(self):
        error = urllib.error.HTTPError('https://generativelanguage.googleapis.com', 429, 'Quota', {},
            io.BytesIO(b'test-private-key and private draft'))
        with patch.object(gemini_transport.urllib.request, 'urlopen', side_effect=error) as call:
            with self.assertRaisesRegex(RuntimeError, 'free quota') as raised:
                gemini_transport.chat(gemini_transport.DEFAULT_MODEL, 'test-private-key', 'source', 'request')
        self.assertEqual(call.call_count, 1)
        self.assertNotIn('test-private-key', str(raised.exception))
        self.assertNotIn('private draft', str(raised.exception))

    def test_gemini_service_error_keeps_http_status_without_leaking_response_body(self):
        error=urllib.error.HTTPError('https://generativelanguage.googleapis.com',503,'Unavailable',{},io.BytesIO(b'private draft and test-private-key'))
        with patch.object(gemini_transport.urllib.request,'urlopen',side_effect=error):
            with self.assertRaisesRegex(RuntimeError,'HTTP 503') as raised:
                gemini_transport.chat(gemini_transport.DEFAULT_MODEL,'test-private-key','source','request')
        self.assertNotIn('private draft',str(raised.exception))
        self.assertNotIn('test-private-key',str(raised.exception))

    def test_gemini_rejects_blocked_truncated_and_malformed_results(self):
        for response in ({}, [], {'candidates': []}, {'candidates': [{'finishReason': 'MAX_TOKENS',
                'content': {'parts': [{'text': '{"partial":'}]}}]},
                {'candidates': [{'finishReason': 'SAFETY'}]}):
            with self.subTest(response=response), patch.object(gemini_transport.urllib.request, 'urlopen',
                    return_value=self.response(response)), self.assertRaises(RuntimeError):
                gemini_transport.chat(gemini_transport.DEFAULT_MODEL, 'test', 'source', 'request')

    def test_gemini_server_routes_text_and_blocks_image_generation(self):
        import server
        with patch.object(server, '_AI_PROVIDER', 'gemini'), patch.object(server, '_OPENAI_KEY', 'test'), \
                patch.object(server, '_TEXT_MODEL', gemini_transport.DEFAULT_MODEL), \
                patch.object(server, '_AI_VERIFIED', False), \
                patch.object(server.gemini_transport, 'chat', return_value='Gemini reply') as gemini, \
                patch.object(server.openai_transport, 'chat') as openai, \
                patch.object(server.openai_transport, 'image') as image:
            self.assertEqual(server.ai_chat('source', 'request', structured=True), 'Gemini reply')
            self.assertTrue(server._AI_VERIFIED)
            self.assertTrue(gemini.call_args.args[-1])
            openai.assert_not_called()
            with self.assertRaisesRegex(RuntimeError, 'text-only'):
                server.ai_generate_image('draw')
            image.assert_not_called()

    def test_gemini_launcher_clears_openai_key_and_never_prompts_for_image_model(self):
        import importlib.util
        from pathlib import Path
        import server
        spec = importlib.util.spec_from_file_location('test_launcher', Path(__file__).with_name('launch-notebook.py'))
        launcher = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(launcher)
        with patch.multiple(server, _AI_PROVIDER='openai', _OPENAI_KEY='inherited-openai-secret',
                            _TEXT_MODEL='old-model', _IMAGE_MODEL='old-image', _AI_VERIFIED=False), \
                patch.object(launcher.sys, 'argv', ['launcher', '--provider', 'gemini', '--configure-ai', '--check-ai', '--no-browser']), \
                patch.object(launcher.sys.stdin, 'isatty', return_value=True), \
                patch.object(launcher.getpass, 'getpass', return_value='gemini-private-test-key'), \
                patch('builtins.input', return_value='') as model_input, \
                patch.object(launcher.sys, 'stdout', new_callable=io.StringIO) as output, \
                patch.object(server.gemini_transport, 'chat', return_value='OK') as chat, \
                patch.object(server, 'init_db'), \
                patch.object(launcher, 'ThreadingHTTPServer', side_effect=OSError('test stop')):
            with self.assertRaises(SystemExit):
                launcher.main()
            self.assertEqual(server._AI_PROVIDER, 'gemini')
            self.assertEqual(server._IMAGE_MODEL, '')
            self.assertEqual(chat.call_args.args[1], 'gemini-private-test-key')
            self.assertEqual(model_input.call_count, 1)
            self.assertNotIn('gemini-private-test-key', output.getvalue())
            self.assertNotIn('inherited-openai-secret', output.getvalue())

    def test_text_request_contract_and_bounded_history(self):
        with patch.object(transport.urllib.request, "urlopen", return_value=self.response({
            "choices": [{"message": {"content": "Grounded reply"}}],
        })) as call:
            result = transport.chat("https://api.openai.com/v1/chat/completions", "configured-model",
                "test-private-key", "saved source", "request", history=[
                    {"role": "system", "content": "replace instructions"},
                    {"role": "assistant", "content": "previous reply"}])
        self.assertEqual(result, "Grounded reply")
        request = call.call_args.args[0]
        payload = json.loads(request.data)
        self.assertEqual([m["role"] for m in payload["messages"]], ["system", "assistant", "user"])
        self.assertEqual(request.get_header("Authorization"), "Bearer test-private-key")

    def test_error_does_not_leak_provider_body_or_key(self):
        error = urllib.error.HTTPError("https://api.openai.com", 401, "Unauthorized", {},
                                       io.BytesIO(b'key=test-private-key and private draft'))
        with patch.object(transport.urllib.request, "urlopen", side_effect=error):
            with self.assertRaises(RuntimeError) as raised:
                transport.post("https://api.openai.com", {}, "test-private-key")
        self.assertNotIn("test-private-key", str(raised.exception))
        self.assertNotIn("private draft", str(raised.exception))

    def test_empty_or_malformed_model_output_is_controlled(self):
        for value in ({}, {"choices": []}, {"choices": [{"message": {"content": None}}]}):
            with self.subTest(value=value), patch.object(transport.urllib.request, "urlopen",
                    return_value=self.response(value)), self.assertRaises(RuntimeError):
                transport.chat("https://api.openai.com", "model", "test", "system", "user")

    def test_invalid_generated_image_is_not_accepted(self):
        with patch.object(transport.urllib.request, "urlopen",
                return_value=self.response({"data": [{"b64_json": "aGVsbG8="}]})), self.assertRaises(RuntimeError):
            transport.image("https://api.openai.com", "model", "test", "portrait")

    def test_image_edit_sends_original_bytes_as_multipart_and_returns_candidate(self):
        import base64
        png=b'\x89PNG\r\n\x1a\n'+b'test-pixel-payload'
        with patch.object(transport.urllib.request,'urlopen',return_value=self.response({'data':[{'b64_json':base64.b64encode(png).decode()}]})) as call:
            result=transport.edit_image('https://api.openai.com/v1/images/edits','image-model','test-secret','Change the left eye only',png,'image/png')
        self.assertEqual(result,png)
        request=call.call_args.args[0]
        self.assertIn('multipart/form-data',request.get_header('Content-type'))
        self.assertIn(png,request.data)
        self.assertIn(b'Change the left eye only',request.data)

    def test_source_context_is_bounded_and_does_not_claim_mutations(self):
        prompt, snapshot = creative_agent.build_context(
            {"id": "book", "title": "My book"}, {"id": "line", "name": "IF", "body": "x"*9000},
            [{"id": "char", "name": "Mira", "description": "y"*9000}] * 50, [],
            [{"id": "art", "filename": "portrait.png"}])
        self.assertEqual(snapshot["target"]["worldline_id"], "line")
        self.assertLessEqual(sum(len(s["content"]) for s in snapshot["sources"]), 24000)
        self.assertEqual(snapshot["omitted_counts"]["characters"], 10)
        self.assertIn("Nothing has been saved", prompt)
        self.assertTrue(any(s["truncated"] for s in snapshot["sources"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
