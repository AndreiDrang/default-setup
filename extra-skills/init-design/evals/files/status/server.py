from http.server import BaseHTTPRequestHandler
from pathlib import Path
from string import Template

from store import failed_jobs

PAGE = Template(Path('status.html').read_text())


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        jobs = failed_jobs()
        text = '\n'.join(f'<li><b>Failed:</b> {name}</li>' for name in jobs)
        body = PAGE.substitute(jobs=text or '<li>All jobs finished.</li>')
        self.send_response(200)
        self.end_headers()
        self.wfile.write(body.encode())
