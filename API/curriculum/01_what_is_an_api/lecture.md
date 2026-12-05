# API 01: What Is an API, Really?

**Prerequisite:** functions, dicts, JSON (`CURRICULUM/21_json_module`), and a first look at `CURRICULUM/14_apis_requests` (this is the deep version).
**By the end you will be able to:** say what an API is without hand-waving — on both sides of the wire — read a real HTTP exchange out loud, and name the four properties every web API request has. You will also run your first client–server conversation *on your own machine*, with the standard library alone.

> **How to read this lesson.** Every code block is runnable. **Predict** boxes demand a guess before you read on. Lessons 01–02 need nothing installed; later lessons say so up front.

---

## Part 0 — You've Been Using APIs All Along

The term is not exotic. Every function you've ever *called without reading its source* was an API:

```python
numbers = [3, 1, 2]
numbers.sort()            # <- a contract: sorts in place, returns None. You never read the C code.
```

You know the contract — "call me like *this*, I behave like *that*" — and you trust it without knowing the implementation. The letters spell it out: **A**pplication **P**rogramming **I**nterface. The *interface* is the part you see (the name, the arguments, the behavior); the *implementation* is the part you don't.

Now stretch the same idea across a network. You want today's weather, and the code that knows it runs on a machine in another country, written by strangers, probably not even in Python. You cannot `import weather`. But you can ask:

```python
import urllib.request, json
with urllib.request.urlopen("https://api.github.com/zen") as resp:   # a real, tiny public API
    print(resp.status)                       # 200
    print(resp.read().decode())              # a short proverb, e.g. 'Design for failure.'
```

You just called a function that lives on someone else's machine, in a language you may never learn — by **sending text down a socket and reading text back**. That is a web API. Everything else in this module is the fine print of that one sentence.

> **The core insight:** a web API is a **contract served over a network** — a set of named *endpoints*, each promising "send me a request shaped like *this*, and I will answer shaped like *that*." Both halves matter: the shape (so you can call it) and the promise (so you can build on it without reading the other side's code).

---

## Part 1 — The Two Sides, and the Wire Between Them

| Role | Who it is | In this module |
|---|---|---|
| **Client** | the program that *asks* (sends a request) | lessons 03, 04, 10 |
| **Server** | the program that *answers* (listens, then responds) | lessons 05, 06, 07 |
| **The wire** | the protocol both speak: **HTTP** — plain text over TCP | lesson 02 |

Both sides are just programs on machines. The client does not care where the server runs (or in what language); the server does not care who the client is. The **contract is the only thing they share** — which is why this module spends a whole lesson on HTTP (the grammar of the contract) and two on design (making contracts that hold up).

And the two roles are not careers, they're hats. The same programmer wears both in the same afternoon: your backend (a server) calls Stripe (a client); your frontend calls your backend. Lesson 12's capstones make you do exactly this.

### 1.1 Your first client–server conversation — on your own machine

No installs. One process plays both roles (the server runs on a background thread — threading is `CURRICULUM/12_standard_library` territory; you don't need its details yet, only the shape):

```python
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import urllib.request

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = json.dumps({"ok": True, "path": self.path}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

server = HTTPServer(("127.0.0.1", 8765), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()

with urllib.request.urlopen("http://127.0.0.1:8765/hello") as resp:
    print(resp.status)
    print(json.loads(resp.read()))
server.shutdown()
```

```text
200
{'ok': True, 'path': '/hello'}
```

Read what happened, in order: your process started a tiny server listening on port 8765; your own client sent `GET /hello` to it; the server *matched the path*, built a JSON body, and answered `200`; the client parsed the body back into a Python dict. A complete client–server conversation, on one laptop, in 20 lines — and the two sides never shared a single variable. **The wire is the only thing connecting them.** That is the whole architecture of the web.

---

## Part 2 — The Four Properties of Every Request

Every request you will ever send — and every one you will ever serve — has the same four slots. Learn them as a form, because they are:

| Slot | What it says | Example |
|---|---|---|
| **Method** | the verb: what *kind* of action | `GET`, `POST`, `PUT`, `DELETE` |
| **URL** (path + query) | the noun: *which* thing, with parameters | `/users/7?fields=name` |
| **Headers** | metadata: format, credentials, intent | `Content-Type: application/json`, `Authorization: Bearer ...` |
| **Body** | the payload (when there is one) | `{"title": "hello"}` |

The response mirrors it: a **status code** (did it work?), **headers** (what am I giving you?), and an optional **body**.

```python
# the same four slots, read back from a real exchange:
import urllib.request
req = urllib.request.Request(
    "https://api.github.com/zen",
    headers={"User-Agent": "python-study/1.0", "Accept": "application/json"},
)
with urllib.request.urlopen(req) as resp:
    print(resp.status)                       # 200 — the verdict
    print(dict(resp.headers))                # the response's metadata (a dict of headers)
    print(resp.read()[:40])                  # the body — possibly JSON
```

Two slots deserve early habits. **The method is the verb, not decoration** — lesson 02's whole topic. **Headers carry the meta** — and one of them (`User-Agent`) is polite identity: some public APIs (GitHub included) refuse requests that don't say who they are, which is the first live-API surprise everyone hits (lesson 04).

### 2.1 JSON: the body language

The overwhelming convention for bodies — both directions — is **JSON** (you know it from `CURRICULUM/21_json_module`). Client-side: `json.dumps(data)` before sending, `json.loads(response_body)` after. Server-side: the reverse. One consequence worth stating now: **JSON has no dates, no tuples, no bytes** — only objects, arrays, strings, numbers, booleans, null. Every API that ships you a "date" actually ships a *string* (`"2026-12-04"`, ISO 8601), and parsing it is your job (lesson 04's normalization section).

---

## Part 3 — The Server's Side of the Contract

Lesson 01.1's 20-line server contained the three jobs every real server does, however big:

1. **Route** — match `(method, path)` to a handler. `do_GET` matched; a `POST` there would have been refused (`501`). Real servers make this explicit — lesson 06's `@app.route("/users", methods=["POST"])` and lesson 07's decorators are the same job with better ergonomics.
2. **Parse** — read the request's slots (path, query, headers, body) into values your code can use.
3. **Respond** — pick a status code (the verdict), set headers, build the body.

The status code deserves its first table now, because servers *choose* it and clients *trust* it:

| Code | Meaning | When your server says it |
|---|---|---|
| `200` OK | worked | a read succeeded |
| `201` Created | worked, and something new exists | a POST created a resource |
| `400` Bad Request | **your** (client's) input is broken | missing field, bad JSON |
| `404` Not Found | the thing doesn't exist | unknown path or id |
| `500` Internal Server Error | **my** (server's) code broke | an unhandled exception |

The 4xx/5xx split is the contract's blame line: 4xx means the client should change its request; 5xx means the server should change its code. Lesson 09 builds the whole discipline; for now, notice the server *decides* — the code is a choice your handler makes, not an accident.

---

## Part 4 — Predict, Then Run

1. ```python
   import json
   import threading
   from http.server import BaseHTTPRequestHandler, HTTPServer
   import urllib.request

   class H(BaseHTTPRequestHandler):
       def do_GET(self):
           self.send_response(200)
           self.send_header("Content-Type", "application/json")
           self.end_headers()
           self.wfile.write(b'{"n": 1}')

   s = HTTPServer(("127.0.0.1", 8766), H)
   threading.Thread(target=s.serve_forever, daemon=True).start()
   with urllib.request.urlopen("http://127.0.0.1:8766/") as r:
       print(r.status, json.loads(r.read()))
   # no shutdown yet -- the next predictions reuse this server
   ```
   *(Two values — which, and in what order?)*

2. ```python
   # same server H, different client call:
   with urllib.request.urlopen("http://127.0.0.1:8766/anything?x=1") as r:
       print(r.status)
   s.shutdown()
   ```
   *(The handler ignores the path. Does the client care?)*

3. ```python
   import json
   print(json.loads('{"date": "2026-12-04"}')["date"] + 1)
   ```
   *(JSON "dates" are what, really?)*

4. ```python
   # a server with ONLY do_GET, called with POST:
   import urllib.error
   req = urllib.request.Request("http://127.0.0.1:8766/", data=b"{}", method="POST")
   try:
       urllib.request.urlopen(req)
   except urllib.error.HTTPError as e:
       print(e.code)
   s.shutdown()                                     # done with this server now
   ```
   *(The server never wrote a do_POST — which status family answers?)*

<details>
<summary>Answers (open only after committing to a prediction)</summary>

1. `200 {'n': 1}` — the status first (the verdict), then the parsed body. That ordering is the client's rhythm for the whole module: check, then parse.
2. `200`. The server's handler matched `do_GET` and ignored the path — the client gets whatever the server decided. Routing is the *server's* discipline; the client can send anything.
3. A **string** — `TypeError` (you added 1 to `"2026-12-04"`). JSON has no date type; every API date arrives as a string, and ISO 8601 (`2026-12-04`) sorts correctly as text — that's *why* APIs ship that format.
4. `501` (Unsupported method) — the 5xx family: the server's side of the contract is missing a verb. (Contrast `404`, which would mean the *path* was unknown. Method-missing and path-missing are different failures with different codes — lesson 02.)

</details>

---

## Part 5 — Cheat Sheet Summary

| Idea | One-line version |
|---|---|
| **API** | a contract: call shaped like *this*, answered shaped like *that* |
| **Web API** | the same contract, served over a network in HTTP + JSON |
| **Client / Server** | the asker / the answerer — roles, not machines |
| The four request slots | **method** (verb), **URL** (noun + params), **headers** (metadata), **body** (payload) |
| The three response slots | **status code** (verdict), headers, body |
| `http.server` + `urllib` | a whole client–server loop, stdlib, no installs |
| Status families | 2xx worked / 4xx client's fault / 5xx server's fault |
| JSON bodies | objects/arrays/strings/numbers/bools/null — **no dates** (ISO strings) |
| The wire, not variables | client and server share NOTHING but the contract |

---

## Self-Check

- [ ] What does "API" spell out, and what does each word buy you?
- [ ] The four request slots, in order — and what each says.
- [ ] Why do 4xx and 5xx mean different things, and who decides which one you get?
- [ ] In lesson 1.1's 20-line server, name the three jobs (route, parse, respond) and where each happens.
- [ ] Why can't JSON carry a date — and what arrives instead?
- [ ] Why did lesson 1.1 need a *thread*?

---

## 📚 Resources

- **Docs:** [Python `http.server`](https://docs.python.org/3/library/http.server.html) — the stdlib server of lesson 1.1
- **Docs:** [Python `urllib.request`](https://docs.python.org/3/library/urllib.request.html) — the stdlib client
- **MDN:** [HTTP overview](https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview) — the best plain-HTTP reference on the web
- **YouTube:** [Fireship — APIs Explained](https://www.youtube.com/watch?v=-MTSQjw5DrM) — the Part 0–1 map in 100 seconds
- **Article:** [GitHub REST API — getting started](https://docs.github.com/en/rest/using-the-rest-api/getting-started-with-the-rest-api) — a real contract, to read like a document

---

## 🧠 Try It Yourself

Open `exercises.py` in this folder. It follows the parts above in order:

1. Run the lesson 1.1 conversation; then change the handler to also echo the query string (Part 1.1).
2. Send a request with headers and read the response's header dict (Part 2).
3. Cause the 501: a server with only `do_GET`, called with POST — read the message (Part 4.4).
4. Ship a JSON "date" through a server and feel it arrive as a string (Part 2.1).
5. Point lesson 1.1's client at a *nonexistent* port — read the connection error, and note which side it blames.
