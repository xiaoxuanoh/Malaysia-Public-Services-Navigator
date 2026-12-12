import argparse
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs

from navigator.conversation import answer, compare_answers, detect_language
from navigator.presentation import render
from navigator.retrieval import LANGUAGES, load_sources
from navigator.semantic import load_semantic


def make_server(port, sources, today=None, semantic=None):
    script = Path(__file__).with_name('conversation.js').read_bytes()

    class NavigatorHandler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            return

        def permitted(self):
            host = f'127.0.0.1:{self.server.server_port}'
            return (self.headers.get('Host') == host
                    and self.headers.get('Origin', f'http://{host}') == f'http://{host}')

        def send_content(self, body, content_type):
            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Referrer-Policy', 'same-origin')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Content-Security-Policy',
                             "default-src 'none'; script-src 'self'; connect-src 'self'; "
                             "style-src 'unsafe-inline'; form-action 'self'; "
                             "base-uri 'none'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if not self.permitted():
                self.send_error(403)
            elif self.path == '/':
                self.send_content(render('en', sources, compare_available=semantic is not None).encode(),
                                  'text/html; charset=utf-8')
            elif self.path == '/conversation.js':
                self.send_content(script, 'text/javascript; charset=utf-8')
            else:
                self.send_error(404)

        def do_POST(self):
            if not self.permitted():
                self.send_error(403)
                return
            if self.path not in ('/', '/answer'):
                self.send_error(404)
                return
            if self.headers.get_content_type() != 'application/x-www-form-urlencoded':
                self.send_error(415)
                return
            try:
                length = int(self.headers.get('Content-Length', 0))
                if not 0 < length <= 8192:
                    self.send_error(400)
                    return
                self.connection.settimeout(5)
                body = self.rfile.read(length).decode()
                fields = parse_qs(body, keep_blank_values=True, max_num_fields=4, errors='strict')
            except (ValueError, TimeoutError):
                self.send_error(400)
                return
            selected = fields.get('language', ['auto'])[0]
            selected = selected if selected in LANGUAGES else 'auto'
            query = fields.get('query', [''])[0]
            language = detect_language(query) if selected == 'auto' else selected
            previous_topic = fields.get('previous_topic', [''])[0] if self.path == '/answer' else ''
            compare = semantic is not None and fields.get('compare') == ['1']
            if compare:
                outcome, topic = compare_answers(sources, query, language, today, semantic.search,
                                                 previous_topic=previous_topic)
            else:
                outcome, topic = answer(sources, query, language, previous_topic, today,
                                        semantic_search=semantic.search if semantic is not None else None)
            if self.path == '/answer':
                outcome = f'<div data-topic="{escape(topic)}">{outcome}</div>'
            else:
                outcome = render(language, sources, outcome, selected,
                                 compare_available=semantic is not None, compare_checked=compare)
            self.send_content(outcome.encode(), 'text/html; charset=utf-8')

    return ThreadingHTTPServer(('127.0.0.1', port), NavigatorHandler)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Run the local Malaysia public services navigator.')
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--semantic', action='store_true', help='Enable local semantic comparison in the app.')
    args = parser.parse_args()
    sources = load_sources()
    try:
        semantic = load_semantic(sources) if args.semantic else None
    except RuntimeError as error:
        parser.exit(1, f'{error}\n')
    with make_server(args.port, sources, semantic=semantic) as server:
        print(f'Open http://127.0.0.1:{server.server_port}/', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
