"""Browse a local Evidence Search index using a loopback-only HTTP server."""
import argparse
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
import sqlite3
from urllib.parse import parse_qs, urlencode, urlsplit

from indexer import StaleCitation, cited_passage, search


STYLE = """
:root {color-scheme:light dark;font:17px/1.55 system-ui,sans-serif}
body {max-width:52rem;margin:3rem auto;padding:0 1rem}
h1 {font-size:clamp(2rem,7vw,3.5rem);letter-spacing:-.06em;line-height:1.1}
form {display:flex;gap:.5rem} input,button {font:inherit;padding:.55rem}
input {min-width:0;flex:1} button {cursor:pointer} li {margin:1rem 0}
a {color:LinkText;overflow-wrap:anywhere} pre {white-space:pre-wrap;overflow-wrap:anywhere}
.lines {font: .9rem/1.5 monospace;padding-left:4rem}.lines li {margin:0;white-space:pre-wrap;overflow-wrap:anywhere}
"""


def page(title, body):
    return (f'<!doctype html><html lang="en"><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{escape(title)} · Evidence Search</title><style>{STYLE}</style>'
            f'<main>{body}</main></html>').encode()


def results_page(database, query):
    form = ('<h1>Evidence Search</h1><form action="/" method="get">'
            f'<input aria-label="Search indexed documents" name="q" value="{escape(query)}" '
            'placeholder="Search your documents" maxlength="512"><button>Search</button></form>')
    if not query.strip():
        return form
    hits = search(database, query, limit=10, with_revision=True)
    if not hits:
        return form + "<p>No passages matched. Try a different term.</p>"
    items = []
    for hit in hits:
        link = urlencode({"path": hit["path"], "rev": hit["revision"], "line": hit["first_line"]})
        label = f'{hit["path"]} · lines {hit["first_line"]}–{hit["last_line"]}'
        items.append(f'<li><a href="/passage?{escape(link)}">{escape(label)}</a>'
                     f'<pre>{escape(hit["excerpt"])}</pre></li>')
    return form + "<ol>" + "".join(items) + "</ol>"


def handler(database):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            port = self.server.server_port
            hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
            if port == 80:
                hosts.update({"127.0.0.1", "localhost"})
            if self.headers.get("Host", "").lower() not in hosts:
                self.reply(403, "Unknown host", "<p>Use the local server address.</p>")
                return
            try:
                route = urlsplit(self.path)
                params = parse_qs(route.query, max_num_fields=4, keep_blank_values=True)
                if any(len(values) != 1 for values in params.values()):
                    raise ValueError("Repeated parameter.")
                if route.path == "/":
                    query = params.get("q", [""])[0]
                    if len(query) > 512:
                        raise ValueError("Query exceeds 512 characters.")
                    self.reply(200, "Search", results_page(database, query))
                elif route.path == "/passage":
                    path, revision = params["path"][0], params["rev"][0]
                    line = int(params["line"][0])
                    if not re.fullmatch("[a-f0-9]{64}", revision) or not 1 <= line < 2**63:
                        raise ValueError("Invalid citation.")
                    hit = cited_passage(database, path, revision, line)
                    if hit is None:
                        self.reply(404, "Missing passage", "<p>Passage not found.</p>")
                        return
                    lines = "".join(f"<li>{escape(value)}</li>" for value in hit["body"].split("\n"))
                    self.reply(200, path, f'<a href="/">Search documents</a><h1>{escape(path)}</h1>'
                               f'<p>Lines {line}–{hit["last_line"]}</p>'
                               f'<ol class="lines" start="{line}">{lines}</ol>')
                else:
                    self.reply(404, "Unknown page", "<p>Page not found.</p>")
            except StaleCitation as error:
                self.reply(410, "Expired citation", f'<p>{escape(str(error))}</p><a href="/">Search again</a>')
            except (ValueError, KeyError):
                self.reply(400, "Invalid request", "<p>Check the query or citation parameters.</p>")
            except sqlite3.Error:
                self.reply(503, "Index unavailable", "<p>Check the database path and run the index sync.</p>")

        def reply(self, status, title, body):
            payload = page(title, body)
            self.send_response(status)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Security-Policy",
                             "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(payload)

        def log_request(self, code="-", size="-"):
            # Search terms and document names can be private.
            pass

    return Handler


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path("evidence.db"))
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), handler(args.db)) as server:
        print(f"Open http://127.0.0.1:{server.server_port}/", flush=True)
        server.serve_forever()
