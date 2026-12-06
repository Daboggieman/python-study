# API Solution 06: Flask — the Micro-Framework
# The reference implementation of exercises.py. Run: python3 solution.py
# (needs `pip install flask`)

from flask import Flask, jsonify, request

app = Flask(__name__)
NOTES = {}


@app.post("/notes")
def create_note():
    data = request.get_json()
    if data is None or not isinstance(data, dict) or "title" not in data:
        return jsonify({"error": "title required"}), 400
    note_id = max(NOTES, default=0) + 1
    NOTES[note_id] = {"id": note_id, "title": data["title"]}
    return jsonify(NOTES[note_id]), 201


@app.get("/notes")
def list_notes():
    return jsonify(list(NOTES.values()))


@app.get("/notes/<int:note_id>")
def get_note(note_id):
    if note_id in NOTES:
        return jsonify(NOTES[note_id])
    return jsonify({"error": f"note {note_id} not found"}), 404


@app.delete("/notes/<int:note_id>")
def delete_note(note_id):
    NOTES.pop(note_id, None)                     # idempotent (lesson 05's contract)
    return "", 204


@app.get("/search")
def search():
    q = request.args.get("q", "")
    matches = [n for n in NOTES.values() if q.lower() in n["title"].lower()]
    return jsonify({"q": q, "matches": matches})


@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "no such route"}), 404


@app.errorhandler(405)
def wrong_method(e):
    return jsonify({"error": "method not allowed"}), 405


if __name__ == "__main__":
    client = app.test_client()               # real HTTP, no port

    r = client.post("/notes", json={"title": "hello"})
    print("create ->", r.status_code, r.get_json())          # 201 {'id': 1, 'title': 'hello'}
    r = client.get("/notes/1")
    print("get ->", r.status_code, r.get_json())             # 200 {...}
    r = client.get("/notes/abc")
    print("typed param ->", r.status_code)                   # 404 -- router refused 'abc'
    r = client.get("/notes")
    print("list ->", r.status_code, len(r.get_json()))       # 200 1
    r = client.delete("/notes/999")
    print("delete missing ->", r.status_code, len(r.data))   # 204 0 -- idempotent
    r = client.get("/search?q=hello")
    print("search ->", r.get_json())                         # {'q': 'hello', 'matches': [...]}
    r = client.get("/nope")
    print("404 ->", r.status_code, r.get_json())             # 404 {'error': 'no such route'}
    r = client.post("/search")
    print("405 ->", r.status_code, r.get_json())             # 405 {'error': 'method not allowed'}
