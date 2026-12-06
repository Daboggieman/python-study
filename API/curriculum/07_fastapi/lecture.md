# API 07: FastAPI — Types In, Docs Out

**Prerequisite:** lesson 06 (Flask's routing/parsing/envelope — FastAPI automates them further).
**By the end you will be able to:** build the notes API where **types and validation are declarations, not code** — Pydantic models for bodies, typed query params with automatic 422s, status codes as arguments, and auto-generated docs — plus know what `async` buys and when to reach for it.

> **Setup first:** `pip install "fastapi[standard]"`. The `[standard]` extra brings `uvicorn` (the server) — this lesson drives everything through the **TestClient** (which uses `httpx`), so no ports.

---

## Part 0 — What FastAPI Automates Past Flask

Flask removed lesson 05's ceremony. FastAPI removes lesson 06's *validation code*:

| Lesson 06 (Flask, by hand) | FastAPI |
|---|---|
| `if data is None or "title" not in data: return 400` | a **Pydantic model** declares the shape; violations answer `422` automatically |
| `<int:note_id>` | `note_id: int` — a typed parameter |
| `request.args.get("q", "")` | `q: str = ""` — a typed query param with a default |
| `return jsonify(...), 201` | `status_code=201` on the decorator; return the dict |
| (nothing) | **`/docs` — interactive API documentation, generated** |

The framework's promise: **declare the contract, and the enforcement + the docs are generated.** Same wire (lesson 02), same statuses — the validation code you wrote twice now doesn't exist.

---

## Part 1 — Install, and the Smallest API

```bash
pip install "fastapi[standard]"
```

```python
from fastapi import FastAPI
from fastapi.testclient import TestClient

app = FastAPI()

@app.get("/ping")
def ping():
    return {"ok": True}

client = TestClient(app)              # real HTTP in-process (httpx underneath)
r = client.get("/ping")
print(r.status_code, r.json())
# 200 {'ok': True}
```

Handlers are plain functions returning plain dicts — FastAPI serializes. The **TestClient** (from `fastapi.testclient`, powered by `httpx`) is lesson 06's test client with the same shape: `status_code`, `.json()`, params, json bodies. For a real server: `uvicorn main:app` — but everything in this lesson runs without one.

---

## Part 2 — Typed Parameters: Validation by Declaration

```python
from fastapi import FastAPI
from fastapi.testclient import TestClient

app = FastAPI()

@app.get("/greet")
def greet(name: str, excited: bool = False):
    return {"msg": f"hello {name}{'!' if excited else ''}"}

@app.get("/notes/{note_id}")
def get_note(note_id: int):                # a TYPED path param — like Flask's <int:...>
    return {"id": note_id}

client = TestClient(app)
print(client.get("/greet?name=ana&excited=true").json())
print(client.get("/notes/7").json())
bad = client.get("/notes/abc")              # 'abc' is not an int:
print(bad.status_code, list(bad.json()))
# 422 ['detail']
```

Two validations happened with **zero validation code**:

1. `/greet?name=ana&excited=true` — `name` arrived (required), `excited` parsed from the string `"true"` to a real bool.
2. `/notes/abc` — FastAPI tried to fit `abc` into `int` and **refused with `422 Unprocessable Entity`** — the client's fault family (lesson 02), answered before your handler runs, with a JSON body naming the failure. Lesson 06's typed-param 404 and lesson 05's try/except 400 are both replaced by *a declaration*.

**`422` is FastAPI's signature status** — you'll see it for every validation failure. Read the body once and the pattern is clear: `{"detail": [{"loc": [...], "msg": "...", "type": "int_parsing"}]}` — *where* it failed and *why*.

---

## Part 3 — Pydantic Models: Bodies With a Contract

```python
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.testclient import TestClient

app = FastAPI()
NOTES = {}

class NoteIn(BaseModel):                    # the request body's CONTRACT
    title: str
    published: bool = False

class Note(BaseModel):                      # the response's contract
    id: int
    title: str
    published: bool

@app.post("/notes", status_code=201, response_model=Note)
def create(note: NoteIn):                   # the body arrives VALIDATED and TYPED
    note_id = max(NOTES, default=0) + 1
    NOTES[note_id] = note.model_dump() | {"id": note_id}
    return NOTES[note_id]

client = TestClient(app)
print(client.post("/notes", json={"title": "hello"}).json())
print(client.post("/notes", json={"wrong": 1}).status_code)
print(client.post("/notes", json={"title": 42}).json()["detail"][0]["msg"])
```

```text
{'id': 1, 'title': 'hello', 'published': False}
422
Input should be a valid string
```

The **Pydantic model is lesson 09's schema-as-contract, executed**: `NoteIn` declares what a note-in must look like; FastAPI validates every request against it before your handler runs. Look at what disappeared from lesson 06's `create_note`: the `if "title" not in data` check, the missing-field 400, the type checks — all of it is the model now. And `response_model=Note` does the same in reverse: the response is filtered to the declared fields (leaks nothing extra).

Inside the handler, `note` is a typed object — `note.title` with editor completion, not `data["title"]` with KeyError risk. `model_dump()` is Pydantic 2's "turn back into a dict".

---

## Part 4 — Auto Docs, and What `async` Buys

Run any FastAPI app (even the dev server) and two documentation pages exist: **`/docs`** (Swagger UI — click your endpoints, send real requests) and **`/redoc`** — generated *from the declarations you just wrote*. That is the payoff of typing everything: the docs are the contract, kept true by the type checker instead of by discipline.

**`async`, named honestly:** FastAPI handlers can be `async def` — the point is *concurrency for I/O-bound work*: while one request waits on a slow upstream API (lesson 04), the server handles others. For a handler that only touches a database and returns, `def` is fine — FastAPI runs sync handlers in a worker pool automatically. The rule: **`async def` when the handler awaits something** (another API, a slow network call); otherwise plain `def` and don't think about it.

```python
import httpx
from fastapi import FastAPI

app = FastAPI()

@app.get("/proxy")
async def proxy():                            # awaits a slow upstream -- async earns its keep here
    async with httpx.AsyncClient(timeout=10) as c:
        r = await c.get("https://jsonplaceholder.typicode.com/users/1")
    return {"city": r.json()["address"]["city"]}
```

---

## Part 5 — Predict, Then Run

1. ```python
   client = TestClient(app)                    # the Part 3 app
   r = client.post("/notes", json={"title": "x", "published": True})
   print(r.status_code, r.json())
   ```

2. ```python
   r = client.post("/notes", json={})
   print(r.status_code, r.json()["detail"][0]["loc"][-1])
   ```

3. ```python
   r = client.get("/notes/abc")
   print(r.status_code)                        # the Part 2 app's typed param
   ```

4. ```python
   r = client.post("/notes", json={"title": "x", "extra": "leak?"})
   print(r.json())
   ```
   *(An extra field, not in NoteIn — shipped through, or filtered?)*

<details>
<summary>Answers (verify after `pip install "fastapi[standard]"`)</summary>

1. `201 {'id': 1, 'title': 'x', 'published': True}` — the body validated, defaulted, and the `status_code=201` decorator applied. Lesson 06's `return dict, 201`, now a declaration.
2. `422 title` — the missing-field case: `detail[0]["loc"]` names *where* (`body`, `title`), `msg` says what. Lesson 06's `"title" required` 400, generated from the model.
3. `422` — the typed path param refused `abc`. (Flask 404'd the same request; FastAPI says 422 — "the request's shape is wrong", which is arguably the truer verdict. Both are the client's fault family.)
4. `{'id': ..., 'title': 'x', 'published': False}` — the **extra field is filtered** by `response_model=Note`: the response contract controls what ships. A field you didn't declare can't leak.

</details>

---

## Part 6 — Cheat Sheet Summary

```python
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.testclient import TestClient

app = FastAPI()

class NoteIn(BaseModel):                  # the request contract
    title: str
    published: bool = False

@app.post("/notes", status_code=201, response_model=Note)
def create(note: NoteIn):                 # validated + typed before your code runs
    return note.model_dump() | {"id": next_id()}

client = TestClient(app)                  # real HTTP in-process (httpx)
r = client.get("/notes/abc")              # 422 -- typed param refused, JSON detail
# docs: /docs (Swagger UI) and /redoc, generated from the declarations
# async def when the handler awaits something; plain def otherwise
```

| Idea | One-line version |
|---|---|
| Typed params | `note_id: int`, `q: str = ""` — validation by declaration |
| **`422`** | FastAPI's validation verdict — JSON `detail` naming where and why |
| **Pydantic model** | the body's contract; violations 422 before your handler runs |
| `response_model` | the response's contract — extra fields filtered, nothing leaks |
| `status_code=` | the success code, declared on the route |
| **`/docs`** | interactive documentation, generated from the types |
| `TestClient` | real HTTP in-process — lesson 06's trick, httpx-powered |
| `async def` | for handlers that await I/O; plain `def` otherwise |

---

## Self-Check

- [ ] Map lesson 06's four hand-written validation bits to their FastAPI declarations.
- [ ] What does FastAPI answer for `/notes/abc`, and why is 422 arguably truer than Flask's 404?
- [ ] What does a Pydantic model replace from lessons 05–06 — name three checks it deletes.
- [ ] What does `response_model` filter, and what does that prevent?
- [ ] When is `async def` worth it, and what happens if you use plain `def`?

---

## 📚 Resources

- **Docs:** [FastAPI — tutorial](https://fastapi.tiangolo.com/tutorial/) — the official source; this lesson is its first third
- **Docs:** [Pydantic — models](https://docs.pydantic.dev/latest/concepts/models/) — Part 3's contracts
- **YouTube:** [1LittleCoder / FastAPI official channel](https://www.youtube.com/@FastAPIYouTube) — the framework's own videos
- **Article:** [Real Python — FastAPI](https://realpython.com/courses/python-fastapi-basics/)

---

## 🧠 Try It Yourself

Open `exercises.py` — setup-aware; the app and TestClient are wired, the routes and models are TODOs:

1. Rebuild the notes API with typed params and a Pydantic model (Parts 2–3).
2. Trigger the 422s: missing title, wrong type, bad path param — read each `detail`.
3. Add `response_model` and prove the extra-field filter (Part 5.4).
4. Run the dev server once (`uvicorn`) and open `/docs` — your API, documented for free.
5. Write one `async` proxy handler with httpx and feel the await (Part 4).
