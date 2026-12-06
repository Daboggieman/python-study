# API Solution 05: Building APIs — the Bare Server
# The reference implementation of exercises.py. Run: python3 solution.py

import json
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

NOTES = {}


class NotesAPI(BaseHTTPRequestHandler):
    def _send(self, code, payload=None):
        body = b"" if payload is None else json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if body:
            self.wfile.write(body)

    def do_GET(self):
        if self.path == "/notes":
            self._send(200, list(NOTES.values()))
        elif self.path.startswith("/notes/"):
            try:
                note_id = int(self.path.split("/")[-1])
            except ValueError:
                self._send(400, {"error": "note id must be an integer"})
                return
            if note_id in NOTES:
                self._send(200, NOTES[note_id])
            else:
                self._send(404, {"error": f"note {note_id} not found"})
        else:
            self._send(404, {"error": "no such route"})

    def do_POST(self):
        if self.path != "/notes":
            self._send(404, {"error": "no such route"})
            return
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length)
        try:
            data = json.loads(raw)
            title = data["title"]
        except (json.JSONDecodeError, KeyError, TypeError) as e:
            self._send(400, {"error": f"bad request: {e}"})
            return
        note_id = max(NOTES, default=0) + 1
        NOTES[note_id] = {"id": note_id, "title": title}
        self._send(201, NOTES[note_id])

    def do_DELETE(self):
        if self.path.startswith("/notes/"):
            try:
                note_id = int(self.path.split("/")[-1])
            except ValueError:
                self._send(400, {"error": "note id must be an integer"})
                return
            NOTES.pop(note_id, None)           # idempotent: same state either way
            self._send(204)                    # empty body -- nothing to say back
        else:
            self._send(404, {"error": "no such route"})


def call(method, path, body=None):
    req = urllib.request.Request(f"http://127.0.0.1:8904{path}", method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json"} if body is not None else {})
    try:
        with urllib.request.urlopen(req) as r:
            raw = r.read()
            return r.status, (json.loads(raw) if raw else None)
    except urllib.error.HTTPError as e:
        raw = e.read()
        return e.code, (json.loads(raw) if raw else None)


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8904), NotesAPI)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    print("1. create:", call("POST", "/notes", {"title": "hello"}))
    # expect: (201, {'id': 1, 'title': 'hello'})
    print("2. bad json:", call("POST", "/notes", "not json"))
    # expect: (400, {'error': "bad request: Expecting value..."})
    print("3. wrong field:", call("POST", "/notes", {"wrong_field": 1}))
    # expect: (400, {'error': "bad request: 'title'"})
    print("4. missing id:", call("GET", "/notes/5"))
    # expect: (404, {'error': 'note 5 not found'})
    print("5a. delete:", call("DELETE", "/notes/1"))        # expect: (204, None)
    print("5b. delete again:", call("DELETE", "/notes/1"))  # expect: (204, None) -- idempotent
    print("6. bad id:", call("GET", "/notes/abc"))          # expect: (400, {'error': 'note id must be an integer'})
    print("7. unknown route:", call("GET", "/elsewhere"))   # expect: (404, {'error': 'no such route'})

    server.shutdown()
