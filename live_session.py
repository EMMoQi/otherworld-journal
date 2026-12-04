"""Bounded, real Gemini sessions for fictional local testing. No startup model call."""
from datetime import datetime, timezone
import json
from pathlib import Path
import threading

import gemini_transport


class SessionBudget:
    """All routes and automatic repair share this one process-wide budget."""
    def __init__(self, key, report_path, *, counter=None, generator=None):
        self.key = key
        self.report_path = Path(report_path)
        self.counter = counter or gemini_transport.count_tokens
        self.generator = generator or gemini_transport.chat
        self.model = gemini_transport.DEFAULT_MODEL
        self.lock = threading.Lock()
        self.attempts = []
        self.output_reserved = 0
        self.input_reserved = 0
        self.write_report()

    def write_report(self):
        generated = [a for a in self.attempts if a.get('generation_sent')]
        totals = {}
        for attempt in generated:
            for name, value in (attempt.get('usage') or {}).items():
                totals[name] = totals.get(name, 0) + value
        report = {'kind': 'bounded-real-gemini-session', 'model': self.model,
                  'updated_at': datetime.now(timezone.utc).isoformat(),
                  'limits': {'attempts': 5, 'input_tokens_per_request': 10000,
                             'input_tokens_total': 50000, 'output_ceiling_total': 15000,
                             'chat_output_ceiling': 600, 'proposal_output_ceiling': 3600},
                  'attempts': self.attempts, 'generation_requests': len(generated),
                  'token_count_requests': len(self.attempts),
                  'reserved_output_ceiling_not_actual_usage': self.output_reserved,
                  'preflight_input_tokens_reserved': self.input_reserved,
                  'reported_usage_totals': totals or None,
                  'all_generation_usage_reported': bool(generated) and all(a.get('usage') for a in generated),
                  'notes': 'Attempts include preflight failures and repairs. Count requests are separate from generation requests. Missing usage is unknown, not zero. No prompt, reply or credential is stored in this report.',
                  'author_database_accessed': False, 'submission_ready': False}
        self.report_path.write_text(json.dumps(report, indent=2), encoding='utf-8')

    def __call__(self, system_prompt, user_message, history=None, max_tokens=1800, structured=False):
        with self.lock:
            if len(self.attempts) >= 5:
                raise RuntimeError('This test session has reached its five-attempt budget, including corrections. Your saved work is unchanged. Review the session report before starting another session.')
            output_cap = min(max_tokens, 3600 if structured else 600, 15000 - self.output_reserved)
            if output_cap <= 0:
                raise RuntimeError('The test session output budget is exhausted. Your saved work is unchanged.')
            attempt = {'number': len(self.attempts) + 1, 'structured': bool(structured),
                       'status': 'counting', 'generation_sent': False, 'usage': None,
                       'output_ceiling_not_actual_usage': output_cap}
            self.attempts.append(attempt)
            self.write_report()
            options = {'history': history, 'max_tokens': output_cap, 'structured': structured}
            try:
                count = self.counter(self.model, self.key, system_prompt, user_message, **options)
                if type(count) is not int or count < 0:
                    raise RuntimeError('Token preflight supplied no valid input count; generation was not sent.')
                attempt['input_tokens_preflight'] = count
                if count > 10000 or self.input_reserved + count > 50000:
                    attempt['status'] = 'input_budget_blocked'
                    raise RuntimeError('The fictional test input exceeds the session token limit. Shorten the reading scope before trying again; generation was not sent.')
                self.input_reserved += count
                self.output_reserved += output_cap
                attempt['generation_sent'] = True
                attempt['status'] = 'generating'
                self.write_report()

                def usage_observer(usage):
                    allowed = ('promptTokenCount', 'candidatesTokenCount', 'totalTokenCount',
                               'thoughtsTokenCount', 'cachedContentTokenCount', 'toolUsePromptTokenCount')
                    attempt['usage'] = {k: usage[k] for k in allowed
                                        if isinstance(usage, dict) and type(usage.get(k)) is int and usage[k] >= 0} or None
                    self.write_report()

                reply = self.generator(self.model, self.key, system_prompt, user_message,
                                       usage_callback=usage_observer, **options)
                attempt['status'] = 'succeeded'
                return reply
            except Exception:
                if attempt['status'] != 'input_budget_blocked':
                    attempt['status'] = 'generation_failed' if attempt['generation_sent'] else 'preflight_failed'
                # Provider diagnostics are deliberately not copied into the report.
                raise
            finally:
                self.write_report()
