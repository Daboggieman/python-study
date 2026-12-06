# API Exercise 06: Flask — the Micro-Framework
# Run this script with: python3 exercises.py
#
# SETUP-AWARE: if flask is not installed, this prints the install line
# and exits cleanly. Everything runs through the test client -- no port.

import sys


def flask_available():
    try:
        import flask  # noqa: F401
        return True
    except ImportError:
        return False


if not flask_available():
    print("flask is not installed.")
    print("  pip install flask")
    print("Then run this script again. (lecture.md Part 1)")
    sys.exit(0)

from flask import Flask, jsonify, request  # noqa: E402

app = Flask(__name__)
NOTES = {}


# TODO: Exercise 1  [lecture Part 2]
# Rebuild lesson 05's notes API in Flask:
#   POST /notes          -> 201 with the created note | 400 {"error": ...}
#   GET  /notes/<int:id> -> 200 | 404
#   GET  /notes          -> 200, the list
#   DELETE /notes/<int:id> -> 204 with an EMPTY body (return "", 204)
#
# YOUR CODE:


# TODO: Exercise 2  [lecture Part 2]
# The /search route: GET /search?q=... -> 200 {"q": q, "matches": [...]}
# using request.args.get.
#
# YOUR CODE:


# TODO: Exercise 3  [lecture Part 3]
# Centralize the envelope: @app.errorhandler for 404 and 405, both
# returning {"error": ...}. (Your Part-4 checks will confirm.)
#
# YOUR CODE:


if __name__ == "__main__":
    client = app.test_client()

    def show(label, r):
        """Prints a check result; missing routes (TODOs not done yet) print 404/None."""
        body = r.get_json()
        print(f"{label} ->", r.status_code, body if body is not None else f"({len(r.data)} bytes)")

    # --- Exercise 1 checks [Part 2] ---
    show("create", client.post("/notes", json={"title": "hello"}))       # expect: 201 {'id': 1, ...}
    show("get", client.get("/notes/1"))                                  # expect: 200 {...}
    show("typed param", client.get("/notes/abc"))                        # expect: 404 (router refused 'abc')
    show("list", client.get("/notes"))                                   # expect: 200 [{'id': 1, ...}]
    show("delete missing", client.delete("/notes/999"))                  # expect: 204 (0 bytes) (idempotent)

    # --- Exercise 2 checks [Part 2] ---
    show("search", client.get("/search?q=hello"))                        # expect: {'q': 'hello', 'matches': [...]}

    # --- Exercise 3 checks [Part 3] ---
    show("404", client.get("/nope"))                                     # expect: 404 {'error': 'no such route'}
    show("405", client.post("/search"))                                  # expect: 405 {'error': 'method not allowed'}
