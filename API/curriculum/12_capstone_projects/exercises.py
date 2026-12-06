# API Capstone A: Notes API + Client (starter)
# Run this script with: python3 exercises.py
#
# The server scaffold and the client driver are DONE. The five route
# methods are TODOs mapped to lessons. Build yours; solution.py is the
# complete reference (server + client scenario).

import json
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

NOTES = {}                    # the "database": {id: note-dict}


class NotesAPI(BaseHTTPRequestHandler):
    # --- the response discipline, given [lesson 05] ---
    def _send(self, code, payload=None):
        body = b"" if payload is None else json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if body:
            self.wfile.write(body)

    # TODO: do_GET  [lesson 05 Part 1]
    #   GET /notes -> 200 list | GET /notes/<id> -> 200 | 404 | bad id -> 400
    #   anything else -> 404 {"error": "no such route"}
    def do_GET(self):
        pass  # YOUR CODE:

    # TODO: do_POST  [lesson 05 Part 2]
    #   POST /notes: read Content-Length bytes; json.loads; data["title"]
    #   catch (JSONDecodeError, KeyError, TypeError) -> 400 envelope
    #   success -> 201 with the created note
    def do_POST(self):
        pass  # YOUR CODE:

    # TODO: do_PUT  [lesson 02 -- idempotent full replace]
    #   PUT /notes/<id>: same parse discipline; replaces title; 200
    #   unknown id -> 404
    def do_PUT(self):
        pass  # YOUR CODE:

    # TODO: do_DELETE  [lesson 05 Part 4]
    #   DELETE /notes/<id> -> 204 (EMPTY), idempotent; bad id -> 400
    def do_DELETE(self):
        pass  # YOUR CODE:


def call(method, path, body=None):
    """The client rhythm [lesson 03]: status first, then the body."""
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
    except (ConnectionError, OSError):        # starter: do_* TODOs send nothing yet
        return "no response (TODO not implemented)", None


if __name__ == "__main__":
    import threading

    server = HTTPServer(("127.0.0.1", 8906), NotesAPI)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    # --- the scenario that proves the contract [lecture Part A] ---
    print("create:", call("POST", "/notes", {"title": "hello"}))          # expect: (201, {...id 1})
    print("read:", call("GET", "/notes/1"))                               # expect: (200, {...})
    print("update:", call("PUT", "/notes/1", {"title": "changed"}))       # expect: (200, {...changed})
    print("list:", call("GET", "/notes"))                                 # expect: (200, [ ... 1 item])
    print("read gone:", call("DELETE", "/notes/1"))                       # expect: (204, None)
    print("read after delete:", call("GET", "/notes/1"))                  # expect: (404, {...})
    print("delete again:", call("DELETE", "/notes/1"))                    # expect: (204, None) idempotent
    print("bad json:", call("POST", "/notes", "not json"))                # expect: (400, {...})
    print("bad id:", call("GET", "/notes/abc"))                           # expect: (400, {...})
    print("unknown route:", call("GET", "/elsewhere"))                    # expect: (404, {...})
    server.shutdown()
