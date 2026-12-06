# API 02: HTTP — the Protocol Under Everything

**Prerequisite:** lesson 01 (the four request slots; a running client–server loop).
**By the end you will be able to:** read a raw HTTP exchange out loud, choose methods by their contract (and know which ones are safe/idempotent), pick the right status code from the families, and build/parse query strings the stdlib way — the grammar every later lesson writes.

> **How to read this lesson.** Every code block is runnable — stdlib only.

---

## Part 0 — The Wire Is Plain Text

HTTP's best-kept secret: it is *text*. A request is a few lines; a response is a few lines. Nothing hides the exchange from you. See it — a server that prints exactly what arrives:

```python
import json, threading, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

class RawHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        print("== the server received ==")
        print(self.requestline)                  # the request line
        for k, v in self.headers.items():        # the headers, verbatim
            print(f"{k}: {v}")
        body = b'{"ok": true}'
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

server = HTTPServer(("127.0.0.1", 8902), RawHandler)
threading.Thread(target=server.serve_forever, daemon=True).start()
urllib.request.urlopen("http://127.0.0.1:8902/x?a=1&b=2")
server.shutdown()
```

```text
== the server received ==
GET /x?a=1&b=2 HTTP/1.1
Host: 127.0.0.1:8902
Accept-Encoding: identity
User-Agent: Python-urllib/3.12
Connection: close
```

Read the request as a letter: first line = **request line** (`METHOD path version`); then **headers** (`Name: value`, one per line); then (for POST/PUT) a blank line and the **body**. The response has the same three parts: a **status line** (`HTTP/1.1 200 OK`), headers, body. Everything your browser, your `requests` call, and your frameworks do is *text in this shape* — the libraries are conveniences over a format you can read raw.

---

## Part 1 — Methods: The Verbs, With Their Contracts

Each method is a verb with a *promise* attached — and the promises, not the names, decide which to use:

| Method | The promise | Safe? | Idempotent? |
|---|---|---|---|
| `GET` | read only; changes nothing | ✅ | ✅ |
| `POST` | create; each call may add something | ❌ | ❌ |
| `PUT` | replace the whole thing; same call twice = same result | ❌ | ✅ |
| `PATCH` | change part of it | ❌ | not guaranteed |
| `DELETE` | remove; same call twice = still gone | ❌ | ✅ |

Two words in that table are the vocabulary of lessons 09–12:

- **Safe** — the request changes nothing on the server (`GET`). Safe methods can be pre-fetched, cached, retried blindly.
- **Idempotent** — calling it N times leaves the same result as once (`GET`, `PUT`, `DELETE`). This is the property that makes retries safe: a payment that is idempotent can be retried after a timeout without double-charging. `POST` is *not* idempotent — which is why retrying an order-submit needs an idempotency key (lesson 09 builds it).

**Predict:** why is `DELETE` idempotent even though the second call "deletes nothing"? *(Answer at the end of Part 1.)*

Because idempotency asks about the *state*, not the return value: after one `DELETE`, the resource is gone; after the second, it is **still gone** — same state. The second call may answer `404` (or `204`, by convention lesson 09 picks), but the *effect* is unchanged. Retry-safety is about effects.

---

## Part 2 — Status Codes: The Families, Then the Names

The code's first digit is the verdict family — learn the five families cold, then the ten names you'll actually use:

| Family | Means | Who fixes it |
|---|---|---|
| `1xx` | informational (rare in apps) | — |
| `2xx` | **success** | nobody — it worked |
| `3xx` | redirection | the client follows |
| `4xx` | **the client's request is broken** | the client |
| `5xx` | **the server broke** | the server |

The ten you will send and receive weekly:

| Code | Name | Means |
|---|---|---|
| `200` | OK | read succeeded |
| `201` | Created | POST/PUT created something |
| `204` | No Content | succeeded, nothing to return (DELETE's favorite) |
| `301` / `302` | Moved / Found | permanent / temporary redirect |
| `304` | Not Modified | your cached copy is still good (lesson 09's ETag) |
| `400` | Bad Request | malformed input — bad JSON, missing field |
| `401` | Unauthorized | who are you? (missing/bad credentials) |
| `403` | Forbidden | I know who you are; you may not |
| `404` | Not Found | no such path or resource |
| `429` | Too Many Requests | rate limit — slow down (lesson 10's retry honors it) |
| `500` | Internal Server Error | your code threw |

The 401/403 pair is the one everyone mixes up once: **401 = unauthenticated** ("I don't know who you are"), **403 = unauthorized** ("I know exactly who you are; the answer is no"). The DB module's scoping rule (lesson 06 there) is what turns 403 from a guess into a decision.

---

## Part 3 — Headers: The Metadata That Matters

There are dozens; six carry most of the weight. Request-side:

| Header | Says |
|---|---|
| `Authorization` | credentials — `Bearer <token>` (lesson 08), `Basic <b64>` |
| `Content-Type` | what my body is — `application/json` |
| `Accept` | what I can *read* — content negotiation (lesson 09) |
| `User-Agent` | who I am — some APIs refuse blank ones |

Response-side:

| Header | Says |
|---|---|
| `Content-Type` | what the body is — **read it before parsing** |
| `Content-Length` | body size in bytes |
| `Location` | where the new/redirected thing lives (201/3xx) |
| `Cache-Control` / `ETag` | caching instructions (lesson 09) |

One habit from this table, and it's the one that saves debugging hours: **check `Content-Type` before `json.loads`** — an API that answers `text/html` (an error page) will crash your JSON parse with a confusing message. Lesson 10's robust client builds the check in.

---

## Part 4 — Query Strings: The URL's Parameter Block

Everything after `?` in a URL — the standard way to pass *parameters* on a GET (no body):

```python
from urllib.parse import urlencode, parse_qs, urlparse, unquote_plus

# build: dict -> query string (the encoding is handled for you)
qs = urlencode({"name": "ana sosa", "plan": "pro", "page": 2})
print(qs)                        # name=ana+sosa&plan=pro&page=2

# parse: URL -> parts
parsed = urlparse(f"https://x.dev/users?{qs}")
print(parsed.path, parsed.query)             # /users name=ana+sosa&plan=pro&page=2

# parse: query string -> dict (note: values are LISTS)
params = parse_qs(parsed.query)
print(params)                    # {'name': ['ana sosa'], 'plan': ['pro'], 'page': ['2']}
print(unquote_plus("ana%20sosa"))            # ana sosa
```

Three facts that prevent bugs:

1. **Never build query strings by hand** (`f"?q={name}"`) — a name containing `&` or `?` corrupts the URL. `urlencode` escapes everything (the SQL-module's placeholder rule, URL edition: **values are encoded, never glued**).
2. **`parse_qs` values are lists** — a query string may legally repeat a key (`?tag=a&tag=b`), so every value arrives as `['a']`. The single-value fetch is `params["tag"][0]`.
3. **The encoding is percent-encoding** — `ana sosa` travels as `ana%20sosa` (or `ana+sosa` in query position). What you send back is *encoded*; `unquote_plus` is the way back.

---

## Part 5 — Predict, Then Run

1. ```python
   from urllib.parse import urlencode
   print(urlencode({"q": "a&b=c"}))
   ```
   *(A value containing & and = — what does urlencode do to it?)*

2. ```python
   from urllib.parse import parse_qs
   print(parse_qs("tag=a&tag=b&x=1"))
   ```

3. ```python
   from urllib.parse import urlparse
   u = urlparse("https://api.x.dev:8443/v2/users/7?fields=name")
   print(u.scheme, u.netloc, u.path, u.query)
   ```

4. ```python
   # a GET with a body, via the stdlib server from Part 0:
   import urllib.request
   req = urllib.request.Request("http://127.0.0.1:8902/", data=b"{}", method="GET")
   urllib.request.urlopen(req)
   ```
   *(Is this legal HTTP? What does the server's do_GET see?)*

<details>
<summary>Answers (open only after committing to a prediction)</summary>

1. `q=a%26b%3Dc` — both special characters are percent-encoded (`&`→`%26`, `=`→`%3D`), so the value arrives as ONE value. This is why you never hand-build: your `f"?q={v}"` would have produced `?q=a&b=c` — two parameters, one of them named `b`.
2. `{'tag': ['a', 'b'], 'x': ['1']}` — repeated keys accumulate; every value is a list (Part 4's fact 2).
3. `https api.x.dev:8443 /v2/users/7 fields=name` — scheme, host:port, path, query, in that order. The path is what routing matches (lesson 06); the query is what your handlers parse.
4. Legal but wrong — `requests`/urllib will send it, and the server's `do_GET` can even read the body. It violates GET's *contract* (safe, no payload): caches won't cache it, proxies may drop it, and colleagues will side-eye it. Parameters on a GET travel in the query string (Part 4); bodies belong to POST/PUT/PATCH.

</details>

---

## Part 6 — Cheat Sheet Summary

```python
from urllib.parse import urlencode, parse_qs, urlparse
urlencode({"q": "a b", "page": 2})       # 'q=a+b&page=2' -- values are encoded, never glued
parse_qs("a=1&a=2")                       # {'a': ['1', '2']} -- values are LISTS
urlparse(url)                             # .scheme .netloc .path .query
# methods: GET read | POST create | PUT replace | PATCH partial | DELETE remove
# safe = GET. idempotent = GET, PUT, DELETE. retries are safe only on idempotency.
# codes: 200/201/204 ok | 301/302/304 redirect | 400/401/403/404/429 client | 500 server
```

| Idea | One-line version |
|---|---|
| The wire | plain text: request line / headers / body — readable raw |
| **Safe** | changes nothing (GET) — can be cached, prefetched |
| **Idempotent** | N calls = 1 call's *effect* (GET, PUT, DELETE) — retries are safe |
| Status families | 2xx worked / 3xx follow / 4xx client's fault / 5xx server's fault |
| `401` vs `403` | "who are you?" vs "I know who you are — no" |
| `urlencode` / `parse_qs` | build encoded / parse to lists — never hand-build query strings |
| `Content-Type` before parse | read the header before `json.loads` — error pages are not JSON |

---

## Self-Check

- [ ] Write the three parts of a raw HTTP request, in order.
- [ ] Which methods are safe, which idempotent — and why does idempotency make retries safe?
- [ ] 401 vs 403 — one sentence each.
- [ ] Why are `parse_qs` values lists? What request would make two?
- [ ] What breaks in `f"https://x.dev/search?q={term}"` when term contains `&`?
- [ ] Which header do you read before parsing a body as JSON, and why?

---

## 📚 Resources

- **MDN:** [HTTP methods](https://developer.mozilla.org/en-US/docs/Web/HTTP/Methods) and [HTTP status](https://developer.mozilla.org/en-US/docs/Web/HTTP/Status) — the two reference pages for Parts 1–2
- **Docs:** [`urllib.parse`](https://docs.python.org/3/library/urllib.parse.html) — Part 4's module, from the source
- **YouTube:** [Hussein Nasser — HTTP fundamentals](https://www.youtube.com/watch?v=0ECTd_Xe_fM) — the wire, at speed
- **Article:** [MDN — MIME types](https://developer.mozilla.org/en-US/docs/Web/HTTP/MIME_types) — Content-Type values, decoded

---

## 🧠 Try It Yourself

Open `exercises.py` in this folder. It follows the parts above in order:

1. The raw-exchange server: read the request line and headers your own client sends (Part 0).
2. Test idempotency for real: PUT twice and DELETE twice against a tiny store server (Part 1).
3. Build and parse query strings with repeated keys (Part 4).
4. Send a value containing `&` and prove `urlencode` saved you (Part 5.1).
5. Read a response's `Content-Type` before parsing, and see what an HTML error page does to `json.loads`.
