# API Exercise 05: Building APIs — the Bare Server
# Run this script with: python3 exercises.py
#
# Work top to bottom. Each exercise maps to a Part of lecture.md, noted in
# brackets. The __main__ block drives YOUR routes with real requests.
# Unfinished TODOs answer 404-ish, so run it often.

import json
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

NOTES = {}                    # the "database": {id: note-dict}


class NotesAPI(BaseHTTPRequestHandler):
    # --- the response discipline, given [lecture Part 1] ---
    def _send(self, code, payload=None):
        body = b"" if payload is None else json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if body:
            self.wfile.write(body)

    # TODO: do_GET  [Part 1]
    #   GET /notes        -> 200, list(NOTES.values())
    #   GET /notes/<id>   -> 200 item | 404 {"error": ...}
    #     (id parse: int() inside try/except ValueError -> 400)
    #   anything else     -> 404 {"error": "no such route"}
    def do_GET(self):
        pass  # YOUR CODE:

    # TODO: do_POST  [Part 2]
    #   POST /notes: read Content-Length bytes, json.loads, data["title"]
    #   any parse failure -> 400 {"error": f"bad request: {e}"}
#   (catch TypeError too -- a JSON *string* body makes data["title"] a TypeError)
    #   success -> 201 with the created note {"id": ..., "title": ...}
    def do_POST(self):
        pass  # YOUR CODE:

    # TODO: do_DELETE  [Part 4]
    #   DELETE /notes/<id> -> 204 (EMPTY body) whether or not it existed
    #   bad id -> 400; unknown route -> 404
    def do_DELETE(self):
        pass  # YOUR CODE:


def call(method, path, body=None):
    req = urllib.request.Request(f"http://127.0.0.1:8904{path}", method=method,
                                 data=json.dumps(body).encode() if body else None,
                                 headers={"Content-Type": "application/json"} if body else {})
    try:
        with urllib.request.urlopen(req) as r:
            raw = r.read()
            return r.status, (json.loads(raw) if raw else None)
    except urllib.error.HTTPError as e:
        raw = e.read()
        return e.code, (json.loads(raw) if raw else None)
    except (ConnectionError, OSError):        # starter: do_* TODOs send nothing yet
        return "no response (TODO not implemented)", None


if __name__ == "__main__":
    import threading
    import urllib.error

    server = HTTPServer(("127.0.0.1", 8904), NotesAPI)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    # --- the Part 5 predictions, driven live ---
    print("1. create:", call("POST", "/notes", {"title": "hello"}))       # expect: (201, {...})
    print("2. bad json:", call("POST", "/notes", "not json"))             # expect: (400, {...})
    print("3. wrong field:", call("POST", "/notes", {"wrong_field": 1}))  # expect: (400, {...})
    print("4. missing id:", call("GET", "/notes/5"))                      # expect: (404, {...})
    print("5a. delete:", call("DELETE", "/notes/1"))                      # expect: (204, None)
    print("5b. delete again:", call("DELETE", "/notes/1"))                # expect: (204, None)
    print("6. bad id:", call("GET", "/notes/abc"))                        # expect: (400, {...})
    print("7. unknown route:", call("GET", "/elsewhere"))                 # expect: (404, {...})
    server.shutdown()
