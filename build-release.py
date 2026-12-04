"""Build a clean local preview source archive, excluding author data and secrets."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

ROOT=Path(__file__).resolve().parent
FILES=('index.html','journal-workspace.js','server.py','journal_core.py','context_policy.py','creative_agent.py',
       'gemini_transport.py','openai_transport.py','launch-notebook.py','start-notebook.cmd','start-with-ai.cmd','start-with-gemini.cmd',
       'live_session.py','launch-gemini-test.py','start-gemini-test.cmd','test_live_session.py',
       'README.md','QUICKSTART.md','SOFTWARE.md','KIRO_TEMPLATE.md','PLAN.md','LICENSE',
       'test_server.py','test_journal.py','test_worldlines.py','test_journeys.py','test_ai.py','test_frontend.cjs','test-browser.py','test_browser.cjs','test_browser_server.py',
       'verify-project.py','verify-live-ai.py','verify-release.py','build-release.py','package.json','.gitignore')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', default='output/otherworld-journal-local-preview.zip')
    args = parser.parse_args()
    destination = (ROOT / args.output).resolve()
    if not destination.is_relative_to(ROOT / 'output'):
        parser.error('Archive must be inside output/')
    if destination.exists():
        parser.error('Refusing to overwrite an existing archive; choose a new versioned filename')
    paths=[ROOT/name for name in FILES]
    missing=[p.name for p in paths if not p.is_file()]
    if missing:raise SystemExit('Missing release files: '+', '.join(missing))
    paths += [p for p in (ROOT/'.kiro'/'specs').rglob('*')
              if p.is_file() and (p.suffix == '.md' or p.name == '.config.kiro')]
    evidence = ROOT/'.kiro'/'evidence'/'validation-summary.json'
    if evidence.is_file(): paths.append(evidence)
    # Only the measured validation report is shipped; never package a local AI
    # key, the author's database, uploaded originals, or their live AI report.
    report=ROOT/'output'/'validation.json'
    if report.is_file():paths.append(report)
    entries={str(p.relative_to(ROOT)).replace('\\','/'):p.read_bytes() for p in paths}
    manifest={'kind':'local-preview-source','submission_ready':False,
              'files':{name:hashlib.sha256(data).hexdigest() for name,data in sorted(entries.items())},
              'excluded':['author database','private keys','author uploads','live-provider reports','historical build archives'],
              'provenance':'Kiro implemented independent IF, comparison/borrowing, download boundaries and associated specs/tests. Codex implemented local workflow extensions, provider integration and validation tooling. See README.md and PLAN.md; historical Git commits are not reconstructed.'}
    entries['release-manifest.json']=json.dumps(manifest,indent=2).encode('utf-8')
    destination.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(destination,'w',zipfile.ZIP_DEFLATED) as archive:
        for name,data in sorted(entries.items()):archive.writestr(name,data)
    with zipfile.ZipFile(destination) as archive:
        assert archive.testzip() is None
        assert not any(name.endswith(('.db','.db-wal','.db-shm','.env')) for name in archive.namelist())
        for name,expected in manifest['files'].items():assert hashlib.sha256(archive.read(name)).hexdigest()==expected
    print('Built '+str(destination.relative_to(ROOT))+' ('+str(destination.stat().st_size)+' bytes, '+str(len(entries))+' files)')
    print('Clean source preview; remaining acceptance is recorded in PLAN.md and validation.json.')


if __name__=='__main__':main()
