"""Start the local notebook and open it in the default browser."""

import argparse
import getpass
import sys
import warnings
from http.server import ThreadingHTTPServer
from threading import Thread
import webbrowser

import server


def open_browser(url):
    try:
        if webbrowser.open(url):
            return
    except (OSError, webbrowser.Error):
        pass
    print(f"Open this address in your browser: {url}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-browser", action="store_true", help="Start only the server.")
    parser.add_argument("--port", type=int, default=server.PORT, help="Local port (default: 5000).")
    parser.add_argument("--configure-ai", action="store_true", help="Enter an AI key privately for this run only.")
    parser.add_argument("--provider", choices=['openai', 'gemini'], default='openai', help="AI provider for this run.")
    parser.add_argument("--check-ai", action="store_true", help="Make one small real text-model call before starting.")
    args = parser.parse_args()
    if not 0 <= args.port <= 65535:
        parser.error("Port must be between 0 and 65535.")
    if args.provider == 'gemini':
        server._AI_PROVIDER = 'gemini'
        # Never send an inherited OpenAI credential to another provider.
        server._OPENAI_KEY = ''
        server._TEXT_MODEL = server.gemini_transport.DEFAULT_MODEL
        server._IMAGE_MODEL = ''
        if not args.configure_ai:
            parser.error('Gemini requires --configure-ai. Use start-with-gemini.cmd.')
    provider = 'Gemini' if args.provider == 'gemini' else 'OpenAI'
    if args.configure_ai:
        if not sys.stdin.isatty():
            parser.error("Private key entry needs an interactive terminal. Double-click start-with-ai.cmd.")
        print(f"{provider} key stays in this server process only; it is not saved to a file.")
        if args.provider == 'gemini':
            print('Use a FREE-TIER AI Studio project without billing. This app cannot enforce your Google billing settings.')
            print('Free tier has rate limits and may use submitted content to improve Google products.')
            print('Text only: image generation/editing and paid-provider fallback are disabled.')
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error", getpass.GetPassWarning)
                key = getpass.getpass(f"{provider} API key (hidden): ").strip()
        except (EOFError, KeyboardInterrupt, getpass.GetPassWarning):
            parser.exit(1, "Private key entry cancelled or unavailable.\n")
        if not key:
            parser.error("An API key is required when --configure-ai is selected.")
        server._OPENAI_KEY = key
        server._TEXT_MODEL = input(f"Text model [{server._TEXT_MODEL}]: ").strip() or server._TEXT_MODEL
        if args.provider == 'openai':
            server._IMAGE_MODEL = input(f"Image model [{server._IMAGE_MODEL}]: ").strip() or server._IMAGE_MODEL
    if args.check_ai:
        try:
            result = server.ai_chat("Reply only with OK.", "Connection test.")
            if not isinstance(result, str) or not result.strip():
                raise RuntimeError("The model returned an empty reply.")
            print(f"{provider} text connection verified (one small API request).", flush=True)
        except RuntimeError as error:
            parser.exit(1, f"AI check failed: {error}\n")
    try:
        server.init_db()
        app = ThreadingHTTPServer((server.HOST, args.port), server.Handler)
    except OSError as error:
        parser.exit(1, f"Could not start Notebook: {error}\nTry --port 8765 if the default port is busy.\n")

    with app:
        url = f"http://{server.HOST}:{app.server_port}/"
        print(f"Notebook: {url} (keep this window open)", flush=True)
        if not args.no_browser:
            Thread(target=open_browser, args=(url,), daemon=True).start()
        try:
            app.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
