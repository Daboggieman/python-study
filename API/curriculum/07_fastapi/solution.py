import sys
import warnings

# newest starlette deprecates httpx in TestClient in favor of httpx2 -- works either way
warnings.filterwarnings("ignore", message=r"Using `httpx` with `starlette.testclient`")

# API Solution 07: FastAPI — Types In, Docs Out
# The reference implementation of exercises.py. Run: python3 solution.py
# (needs `pip install "fastapi[standard]"`)

from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.testclient import TestClient

app = FastAPI()
NOTES = {}


# --- Exercise 1: the contracts [Part 3] ---
class NoteIn(BaseModel):
    title: str
    published: bool = False


class Note(BaseModel):
    id: int
    title: str
    published: bool


def next_id() -> int:
    return max(NOTES, default=0) + 1


# --- Exercise 2: the routes [Parts 2-3] ---
@app.post("/notes", status_code=201, response_model=Note)
def create(note: NoteIn):                    # validated + typed before this line runs
    note_id = next_id()                      # compute ONCE -- three calls = three answers
    NOTES[note_id] = note.model_dump() | {"id": note_id}
    return NOTES[note_id]


@app.get("/notes")
def list_notes():
    return list(NOTES.values())


@app.get("/notes/{note_id}")
def get_note(note_id: int):                  # typed path param
    if note_id in NOTES:
        return NOTES[note_id]
    return {"detail": f"note {note_id} not found"}    # could raise HTTPException(404)


@app.delete("/notes/{note_id}", status_code=204)
def delete_note(note_id: int):
    NOTES.pop(note_id, None)                 # idempotent (lessons 05-06's contract)


if __name__ == "__main__":
    client = TestClient(app)

    def show(label, r):
        body = r.json() if r.content and r.content != b"" else None
        print(f"{label} ->", r.status_code, body)

    show("create", client.post("/notes", json={"title": "hello"}))
    # 201 {'id': 1, 'title': 'hello', 'published': False}
    show("create with published", client.post("/notes", json={"title": "x", "published": True}))
    # 201 {'id': 2, ..., 'published': True}
    show("missing title", client.post("/notes", json={}))
    # 422 {'detail': [{'loc': ['body', 'title'], 'msg': 'Field required', ...}]}
    show("wrong type", client.post("/notes", json={"title": 42}))
    # 422 {'detail': [{'msg': 'Input should be a valid string', ...}]}
    show("extra field filtered", client.post("/notes", json={"title": "y", "extra": "leak?"}))
    # 201 -- response_model filtered 'extra' OUT: {'id': 3, 'title': 'y', 'published': False}
    show("get", client.get("/notes/1"))
    show("typed param refused", client.get("/notes/abc"))       # 422
    show("list", client.get("/notes"))
    show("delete", client.delete("/notes/1"))                   # 204
