# 🔌 API — Building & Consuming APIs with Python

A dedicated module covering APIs — what they are, the HTTP underneath them, consuming other people's, and building your own — in the same two-part style as the rest of this repo:

- **`curriculum/`** — 12 lessons. Each is a folder with `lecture.md` (a deep, first-principles walkthrough where every code block is runnable) + `exercises.py` (TODOs mapped to the lecture parts) + `solution.py` (a working reference answer).
- **`quest/`** — 24 practice problems in the same style as the root `python-quest/` folder, spread across four difficulty tiers (`01_easy` → `04_extremely_hard`), each with a question spec (`quest/questions/<tier>/`) and a starter answer stub (`quest/answers/`).
- **`resources/`** — `cheatsheet.md` (one-page reference for everything in this module) and `links.md` (every W3Schools/YouTube/article link used throughout, consolidated).

## The One Big Idea

An API is a **contract**: "send me requests shaped like *this*, and I promise responses shaped like *that*." Everything in this module is that contract from both sides — you as the **client** (lessons 03–04, 10: consuming, robustly) and you as the **server** (lessons 05–07, 09: building, defensibly) — plus the trust machinery wrapped around it (lessons 08, 11: keys, tokens, signatures).

## Curriculum Order

| # | Topic | Tooling | Needs install? |
|---|---|---|---|
| 01 | What Is an API, Really | stdlib (`http.server`, `urllib`) | no |
| 02 | HTTP — the Protocol Under Everything | stdlib | no |
| 03 | `requests` — the Client Library | requests | yes (guide included) |
| 04 | Consuming Real APIs | requests + a live public API | yes (guide included) |
| 05 | Building APIs — the Bare Server | stdlib `http.server` | no |
| 06 | Flask — the Micro-Framework | Flask | yes (guide included) |
| 07 | FastAPI — Types In, Docs Out | FastAPI + Pydantic | yes (guide included) |
| 08 | Auth & Tokens | stdlib `hmac`/`base64` | no |
| 09 | API Design Patterns | patterns + runnable demos | no |
| 10 | Robust Clients | timeouts, retries, sessions | yes (guide included) |
| 11 | Webhooks & Signatures | the reverse direction | no |
| 12 | Capstone Projects | everything | per project |

**Lessons 01, 02, 05, 08, 09, 11 run on your machine right now** — pure standard library. Lessons 03, 04, 06, 07, 10 start with a **Setup** section (`pip install requests` / `flask` / `fastapi`), and their code needs that install first. Live-API examples in lesson 04 need internet.

## Suggested Study Flow

1. Read `curriculum/NN_topic/lecture.md`.
2. Complete `curriculum/NN_topic/exercises.py` (run it often — unfinished TODOs just print nothing).
3. Compare with `solution.py` **only after** your version works.
4. Solve the matching `quest/` problems (filenames are prefixed `api_`; tiers go easy → extremely hard).
5. Keep `resources/cheatsheet.md` open as a running reference while you work.

## Setup at a Glance

```bash
# the client library (lessons 03, 04, 10)
pip install requests

# the two server frameworks (lessons 06, 07)
pip install flask
pip install "fastapi[standard]" uvicorn

# everything else — http.server, urllib, json, hmac, base64 — is stdlib.
```

The root `CURRICULUM/14_apis_requests` is the one-page taste of this topic; this module is the full meal. It assumes you're comfortable with the fundamentals in the root `curriculum/` folder (functions, dicts, classes, JSON, exceptions) — start there first if you haven't already.
