"""Run browser acceptance with installed Node/Playwright; npm is not required.

On Windows, reuse the already installed ChatGPT primary runtime when Node is
absent from the user's PATH. No downloads, PATH changes or live AI requests.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import uuid

ROOT=Path(__file__).resolve().parent
RUNTIME_HINT=ROOT/'browser-test-runtime.local.json'


def installed_runtime_roots():
    if os.name!='nt':return []
    # Query the installed vendor package; never guess versioned installation paths.
    command="Get-AppxPackage -Name 'OpenAI.CodexPrimaryRuntime*' | Sort-Object Version -Descending | Select-Object -ExpandProperty InstallLocation"
    try:
        result=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',command],
                              capture_output=True,text=True,timeout=20,
                              creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        return [Path(line.strip()) for line in result.stdout.splitlines() if line.strip() and Path(line.strip()).is_absolute()]
    except (OSError,subprocess.TimeoutExpired):return []


def find_runtime():
    def candidates():
        executable=shutil.which('node')
        if executable:yield Path(executable)
        try:
            hint=Path(json.loads(RUNTIME_HINT.read_text(encoding='utf-8'))['node'])
            if hint.is_absolute() and hint.name.casefold() in ('node','node.exe'):yield hint
        except (OSError,ValueError,KeyError,TypeError):pass
        for root in installed_runtime_roots():yield root/'dependencies'/'node'/'bin'/'node.exe'
    seen=set()
    for node in candidates():
        if node in seen:continue
        seen.add(node)
        if not node.is_file():continue
        env=dict(os.environ)
        paths=[str(ROOT/'node_modules'),str(node.parent.parent/'node_modules')]
        if env.get('NODE_PATH'):paths.append(env['NODE_PATH'])
        env['NODE_PATH']=os.pathsep.join(paths)
        env['PYTHON']=sys.executable
        try:
            result=subprocess.run([str(node),'-e',"require('playwright');console.log('ready')"],
                                  cwd=ROOT,env=env,capture_output=True,text=True,timeout=15,
                                  creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            if result.returncode==0 and result.stdout.strip()=='ready':return node,env
        except (OSError,subprocess.TimeoutExpired):continue
    raise RuntimeError('Could not find an installed Node.js runtime with Playwright. No software was downloaded or system settings changed.')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--probe',action='store_true',help='Check dependencies only; do not start a browser.')
    args=parser.parse_args()
    try:node,env=find_runtime()
    except RuntimeError as error:raise SystemExit(str(error))
    print('Node.js and Playwright: ready (installed dependencies; npm not required).',flush=True)
    # A local hint lets the ordinary terminal reuse the already verified binary
    # even when its PATH and package-query permissions differ from this process.
    RUNTIME_HINT.write_text(json.dumps({'node':str(node)},indent=2),encoding='utf-8')
    if args.probe:return
    print('Starting isolated browser acceptance. No live AI requests or author database access.',flush=True)
    env['BROWSER_TEST_RUN_ID']=uuid.uuid4().hex
    # Windows GUI-hosted runtimes do not reliably inherit PowerShell's handles.
    # Capture pipes explicitly and relay their output through Python's console.
    try:
        result=subprocess.run([str(node),str(ROOT/'test_browser.cjs')],cwd=ROOT,env=env,
                              capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=180,
                              creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    except (OSError,subprocess.TimeoutExpired) as error:
        raise SystemExit('Browser test could not finish: '+str(error))
    for output in (result.stdout,result.stderr):
        if output:print(output.rstrip(),flush=True)
    report_path=ROOT/'output'/'browser-validation.json'
    try:report=json.loads(report_path.read_text(encoding='utf-8'))
    except (OSError,ValueError):report={}
    if report.get('run_id')!=env['BROWSER_TEST_RUN_ID']:
        raise SystemExit(f'FAIL: browser test exited ({result.returncode}) without a report for this run.')
    print('Report: '+str(report_path),flush=True)
    if result.returncode or report.get('status')!='passed':
        raise SystemExit('Browser acceptance '+report.get('status','failed')+': '+report.get('reason','See report.'))
    print('PASS: browser acceptance completed.',flush=True)


if __name__=='__main__':main()
