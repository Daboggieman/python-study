# API 06: Flask — the Micro-Framework

**Prerequisite:** lesson 05 (you built routing/parsing/responding by hand — this lesson automates exactly those three jobs).
**By the end you will be able to:** build the same notes API in a fraction of the code with Flask — decorated routes, typed path params, one-line JSON, and error handlers — and test it all *without a server*, using the test client.

> **Setup first:** `pip install flask`. Everything below runs after that install — and note the trick this lesson uses: Flask's **test client** speaks real HTTP to your app in-process, so every example here is verifiable without opening a port.

---

## Part 0 — What Flask Automates

Lesson 05's NotesAPI had four moving parts, each written by hand:

| Lesson 05 (by hand) | Flask |
|---|---|
| `do_GET` + if/elif chains on `self.path` | `@app.route("/notes/<int:note_id>")` — the decorator routes |
| `int(self.path.split("/")[-1])` + try/except | `<int:note_id>` — the path param is **parsed and typed** for you |
| `Content-Length` + `rfile.read` + `json.loads` | `request.get_json()` — one call, wrong-shape handled |
| `_send()` + headers + lengths | `return dict, 201` — Flask serializes and sets headers |

The framework's promise: same wire (lesson 02 — unchanged), same statuses, same envelope — the *ceremony* is gone. Nothing here is new concepts; it's the same three jobs with the boilerplate removed.

---

## Part 1 — Install, and the Smallest API

```bash
pip install flask
```

```python
from flask import Flask, jsonify

app = Flask(__name__)

@app.get("/ping")
def ping():
    return jsonify({"ok": True})

# --- drive it WITHOUT a server (the test client speaks real HTTP in-process):
client = app.test_client()
r = client.get("/ping")
print(r.status_code, r.get_json())
# 200 {'ok': True}
```

`@app.get("/ping")` is lesson 05's routing decision, written as a decoration on the function that handles it. The test client (`app.test_client()`) returns objects shaped exactly like lesson 03's `requests` responses — `status_code`, `.get_json()`, headers — so everything you learned as a client applies to testing your server.

(For a *real* server you'd run `flask run --debug` or `python your_app.py` with `app.run(debug=True)` — the dev server. The test client is for development and tests; same app object, no port.)

---

## Part 2 — Routes: Path Params and Methods

```python
from flask import Flask, jsonify, request

app = Flask(__name__)
NOTES = {}

@app.post("/notes")
def create_note():
    data = request.get_json()                    # lesson 05's parse job, done
    if data is None or "title" not in data:
        return jsonify({"error": "title required"}), 400
    note_id = max(NOTES, default=0) + 1
    NOTES[note_id] = {"id": note_id, "title": data["title"]}
    return jsonify(NOTES[note_id]), 201

@app.get("/notes/<int:note_id>")                 # <int:...> -- typed path param
def get_note(note_id):
    if note_id in NOTES:
        return jsonify(NOTES[note_id])
    return jsonify({"error": f"note {note_id} not found"}), 404

@app.delete("/notes/<int:note_id>")
def delete_note(note_id):
    NOTES.pop(note_id, None)                     # idempotent (lesson 05's contract)
    return "", 204                               # empty body, literally

@app.get("/search")
def search():
    q = request.args.get("q", "")                # the query string, parsed (lesson 02)
    return jsonify({"q": q, "matches": [n for n in NOTES.values() if q.lower() in n["title"].lower()]})
```

Read each line against lesson 05:

- **`<int:note_id>`** replaces the `int(...)`-with-try/except: a request to `/notes/abc` never reaches the handler — Flask answers `404` itself, because `abc` doesn't match an int. (Lesson 05 made you choose 400-or-500 for that; Flask's answer is 404-not-a-match. Different defensible choice, zero code.)
- **`return dict, 201`** — the tuple `(body, status)` is Flask's idiom: serialize the dict, set the code. `return "", 204` is the empty-body DELETE.
- **`request.args`** is lesson 02's `parse_qs` — query params, already parsed, single values (`.get("q", "")`).

---

## Part 3 — Error Handlers: The Envelope, Centralized

Lesson 05 put `{"error": ...}` in every route by hand. Flask centralizes it:

```python
from flask import Flask, jsonify

app = Flask(__name__)

@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "no such route"}), 404

@app.errorhandler(405)
def wrong_method(e):
    return jsonify({"error": "method not allowed"}), 405

@app.errorhandler(Exception)                     # the catch-all: your crashes, enveloped
def boom(e):
    return jsonify({"error": f"internal: {e}"}), 500

client = app.test_client()
print(client.get("/nope").get_json())            # {'error': 'no such route'}
r = client.post("/search")                       # /search is GET-only: an EXISTING route, wrong method
print(r.status_code, r.get_json())               # 405 {'error': 'method not allowed'}
```

Now every error path — unmatched route, wrong method on an existing route, an exception in a handler — answers the same JSON shape. Lesson 05's "one shape, everywhere" discipline, written once instead of forty times. (In production you'd log the exception and return a *generic* 500 message — never echo internals back; lesson 08's trust section says why.)

One boundary worth knowing: **malformed JSON is intercepted by Flask itself, before your handler runs** — `request.get_json()` on an unparseable body raises, and Flask answers its *own* 400 with an HTML body. Your `errorhandler(Exception)` doesn't shape it. To envelope that case too, add `@app.errorhandler(400)`:

---

## Part 4 — Predict, Then Run

1. ```python
   client = app.test_client()                    # the Part 2 app
   r = client.post("/notes", json={"title": "hello"})
   print(r.status_code, r.get_json())
   ```

2. ```python
   r = client.get("/notes/abc")
   print(r.status_code, r.get_json())
   ```
   *(The typed param refuses `abc` — which code, and whose handler?)*

3. ```python
   r = client.delete("/notes/999")
   print(r.status_code, len(r.data))
   ```
   *(The idempotent DELETE on a missing note — status, and body length?)*

4. ```python
   r = client.get("/search?q=hello")
   print(r.get_json())
   ```
   *(Query param through `request.args` — what shape arrives?)*

5. ```python
   r = client.post("/notes", data="not json", content_type="application/json")
   print(r.status_code, r.content_type, r.get_json())
   ```
   *(Lesson 05's bad-JSON case — but who answers, your handler or Flask? Check `r.content_type`.)*

<details>
<summary>Answers (verify after `pip install flask`)</summary>

1. `201 {'id': 1, 'title': 'hello'}` — the same contract as lesson 05's POST, four lines.
2. `404 {'error': 'no such route'}` — `<int:note_id>` didn't match `abc`, so Flask's router 404s it before any handler runs (the centralized errorhandler shapes the body). Lesson 05 answered this 400; Flask answers 404 — both defensible, the difference is *where* the parse happens (route-time vs handler-time).
3. `204 0` — success, zero-length body. A client calling `.json()` on it gets `JSONDecodeError` — lesson 05's warning, still true.
4. `{'q': 'hello', 'matches': [...]}` — `request.args.get` returns a plain string (single value), not lesson 02's lists — Flask takes the common case and gives you the first value.
5. `400 text/html... None` — **Flask itself answered**, before your handler ran: `request.get_json()` on an unparseable body raises, and the framework turns that into its own 400 (an HTML page, hence `get_json()` → `None`). This is Part 3's boundary — envelope it with `@app.errorhandler(400)` if your clients deserve JSON errors everywhere.

</details>

---

## Part 5 — Cheat Sheet Summary

```python
from flask import Flask, jsonify, request
app = Flask(__name__)

@app.get("/notes")                    # routes: @app.get/post/put/patch/delete
def list_notes():
    return jsonify(NOTES.values())    # dict/list -> JSON, headers set

@app.post("/notes")
def create():
    data = request.get_json()         # parse (or None when body isn't JSON)
    if not data or "title" not in data:
        return jsonify({"error": "title required"}), 400
    return jsonify(created), 201      # (body, status) tuple

@app.get("/notes/<int:note_id>")      # typed path params -- router 404s non-matches
def one(note_id): ...

@app.delete("/notes/<int:note_id>")
def kill(note_id):
    return "", 204                    # empty body

q = request.args.get("q", "")         # query params, parsed

@app.errorhandler(404)                # the envelope, centralized
def nf(e): return jsonify({"error": "no such route"}), 404

client = app.test_client()            # real HTTP, no port -- test your API in-process
r = client.post("/notes", json={"title": "x"})
```

| Idea | One-line version |
|---|---|
| `@app.route` / `@app.get` | lesson 05's router, as decoration |
| `<int:note_id>` | typed path params — non-matches 404 at the router |
| `return dict, code` | serialize + status, in one tuple |
| `request.get_json()` / `request.args` | lesson 05's parse job / lesson 02's query string |
| `@app.errorhandler` | the error envelope, written once |
| **`app.test_client()`** | your API, tested in-process with requests-shaped responses |
| Same wire | lesson 02 unchanged — only the ceremony shrank |

---

## Self-Check

- [ ] Map the four lesson-05 hand-written parts to their Flask equivalents.
- [ ] What does `<int:note_id>` do to a request for `/notes/abc`, and where does the 404 come from?
- [ ] What does `return "", 204` produce on the wire?
- [ ] Why centralize the envelope in `@app.errorhandler` instead of per-route?
- [ ] What is the test client, and which lesson's response shape does it mimic?

---

## 📚 Resources

- **Docs:** [Flask — quickstart](https://flask.palletsprojects.com/en/stable/quickstart/) — routing, JSON, errors: this lesson officially
- **Docs:** [Flask — testing](https://flask.palletsprojects.com/en/stable/testing/) — the test client, in full
- **YouTube:** [Corey Schafer — Flask series](https://www.youtube.com/watch?v=MwZwr5Tvylw) — the classic introduction, lesson by lesson
- **Article:** [Real Python — Flask by example](https://realpython.com/tutorials/flask/)

---

## 🧠 Try It Yourself

Open `exercises.py` — setup-aware; the app and test client are wired, the routes are TODOs:

1. Rebuild lesson 05's notes API in Flask (Part 2) — compare line counts.
2. Drive all five Part-4 predictions through the test client.
3. Add the `/search` route and test it with `request.args` (Part 2).
4. Centralize 404/405/500 with errorhandlers; send an unmatched POST and read the envelope (Part 3).
5. Break a handler on purpose — watch the catch-all turn your crash into a clean 500.
