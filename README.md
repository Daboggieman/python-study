# 🐍 Python Study

A structured, self-paced Python curriculum — from absolute beginner through backend engineering. Five dedicated modules (fundamentals, Docker, DSA, OOP, databases, APIs), **150+ practice questions** with answers, and the deep reference sheets built along the way.

Built by combining lessons from the **[Net Ninja Python Playlist](https://www.youtube.com/playlist?list=PL4cUxeGkcC9idu6GZ8EU_5B6WpKTdYZbK)** and concepts from **[Python Crash Course (3rd Edition)](https://nostarch.com/python-crash-course-3rd-edition)** by Eric Matthes — then extended with deep-dive modules in the same teaching style: pain before definition, runnable code in every block, predict-then-run exercises, and self-checks.

---

## Repo Structure

```
python-study/
├── README.md                  ← You are here
│
├── CURRICULUM/                ← Python fundamentals, 25 lessons (01_hello_python → 23_virtual_envs)
│
├── DOCKER/                    ← Docker, 7 tiers (01_absolute_basic → 07_expert)
│
├── DSA/                       ← Data structures & algorithms, 19 lessons + 38 quest problems
│   ├── curriculum/            ←   lists → linked lists → trees → graphs → sorting
│   ├── quest/                 ←   questions by difficulty (4 tiers) + answer stubs
│   └── resources/             ←   cheatsheet + links
│
├── OOP/                       ← Object-oriented Python, 6 lessons + 12 quest problems + solutions
│
├── DATABASE/                  ← Relational & non-relational databases, 12 lessons + 24 quests
│   ├── curriculum/            ←   SQLite (stdlib) → PostgreSQL → SQLAlchemy → NoSQL → capstones
│   ├── quest/                 ←   24 db_ problems, 4 tiers
│   └── resources/             ←   cheatsheet + links
│
├── API/                       ← Building & consuming APIs, 12 lessons + 24 quests
│   ├── curriculum/            ←   HTTP → requests → Flask → FastAPI → auth/webhooks → capstones
│   ├── quest/                 ←   24 api_ problems, 4 tiers
│   └── resources/             ←   cheatsheet + links
│
├── RESOURCES/                 ← Cross-module reference
│   ├── python_cheatsheet.md   ←   the Python one-pager
│   ├── sql_cheatsheet.md      ←   SQL + SQL-in-Python: 58 sections, machine-verified
│   ├── common_mistakes.md     ←   the classics, catalogued
│   ├── links.md               ←   master link list
│   └── book_notes/            ←   chapter summaries
│
├── quests/                    ← Piscine-style practice, 5 tiers (01_absolute_beginner → 05_challenges)
├── python-quest/              ← 126 questions + answers
├── gaps_i_need_to_cover/      ← Backend gap-closing study guide (SQL, APIs, auth, streaming)
└── useful_codes/ · tryout/ · random/ · TYPE-CONVERSION/
```

## How the Modules Work

Every deep-dive module (DSA, OOP, DATABASE, API) follows the same shape:

1. **`curriculum/NN_topic/`** — read `lecture.md` (first-principles, every code block runnable), then complete `exercises.py` (TODOs mapped to lecture parts; unfinished ones just print nothing, so run often). Compare with `solution.py` only after yours works.
2. **`quest/`** — practice problems by difficulty tier, each with a question spec and a starter stub in `quest/answers/`.
3. **`resources/`** — the module's cheatsheet and link list; keep it open while you work.

Each module's `README.md` has its curriculum table and study flow. Start with `CURRICULUM/` if you're new — everything else assumes it.

## Suggested Paths

| If you want... | Path |
|---|---|
| Python from zero | `CURRICULUM/` → `quests/` tiers in order |
| Backend engineering | `DATABASE/` → `API/` → `gaps_i_need_to_cover/` (the guide's 4-week plan) |
| Interview prep | `DSA/` quests (38 problems) → `python-quest/` |
| Systems & tooling | `DOCKER/` (7 tiers) |
| Reference while working | `RESOURCES/sql_cheatsheet.md` · `RESOURCES/python_cheatsheet.md` · each module's cheatsheet |

## Sources

[Net Ninja Python Playlist](https://www.youtube.com/playlist?list=PL4cUxeGkcC9idu6GZ8EU_5B6WpKTdYZbK) | Basics, data types, control flow, functions, file I/O, modules
[Python Crash Course 3e](https://nostarch.com/python-crash-course-3rd-edition) by Eric Matthes | Variables, lists, dicts, classes, testing, files, projects
[Official PCC Source Code](https://github.com/ehmatthes/pcc_3e) | Free companion code for every chapter
