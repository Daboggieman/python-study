# API 08: Auth & Tokens — Proving Who You Are, Every Request

**Prerequisite:** lessons 01–02 (headers carry credentials), lesson 05 (a server that can refuse).
**By the end you will be able to:** name the three auth schemes and when each fits, check API keys the timing-safe way, and build — with the standard library alone — a **signed token**: the exact mechanism JWT uses, tampered-with and defended in a runnable demo.

> **How to read this lesson.** Every code block is runnable (stdlib: `hmac`, `hashlib`, `base64`, `json`). This is a *defensive* lesson: you build the attack to learn exactly where it dies.

---

## Part 0 — The Trust Problem

HTTP is **stateless** — lesson 01 said it, here's the consequence: your server forgets everything between requests. So "you logged in a minute ago" is information the server does not have. Every single request must carry its own proof of identity:

```text
GET /notes  Authorization: <something that proves who you are>
```

That something comes in three schemes, oldest to newest:

| Scheme | The header looks like | Proof strength | Use when |
|---|---|---|---|
| **API key** | `X-API-Key: 9f2c...` | a shared secret string | server-to-server, scripts |
| **Basic** | `Authorization: Basic base64(user:pass)` | user+pass on EVERY request | internal tools, quick prototypes |
| **Bearer token** | `Authorization: Bearer <token>` | a *signed, expiring* proof | anything with users |

**Predict:** Basic auth's `base64(user:pass)` — is base64 encryption? *(Answer at the end of Part 1 — this trips people forever.)*

No. Base64 is **encoding** — reversible by anyone with the string, no secret involved. `echo -n "user:pass" | base64` decodes it instantly. Basic auth is only safe inside **HTTPS**, which encrypts the whole conversation (the header included). The habit: never say "it's base64-encoded" when you mean "it's protected" — the transport (TLS) protects, the encoding merely packages.

---

## Part 1 — API Keys: Check Them Like a Pro

The server side of an API key:

```python
import hmac

def check_key(presented: str, stored: str) -> bool:
    return hmac.compare_digest(presented, stored)     # NEVER: presented == stored
```

Two rules in one small function — the second one is the subtle one:

1. **Hash keys at rest** if you store them (the DATABASE module's password rule: you store a hash + a short lookup prefix, and compare against the hash).
2. **Compare in constant time: `hmac.compare_digest(a, b)`** — never `a == b`. The `==` operator returns `False` at the *first differing character*, so its time grows with how many characters matched — an attacker measuring response times can byte-by-byte their way to a valid key (**timing attack**). Lesson 08's solution.py measures the leak: on a 400-char key, `==` takes measurably longer when the prefix matches, `compare_digest` is flat. The guarantee is the point — the toy measurement is just proof it's real.

In a real API the check lives in a **dependency/middleware** — every protected route runs it before the handler (Flask: `before_request`; FastAPI: `Depends(...)`; the bare server: the top of every `do_*`). The DATABASE module's scoping rule — "authorization is a WHERE clause you cannot forget, so put it in one place" — is the same shape: **one gate, not forty.**

---

## Part 2 — Signed Tokens: Build the Mechanism

A bearer token needs to answer: "is this token real, and unmodified?" — without storing tokens server-side. The trick is a **signature**: take the payload, mix it with a secret only the server knows, and attach the result:

```python
import base64, hashlib, hmac, json

SECRET = os.urandom(32)                          # the server's secret -- never leaves the server

def sign(payload: dict) -> str:
    body = base64.urlsafe_b64encode(json.dumps(payload).encode()).rstrip(b"=")
    sig = hmac.new(SECRET, body, hashlib.sha256).hexdigest()
    return f"{body.decode()}.{sig}"

def verify(token: str) -> dict | None:
    try:
        body, sig = token.rsplit(".", 1)
    except ValueError:
        return None
    expected = hmac.new(SECRET, body.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expected):   # timing-safe (Part 1)
        return None                              # forged or tampered
    return json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))

token = sign({"user": "ana", "plan": "pro"})
print(token[:40], "...")
print(verify(token))                             # {'user': 'ana', 'plan': 'pro'}
```

The token is `payload.signature` — payload base64url-encoded (readable by anyone, like Part 0's Basic header), signature = **HMAC-SHA256(payload, secret)**. The verify path re-signs the payload it received and compares: **only a payload signed by the holder of the SECRET matches.**

### 2.1 The tamper demo — cause it, watch it die

```python
body, sig = sign({"user": "ana", "scope": "notes:read"}).rsplit(".", 1)
# the real attack shape: decode the payload, edit it, RE-ENCODE, keep the old signature:
forged_payload = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
forged_payload["scope"] = "notes:write"                        # escalate the scope...
forged_body = base64.urlsafe_b64encode(json.dumps(forged_payload).encode()).rstrip(b"=")
forged_token = f"{forged_body.decode()}.{sig}"                 # ...but the OLD signature
print(verify(forged_token))                                    # None
# why: the payload CHANGED, so the signature no longer matches -- and the attacker
# cannot forge a NEW signature without the SECRET. That is the entire mechanism.
```

```text
None
```

The payload was decoded, edited, and re-encoded — a faithful attack, not a cartoon one — and verification still fails, because the signature covers the *exact bytes* of the payload. The attacker can *read* the token (base64 is not encryption — Part 0's answer again) but cannot *modify* it. **Confidentiality comes from TLS; integrity comes from the signature.** Two different protections, and this mechanism provides only the second — which is exactly enough for identity.

---

## Part 3 — JWT: The Same Mechanism, Standardized

What you built in Part 2 is — structurally — a **JWT** (JSON Web Token). The industry form is `header.payload.signature`, all three base64url, the signature `HMAC-SHA256` by default (called `HS256` in the header's `alg` field — the same `hmac.new(SECRET, body, hashlib.sha256)` you just wrote):

```python
import base64, json

def jwt_payload(token: str) -> dict:
    """Decode WITHOUT verifying -- reading, not trusting.
    (Our Part-2 token is payload.signature; a REAL JWT is header.payload.signature --
    the payload is the middle part there, the FIRST part in ours.)"""
    return json.loads(base64.urlsafe_b64decode(
        token.split(".")[0] + "=" * (-len(token.split(".")[0]) % 4)))

token = sign({"sub": "ana", "scope": "notes:read", "exp": 1765000000})
print(jwt_payload(token))       # {'sub': 'ana', 'scope': 'notes:read', 'exp': 1765000000}
```

The payload's standard fields, and the two checks that make them matter:

| Field | Means | The server's check |
|---|---|---|
| `sub` | the subject — who this token is | use it as the user id (the DATABASE module's scoping rule) |
| `exp` | expiry, as a Unix timestamp | `exp < now()` → refuse (401) |
| `scope` | what this token may do | check before acting — "proves identity, not authorization" |

**The rule that keeps this lesson safe:** decoding a JWT (`jwt_payload`) is just base64 — anyone can read it, *it proves nothing*. **Verification** (re-signing with the secret) is the trust step. Code that reads a token and acts on it **without verifying the signature** is the classic JWT vulnerability — the payload says `admin`, sure, and I can write `admin` in base64 too.

The library note: in production you use `pyjwt` (`jwt.encode/jwt.decode` with the algorithm explicit) rather than hand-rolled — but you now know exactly what it does inside, and why `alg` must be pinned (the `alg: none` attack is the famous consequence of trusting the token's own header).

---

## Part 4 — Predict, Then Run

1. ```python
   import base64
   print(base64.urlsafe_b64encode(b"admin:hunter2"))
   # ... and: base64.urlsafe_b64decode(b"YWRtaW46aHVudGVyMg==")
   ```
   *(Is base64 one-way? Run both lines.)*

2. ```python
   token = sign({"user": "ana"})          # Part 2's functions
   print(verify(token) == {"user": "ana"})
   ```

3. ```python
   body, sig = sign({"user": "ana", "scope": "notes:read"}).rsplit(".", 1)
   forged = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
   forged["scope"] = "notes:write"
   forged_body = base64.urlsafe_b64encode(json.dumps(forged).encode()).rstrip(b"=")
   print(verify(f"{forged_body.decode()}.{sig}"))      # Part 2.1's attack
   ```

4. ```python
   import json
   body = sign({"sub": "ana"}).split(".")[0]     # OUR token: payload first (real JWT: middle)
   print(json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4))))
   ```
   *(Can a stranger "read" the token's payload without the SECRET? What can they NOT do?)*

<details>
<summary>Answers (open only after committing to a prediction)</summary>

1. `YWRtaW46aHVudGVyMg==`, then `b'admin:hunter2'` — base64 decodes with no secret. Encoding ≠ encryption (Part 0); Basic auth is protected by TLS, not by its own encoding.
2. `True`. The round trip: sign → verify returns the same payload. The server holds the SECRET; the client holds the token; neither needs the other's piece.
3. `None`. The payload was decoded, edited, re-encoded — the real attack shape — but the OLD signature no longer matches the new bytes, and the attacker can't sign without the SECRET. The tamper dies at `compare_digest`.
4. Yes — they can READ it (base64 is reversible; the payload is not encrypted). What they cannot do is *change* it: any edit breaks the signature. Readable ≠ forgeable — that asymmetry is the whole design.

</details>

---

## Part 5 — Cheat Sheet Summary

| Idea | One-line version |
|---|---|
| **Stateless → per-request proof** | every request carries credentials; the server remembers nothing |
| **API key** | a shared secret in a header — hash at rest, check with `compare_digest` |
| **Basic auth** | `base64(user:pass)` per request — safe only inside HTTPS |
| **Bearer token** | a *signed, expiring* proof — the modern default |
| **The signed token** | `payload.HMAC(payload, SECRET)` — readable by anyone, forgeable by no one |
| **Timing-safe compare** | `hmac.compare_digest` — `==` leaks how many bytes were right |
| **JWT** | the standardized form: `header.payload.signature`, `HS256` = HMAC-SHA256 |
| `exp` / `sub` / `scope` | expiry / who / what-may-they-do — all three checked, every request |
| Decode ≠ verify | reading is base64; **trust** is the signature check |
| Confidentiality vs integrity | TLS protects the wire; the signature protects the payload's content |

---

## Self-Check

- [ ] Why must every request carry credentials, even "logged-in" ones?
- [ ] Basic auth's base64 — what is it, what is it not, and what actually protects it?
- [ ] Why `hmac.compare_digest` instead of `==` — what exactly does the timing leak?
- [ ] The token's payload is readable by anyone — then what does the signature buy?
- [ ] Name the three JWT payload fields you check on every protected request.
- [ ] What is the classic JWT vulnerability, in one sentence?

---

## 📚 Resources

- **Docs:** [`hmac` module](https://docs.python.org/3/library/hmac.html) — `compare_digest` and `new`, from the source
- **Docs:** [`base64` module](https://docs.python.org/3/library/base64.html) — the urlsafe variants
- **Article:** [JWT.io — introduction](https://jwt.io/introduction) — the standard's own walkthrough; paste your Part-2 token into its debugger and watch it decode
- **Article:** [OWASP — Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html) — the industry checklist
- **YouTube:** [Computerphile — JWTs](https://www.youtube.com/watch?v=927ly57jVqI) — the mechanism on video

---

## 🧠 Try It Yourself

Open `exercises.py` in this folder. It follows the parts above in order:

1. Build `sign`/`verify` and round-trip a payload (Part 2).
2. Tamper with a token — every character position, not just one — and watch them all die (Part 2.1).
3. Decode a token's payload without the secret; then say precisely what an attacker could and couldn't do (Part 3).
4. Build the timing-safe key check and the naive `==` version; measure the difference (Part 1).
5. Add `exp` checking to `verify` — an expired token must refuse (Part 3's table).
