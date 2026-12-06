# API Capstone A: Notes API + Client (reference solution)
# Run this script with: python3 solution.py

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

    def _note_id(self):
        """Parse /notes/<id> -> int | None (None = bad id, the caller answers 400)."""
        try:
            return int(self.path.split("/")[-1])
        except ValueError:
            return None

    def do_GET(self):
        if self.path == "/notes":
            self._send(200, list(NOTES.values()))
        elif self.path.startswith("/notes/"):
            note_id = self._note_id()
            if note_id is None:
                self._send(400, {"error": "note id must be an integer"})
            elif note_id in NOTES:
                self._send(200, NOTES[note_id])
            else:
                self._send(404, {"error": f"note {note_id} not found"})
        else:
            self._send(404, {"error": "no such route"})

    def _read_json(self):
        """Read + parse the body -> (data, None) or (None, error-string)."""
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length)
        try:
            data = json.loads(raw)
            if not isinstance(data, dict) or "title" not in data:
                return None, "body must be a JSON object with a 'title'"
            return data, None
        except (json.JSONDecodeError, TypeError) as e:
            return None, f"bad request: {e}"

    def do_POST(self):
        if self.path != "/notes":
            self._send(404, {"error": "no such route"})
            return
        data, err = self._read_json()
        if err:
            self._send(400, {"error": err})
            return
        note_id = max(NOTES, default=0) + 1
        NOTES[note_id] = {"id": note_id, "title": data["title"]}
        self._send(201, NOTES[note_id])

    def do_PUT(self):
        if not self.path.startswith("/notes/"):
            self._send(404, {"error": "no such route"})
            return
        note_id = self._note_id()
        if note_id is None:
            self._send(400, {"error": "note id must be an integer"})
            return
        data, err = self._read_json()
        if err:
            self._send(400, {"error": err})
            return
        if note_id not in NOTES:
            self._send(404, {"error": f"note {note_id} not found"})
            return
        NOTES[note_id] = {"id": note_id, "title": data["title"]}   # full replace
        self._send(200, NOTES[note_id])

    def do_DELETE(self):
        if self.path.startswith("/notes/"):
            note_id = self._note_id()
            if note_id is None:
                self._send(400, {"error": "note id must be an integer"})
                return
            NOTES.pop(note_id, None)               # idempotent: same state either way
            self._send(204)                        # empty body
        else:
            self._send(404, {"error": "no such route"})


def call(method, path, body=None):
    req = urllib.request.Request(f"http://127.0.0.1:8906{path}", method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json"} if body is not None else {})
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            raw = r.read()
            return r.status, (json.loads(raw) if raw else None)
    except urllib.error.HTTPError as e:
        raw = e.read()
        return e.code, (json.loads(raw) if raw else None)


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8906), NotesAPI)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    print("create:", call("POST", "/notes", {"title": "hello"}))
    # expect: (201, {'id': 1, 'title': 'hello'})
    print("read:", call("GET", "/notes/1"))                        # (200, {...})
    print("update:", call("PUT", "/notes/1", {"title": "changed"}))
    # expect: (200, {'id': 1, 'title': 'changed'})
    print("list:", call("GET", "/notes"))                          # (200, [1 item])
    print("delete:", call("DELETE", "/notes/1"))                   # (204, None)
    print("read after delete:", call("GET", "/notes/1"))
    # expect: (404, {'error': 'note 1 not found'})
    print("delete again:", call("DELETE", "/notes/1"))             # (204, None) -- idempotent
    print("bad json:", call("POST", "/notes", "not json"))
    # expect: (400, {'error': 'bad request: ...'}) -- the JSON-string case
    print("bad id:", call("GET", "/notes/abc"))
    # expect: (400, {'error': 'note id must be an integer'})
    print("unknown route:", call("GET", "/elsewhere"))             # (404, {'error': 'no such route'})

    server.shutdown()
