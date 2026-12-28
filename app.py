import json, os, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

CONNECTOR_ID = os.environ.get("GITHUB_CONNECTOR_ID", "FZI56eu205azrCGoQVcMlw")
GATEWAY = f"http://sprite.internal/v1/gateway/github/{CONNECTOR_ID}"

def gh(path):
    req = urllib.request.Request(GATEWAY + path, headers={"Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read().decode())

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            user = gh("/user")
            repos = gh("/user/repos?per_page=8&sort=updated")
            items = "".join(f"<li><a href='{r['html_url']}'>{r['full_name']}</a> - {r.get('description') or 'no description'}</li>" for r in repos)
            body = ("<!doctype html><html><head><title>Hackmas Repo Scout</title></head>"
                "<body style='font-family:sans-serif;max-width:720px;margin:40px auto'>"
                "<h1>Hackmas Repo Scout</h1>"
                f"<p>An agent running on a Fly.io Sprite, using the Sprites GitHub connector (no token in the Sprite) to scout repositories for <b>@{user['login']}</b>.</p>"
                f"<h2>Recently updated repositories</h2><ul>{items}</ul>"
                "<p>Built for Fly.io Hack-mas 2026. Source: <a href='https://github.com/songhengchang88-commits/hackmas-repo-scout'>hackmas-repo-scout</a></p>"
                "</body></html>")
        except Exception as e:
            body = f"<h1>Hackmas Repo Scout</h1><p>Connector call failed: {e}</p>"
        data = body.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", "8080"))), Handler).serve_forever()
