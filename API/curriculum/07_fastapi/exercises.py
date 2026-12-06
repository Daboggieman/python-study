# API Exercise 07: FastAPI — Types In, Docs Out
# Run this script with: python3 exercises.py
#
# SETUP-AWARE: if fastapi/httpx are not installed, this prints the
# install line and exits cleanly. Everything runs through TestClient.

import sys
import warnings

# newest starlette deprecates httpx in TestClient in favor of httpx2 -- works either way
warnings.filterwarnings("ignore", message=r"Using `httpx` with `starlette.testclient`")


def fastapi_available():
    try:
        import fastapi  # noqa: F401
        import httpx  # noqa: F401
        return True
    except ImportError:
        return False


if not fastapi_available():
    print("fastapi (or its httpx test dependency) is not installed.")
    print('  pip install "fastapi[standard]"')
    print("Then run this script again. (lecture.md Part 1)")
    sys.exit(0)

from fastapi import FastAPI  # noqa: E402
from pydantic import BaseModel  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

app = FastAPI()
NOTES = {}


# TODO: Exercise 1  [lecture Part 3]
# The request/response contracts:
#   class NoteIn(BaseModel):   title: str; published: bool = False
#   class Note(BaseModel):     id: int; title: str; published: bool
#
# YOUR CODE:


# TODO: Exercise 2  [lecture Parts 2-3]
# The routes:
#   POST /notes (status_code=201, response_model=Note) -- body: NoteIn
#   GET  /notes/{note_id}: int -> the note | 404
#   GET  /notes -> the list
#   DELETE /notes/{note_id}: int -> status_code=204
#
# YOUR CODE:


if __name__ == "__main__":
    client = TestClient(app)

    def show(label, r):
        body = r.json() if r.content and r.content != b"" else None
        print(f"{label} ->", r.status_code, body)

    # --- Exercise 2 checks [Parts 2-3] ---
    show("create", client.post("/notes", json={"title": "hello"}))
    # expect: 201 {'id': 1, 'title': 'hello', 'published': False}
    show("create with published", client.post("/notes", json={"title": "x", "published": True}))
    # expect: 201 {...published: True}
    show("missing title", client.post("/notes", json={}))
    # expect: 422 {'detail': [...loc ends with 'title'...]}
    show("wrong type", client.post("/notes", json={"title": 42}))
    # expect: 422 (msg: Input should be a valid string)
    show("extra field filtered", client.post("/notes", json={"title": "y", "extra": "leak?"}))
    # expect: 201 -- response_model filtered 'extra' OUT
    show("get", client.get("/notes/1"))
    show("typed param refused", client.get("/notes/abc"))       # expect: 422
    show("list", client.get("/notes"))
    show("delete", client.delete("/notes/1"))                   # expect: 204
