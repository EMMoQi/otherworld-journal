"""Offline tests for the real-session boundaries; never contacts a provider."""
from concurrent.futures import ThreadPoolExecutor
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch
import urllib.error

import gemini_transport
from live_session import SessionBudget


class TestLiveSession(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.report = Path(self.tmp.name) / 'usage.json'

    def budget(self, counter=None, generator=None):
        return SessionBudget('secret-test-key', self.report,
                             counter=counter or Mock(return_value=100),
                             generator=generator or Mock(return_value='fictional reply'))

    def read(self):
        return json.loads(self.report.read_text(encoding='utf-8'))

    def test_startup_sends_nothing_and_missing_usage_is_unknown(self):
        budget = self.budget()
        budget.counter.assert_not_called()
        budget.generator.assert_not_called()
        self.assertIsNone(self.read()['reported_usage_totals'])
        budget('private draft', 'private request')
        self.assertIsNone(self.read()['reported_usage_totals'])
        self.assertFalse(self.read()['all_generation_usage_reported'])
        raw = self.report.read_text()
        for secret in ('secret-test-key', 'private draft', 'private request', 'fictional reply'):
            self.assertNotIn(secret, raw)

    def test_preflight_blocks_large_or_invalid_input_without_generation(self):
        for value in (10001, None, True, -1):
            with self.subTest(value=value):
                budget = self.budget(counter=Mock(return_value=value))
                with self.assertRaises(RuntimeError):
                    budget('source', 'request')
                budget.generator.assert_not_called()
                self.assertEqual(budget.input_reserved, 0)
                self.assertEqual(budget.output_reserved, 0)
                self.assertEqual(self.read()['generation_requests'], 0)

    def test_five_attempt_limit_includes_failed_preflights_and_corrections(self):
        counter = Mock(side_effect=[RuntimeError('secret-test-key private draft'), 100, 100, 100, 100])
        generator = Mock(side_effect=[RuntimeError('failure'), 'ok', 'ok', 'ok'])
        budget = self.budget(counter, generator)
        for _ in range(5):
            try:
                budget('source', 'request', structured=True)
            except RuntimeError:
                pass
        with self.assertRaisesRegex(RuntimeError, 'five-attempt'):
            budget('source', 'repair', structured=True)
        self.assertEqual(counter.call_count, 5)
        self.assertEqual(generator.call_count, 4)
        self.assertEqual(len(self.read()['attempts']), 5)
        self.assertNotIn('secret-test-key', self.report.read_text())

    def test_output_reservations_include_failed_generations_and_are_capped(self):
        budget = self.budget(generator=Mock(side_effect=[RuntimeError('failed'), 'ok', 'ok', 'ok', 'ok']))
        for _ in range(5):
            try:
                budget('source', 'request', structured=True, max_tokens=9000)
            except RuntimeError:
                pass
        caps = [call.kwargs['max_tokens'] for call in budget.generator.call_args_list]
        self.assertEqual(caps, [3600, 3600, 3600, 3600, 600])
        self.assertEqual(sum(caps), 15000)
        self.assertEqual(self.read()['generation_requests'], 5)
        self.assertEqual(self.read()['attempts'][0]['status'], 'generation_failed')

    def test_usage_is_numeric_filtered_and_recorded_even_when_reply_is_unusable(self):
        def generate(*args, usage_callback, **kwargs):
            usage_callback({'promptTokenCount': 100, 'totalTokenCount': 150,
                            'candidatesTokenCount': 50, 'key': 'secret-test-key',
                            'thoughtsTokenCount': True, 'cachedContentTokenCount': -1})
            raise RuntimeError('incomplete reply')
        budget = self.budget(generator=generate)
        with self.assertRaises(RuntimeError):
            budget('source', 'request')
        self.assertEqual(self.read()['reported_usage_totals'],
                         {'promptTokenCount': 100, 'totalTokenCount': 150, 'candidatesTokenCount': 50})
        self.assertEqual(self.read()['reserved_output_ceiling_not_actual_usage'], 600)
        self.assertNotIn('secret-test-key', self.report.read_text())

    def test_parallel_routes_cannot_bypass_shared_budget(self):
        budget = self.budget(counter=Mock(return_value=10000))
        def request(_):
            try:
                return budget('source', 'request')
            except RuntimeError:
                return 'blocked'
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(request, range(12)))
        self.assertEqual(results.count('blocked'), 7)
        self.assertEqual(budget.generator.call_count, 5)
        self.assertEqual(budget.input_reserved, 50000)
        self.assertEqual(budget.output_reserved, 3000)

    def test_token_preflight_counts_same_input_and_keeps_key_in_header(self):
        response = io.BytesIO(b'{"totalTokens":123}')
        with patch.object(gemini_transport.urllib.request, 'urlopen', return_value=response) as call:
            count = gemini_transport.count_tokens('test-model', 'secret-test-key', 'system', 'request',
                history=[{'role': 'assistant', 'content': 'earlier'}], structured=True, max_tokens=3600)
        self.assertEqual(count, 123)
        req = call.call_args.args[0]
        self.assertTrue(req.full_url.endswith(':countTokens'))
        self.assertNotIn('secret-test-key', req.full_url)
        self.assertEqual(req.get_header('X-goog-api-key'), 'secret-test-key')
        payload = json.loads(req.data)['generateContentRequest']
        self.assertEqual(payload.pop('model'), 'models/test-model')
        self.assertEqual(payload, gemini_transport._payload('test-model', 'secret-test-key', 'system', 'request',
            [{'role': 'assistant', 'content': 'earlier'}], 3600, True))

    def test_token_preflight_failure_is_safe_and_has_no_retry(self):
        error = urllib.error.HTTPError('https://example.invalid', 429, 'secret-test-key', {}, io.BytesIO(b'private draft'))
        with patch.object(gemini_transport.urllib.request, 'urlopen', side_effect=error) as call:
            with self.assertRaisesRegex(RuntimeError, 'HTTP 429') as caught:
                gemini_transport.count_tokens('test-model', 'secret-test-key', 'source', 'request')
        self.assertEqual(call.call_count, 1)
        self.assertTrue(error.closed)
        self.assertNotIn('secret-test-key', str(caught.exception))
        self.assertNotIn('private draft', str(caught.exception))

    def test_transport_reports_usage_before_rejecting_incomplete_reply(self):
        response = {'usageMetadata': {'promptTokenCount': 80, 'candidatesTokenCount': 600,
                    'totalTokenCount': 680, 'extra': 'private draft'},
                    'candidates': [{'finishReason': 'MAX_TOKENS'}]}
        observer = Mock()
        with patch.object(gemini_transport.urllib.request, 'urlopen',
                          return_value=io.BytesIO(json.dumps(response).encode())):
            with self.assertRaisesRegex(RuntimeError, 'no complete usable reply'):
                gemini_transport.chat('test-model', 'secret-test-key', 'source', 'request', usage_callback=observer)
        observer.assert_called_once_with({'promptTokenCount': 80, 'candidatesTokenCount': 600, 'totalTokenCount': 680})


if __name__ == '__main__':
    unittest.main()
