"""Check the built ZIP in a fresh directory, without AI or author data."""
import argparse
import hashlib
import http.cookiejar
import json
import os
from pathlib import Path
import queue
import re
import subprocess
import sys
import tempfile
import threading
import urllib.request
import zipfile
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', default='output/otherworld-journal-local-preview.zip')
    parser.add_argument('--report', default='output/release-validation.json')
    args = parser.parse_args()
    checks = {}
    source = ROOT / args.archive
    with tempfile.TemporaryDirectory(prefix='otherworld-release-') as folder:
        extracted = Path(folder)
        with zipfile.ZipFile(source) as archive:
            for name in archive.namelist():
                target = (extracted / name).resolve()
                if not target.is_relative_to(extracted.resolve()):
                    raise RuntimeError('Unsafe archive path')
            manifest = json.loads(archive.read('release-manifest.json'))
            checks['manifest_hashes'] = all(
                hashlib.sha256(archive.read(name)).hexdigest() == digest
                for name, digest in manifest['files'].items())
            checks['manifest_exact_inventory'] = set(archive.namelist()) == set(manifest['files']) | {'release-manifest.json'}
            checks['private_files_excluded'] = not any(
                name.endswith(('.db', '.db-wal', '.db-shm', '.key'))
                or Path(name).name.startswith('.env')
                or (name.startswith('output/') and name != 'output/validation.json')
                for name in archive.namelist())
            checks['license_and_kiro'] = 'LICENSE' in archive.namelist() and all(
                '.kiro/specs/independent-if/' + name in archive.namelist()
                for name in ('requirements.md', 'design.md', 'tasks.md'))
            # Report only a boolean; never echo a suspected credential.
            credential_pattern = rb'(?:AIza[0-9A-Za-z_-]{35}|sk-(?:proj-)?[A-Za-z0-9_-]{32,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----)'
            checks['credential_pattern_scan'] = not any(
                re.search(credential_pattern, archive.read(name))
                for name in archive.namelist() if name != 'verify-release.py')
            archive.extractall(extracted)
        env = {key: value for key, value in os.environ.items()
               if key not in ('OPENAI_API_KEY', 'GEMINI_API_KEY', 'GOOGLE_API_KEY', 'NOTEBOOK_DB_PATH')}
        env.update(NOTEBOOK_DB_PATH=str(extracted / 'clean-test.db'), PYTHONUTF8='1')
        for run in ('first_start', 'restart'):
            proc = subprocess.Popen([sys.executable, '-u', 'launch-notebook.py', '--no-browser', '--port', '0'],
                                    cwd=extracted, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                    text=True, encoding='utf-8')
            lines = queue.Queue()
            reader = threading.Thread(target=lambda: lines.put(proc.stdout.readline()), daemon=True)
            reader.start()
            try:
                match = re.search(r'http://127\.0\.0\.1:\d+/', lines.get(timeout=15))
                if not match:
                    raise RuntimeError('Launcher did not print a loopback URL')
                base = match[0]
                opener = urllib.request.build_opener(urllib.request.ProxyHandler({}),
                    urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

                def request(path, payload=None):
                    data = json.dumps(payload).encode() if payload is not None else None
                    req = urllib.request.Request(base + path, data=data,
                        headers={'Content-Type': 'application/json'} if data else {})
                    with opener.open(req, timeout=10) as response:
                        return response.read()

                health = json.loads(request('api/health'))
                checks[run + '_health'] = health['ok']
                checks[run + '_html_js'] = b'id="auth-screen"' in request('') and b'boot();' in request('journal-workspace.js')
                auth = 'register' if run == 'first_start' else 'login'
                checks[run + '_auth'] = json.loads(request('api/' + auth, {
                    'username': 'release_reviewer', 'password': 'fictional-release-pass'}))['ok']
                if run == 'first_start':
                    notebook_id = json.loads(request('api/notebooks', {'title': 'Clean release check'}))['id']
                notebooks = json.loads(request('api/notebooks'))['notebooks']
                checks[run + '_saved_notebook'] = any(item['id'] == notebook_id for item in notebooks)
            finally:
                proc.terminate()
                proc.communicate(timeout=10)
                reader.join(timeout=1)
    report = {'checked_at': datetime.now(timezone.utc).isoformat(),
              'archive_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
              'status': 'passed' if all(checks.values()) else 'failed', 'checks': checks,
              'additional_provider_calls': 0, 'author_database_accessed': False,
              'limits': 'HTTP startup/restart check, not new browser or live-model acceptance. Pattern scan is not a guarantee of absence of all private information.',
              'submission_ready': False}
    (ROOT / args.report).write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
