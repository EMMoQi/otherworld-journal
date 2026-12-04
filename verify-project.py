"""Run isolated project checks and write an honest, machine-readable report."""
import argparse
import ast
import hashlib
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT=Path(__file__).resolve().parent


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--browser',action='store_true',help='Also run the real browser fixture (requires Playwright and Chromium).')
    args=parser.parse_args()
    checks=[]
    for file in ROOT.glob('*.py'):
        ast.parse(file.read_text(encoding='utf-8'),filename=file.name)
    checks.append({'name':'python-syntax','status':'passed'})
    commands=[(file,[sys.executable,'-W','error::ResourceWarning',file]) for file in ('test_server.py','test_journal.py','test_worldlines.py','test_ai.py','test_journeys.py','test_live_session.py')]
    node=shutil.which('node')
    if node:
        commands += [('javascript-syntax',[node,'--check','journal-workspace.js']),('frontend',[node,'--test','test_frontend.cjs'])]
        if args.browser:commands.append(('browser',[node,'test_browser.cjs']))
    else:checks.append({'name':'frontend','status':'blocked','reason':'Node.js is not installed'})
    for name,command in commands:
        print('Checking '+name+' ...',flush=True)
        try:
            result=subprocess.run(command,cwd=ROOT,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=240)
            output=result.stdout+'\n'+result.stderr
            count=re.search(r'Ran (\d+) tests?',output) or re.search(r'(?:ℹ|#) tests (\d+)',output)
            item={'name':name,'status':'passed' if result.returncode==0 else 'failed','exit_code':result.returncode}
            if count:item['tests']=int(count[1])
            if result.returncode:item['diagnostic']=output[-16000:]
        except subprocess.TimeoutExpired:
            item={'name':name,'status':'failed','reason':'Timed out after 240 seconds'}
        checks.append(item)
        print(name+': '+item['status'],flush=True)
    if not args.browser:
        browser_report=ROOT/'output'/'browser-validation.json'
        if browser_report.is_file():checks.append({'name':'browser',**json.loads(browser_report.read_text(encoding='utf-8'))})
        else:checks.append({'name':'browser','status':'not_run','reason':'Use --browser where an isolated Chromium process is available'})
    live_report=ROOT/'output'/'live-ai-acceptance.json'
    if live_report.is_file():
        live=json.loads(live_report.read_text(encoding='utf-8'))
        passed=live.get('status')=='succeeded' and bool(live.get('checks')) and all(live['checks'].values())
        replay_file=ROOT/'output'/'live-ai-replay.json'
        replay_passed=False
        if replay_file.is_file() and live.get('status')=='succeeded':
            replay=json.loads(replay_file.read_text(encoding='utf-8'))
            replay_passed=(replay.get('source_sha256')==hashlib.sha256(live_report.read_bytes()).hexdigest()
                           and replay.get('status')=='passed' and bool(replay.get('checks')) and all(replay['checks'].values())
                           and replay.get('additional_provider_calls')==0)
        passed=passed or replay_passed
        checks.append({'name':'real-provider','status':'passed' if passed else live.get('acceptance_status','failed'),
                       'provider_calls':live.get('provider_calls',0),
                       'offline_replay_verified':replay_passed,
                       'reason':live.get('error') if not passed else 'One real response passed the fictional fixture checks, with approval/undo verified offline when replayed. Broad semantic quality still requires review.'})
    else:checks.append({'name':'real-provider','status':'not_run','reason':'Requires verify-live-ai.py with a privately entered key'})
    complex_file=ROOT/'output'/'complex-ai-validation.json'
    if complex_file.is_file():
        complex_report=json.loads(complex_file.read_text(encoding='utf-8'))
        matches=live_report.is_file() and complex_report.get('source_sha256')==hashlib.sha256(live_report.read_bytes()).hexdigest()
        checks.append({'name':'complex-ai-replay','status':complex_report.get('status','failed') if matches else 'stale',
                       'additional_provider_calls':complex_report.get('additional_provider_calls'),
                       'reason':'Captured real reply with offline dependency/conflict checks and a synthetic later-stage continuation; no new live quality claim.'})
    later_file=ROOT/'output'/'live-ai-later-stage.json'
    if later_file.is_file():
        later=json.loads(later_file.read_text(encoding='utf-8'))
        passed=later.get('scenario')=='later-stage' and later.get('status')=='succeeded' and bool(later.get('checks')) and all(later['checks'].values())
        replay_file=ROOT/'output'/'live-ai-later-stage-replay.json'
        replay_verified=False
        if replay_file.is_file():
            replay=json.loads(replay_file.read_text(encoding='utf-8'))
            replay_verified=(replay.get('source_sha256')==hashlib.sha256(later_file.read_bytes()).hexdigest()
                             and replay.get('status')=='passed' and bool(replay.get('checks')) and all(replay['checks'].values())
                             and replay.get('additional_provider_calls')==0)
        checks.append({'name':'real-provider-later-stage','status':'passed' if passed else 'failed','provider_calls':later.get('provider_calls',0),
                       'offline_replay_verified':replay_verified,
                       'reason':'One real three-stage fictional case; broader creative quality remains unverified.'})
    if_file=ROOT/'output'/'live-ai-if.json'
    if if_file.is_file():
        live_if=json.loads(if_file.read_text(encoding='utf-8'))
        passed=(live_if.get('scenario')=='independent-if' and live_if.get('status')=='succeeded'
                and live_if.get('acceptance_status')=='passed' and bool(live_if.get('checks')) and all(live_if['checks'].values()))
        checks.append({'name':'real-provider-if','status':'passed' if passed else 'needs_review',
                       'provider_calls':live_if.get('provider_calls',0),
                       'reason':'One isolated fictional IF case, with target approval/undo and unchanged origin/sibling checks; not a general quality guarantee.'})
    else:
        checks.append({'name':'real-provider-if','status':'not_run','reason':'Run verify-live-ai.py --scenario independent-if with a privately entered key.'})
    report={'checked_at':datetime.now(timezone.utc).isoformat(),'checks':checks,
            'automated_checks_passed':all(c['status']=='passed' for c in checks if c['name'] not in ('browser','real-provider','real-provider-later-stage','real-provider-if')),
            'submission_ready':False,
            'remaining_acceptance':['Final clean-source archive extraction/startup and publication review (recorded separately in PLAN.md)',
                                    'Broader real-provider creative quality beyond the recorded fictional fixtures',
                                    'Visual review and browser workflows beyond the recorded origin and complete IF fixture phases',
                                    'Public repository, demo video and competition submission']}
    destination=ROOT/'output'/'validation.json';destination.parent.mkdir(exist_ok=True)
    destination.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Report: output/validation.json',flush=True)
    if not report['automated_checks_passed'] or any(c['status']=='failed' for c in checks):raise SystemExit(1)


if __name__=='__main__':main()
