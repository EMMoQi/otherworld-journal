"""Start a blank, isolated real-Gemini test workspace with a five-attempt budget."""
import argparse
from datetime import datetime
import getpass
from http.server import ThreadingHTTPServer
from pathlib import Path
import sys
from threading import Thread
import uuid
import warnings
import webbrowser

from live_session import SessionBudget


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--no-browser', action='store_true')
    parser.add_argument('--port', type=int, default=8765)
    args = parser.parse_args()
    if not 0 <= args.port <= 65535:
        parser.error('Port must be between 0 and 65535.')
    if not sys.stdin.isatty():
        parser.error('Private key entry requires your interactive terminal. Double-click start-gemini-test.cmd.')
    print('Real Gemini 3.5 Flash Lite; use your confirmed free-tier project.')
    print('Blank isolated test database. Use fictional material only. Your normal data.db is not opened.')
    print('Up to 5 attempts INCLUDING corrections; up to 5 separate token-count requests.')
    print('Input: <=10K tokens per request. Output ceilings: 600 chat / 3600 proposal, <=15K total.')
    print('Startup sends ZERO model requests. No images and no paid-provider fallback.')
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('error', getpass.GetPassWarning)
            key = getpass.getpass('Gemini API key (hidden, held in this process only): ').strip()
    except (EOFError, KeyboardInterrupt, getpass.GetPassWarning):
        parser.exit(1, 'Private key entry cancelled or unavailable.\n')
    if not key:
        parser.error('No key entered. Nothing was sent.')
    folder = Path(__file__).resolve().parent / 'output' / ('live-session-' + datetime.now().strftime('%Y%m%d-%H%M%S') + '-' + uuid.uuid4().hex[:6])
    folder.mkdir(parents=True)
    import server
    server.DB_PATH = str(folder / 'test.db')
    server._AI_PROVIDER = 'gemini'
    server._OPENAI_KEY = key
    server._TEXT_MODEL = server.gemini_transport.DEFAULT_MODEL
    server._IMAGE_MODEL = ''
    server._AI_VERIFIED = False
    budget = SessionBudget(key, folder / 'usage.json')

    def bounded_chat(*args, **kwargs):
        reply = budget(*args, **kwargs)
        server._AI_VERIFIED = True
        return reply

    server.ai_chat = bounded_chat
    server.init_db()
    try:
        app = ThreadingHTTPServer(('127.0.0.1', args.port), server.Handler)
    except OSError:
        parser.exit(1, 'Cannot open the test port. Close the earlier test server or use --port 0.\n')
    with app:
        url = 'http://127.0.0.1:' + str(app.server_port) + '/'
        print('REAL GEMINI TEST: ' + url, flush=True)
        print('Session files: ' + str(folder), flush=True)
        print('Keep this terminal open. Register a new local account, then create a notebook.')
        print('This is the REAL provider. The old fixed-response visual sandbox is a different server.')
        if not args.no_browser:
            Thread(target=webbrowser.open, args=(url,), daemon=True).start()
        try:
            app.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
