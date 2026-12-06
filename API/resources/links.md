# 📚 API Learning Resources

Curated, time-tested resources for every topic in `API/curriculum/`. Each lesson also links its own topic-specific resources inline — this file is the consolidated master list.

## Official Docs — the Source of Truth
- [Python `http.server`](https://docs.python.org/3/library/http.server.html) — lessons 01, 02, 05, 12
- [Python `urllib.request`](https://docs.python.org/3/library/urllib.request.html) / [`urllib.parse`](https://docs.python.org/3/library/urllib.parse.html) — the stdlib client and URL tools
- [Python `hmac`](https://docs.python.org/3/library/hmac.html) / [`base64`](https://docs.python.org/3/library/base64.html) — lessons 08, 11
- [requests — quickstart](https://requests.readthedocs.io/en/latest/user/quickstart/) · [advanced (sessions, timeouts)](https://requests.readthedocs.io/en/latest/user/advanced/) — lessons 03, 04, 10
- [Flask — quickstart](https://flask.palletsprojects.com/en/stable/quickstart/) · [testing](https://flask.palletsprojects.com/en/stable/testing/) — lesson 06
- [FastAPI — tutorial](https://fastapi.tiangolo.com/tutorial/) · [Pydantic — models](https://docs.pydantic.dev/latest/concepts/models/) — lesson 07
- [MDN — HTTP overview](https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview) · [methods](https://developer.mozilla.org/en-US/docs/Web/HTTP/Methods) · [status](https://developer.mozilla.org/en-US/docs/Web/HTTP/Status) · [caching/ETag](https://developer.mozilla.org/en-US/docs/Web/HTTP/Caching) · [MIME types](https://developer.mozilla.org/en-US/docs/Web/HTTP/MIME_types) — lesson 02 and the reference for everything

## Standards & Security
- [RFC 9457 — Problem Details](https://www.rfc-editor.org/rfc/rfc9457) — the error envelope standard (lesson 09)
- [OWASP — Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html) — lesson 08
- [JWT.io — introduction](https://jwt.io/introduction) — the token standard's own walkthrough (lesson 08)
- [Stripe — webhook signatures](https://docs.stripe.com/webhooks#verify-manually) — the signature scheme, in production (lesson 11)
- [GitHub — validating webhook deliveries](https://docs.github.com/en/webhooks/using-webhooks/validating-webhook-deliveries) — the same pattern, another provider
- [Stripe — idempotency keys](https://stripe.com/docs/idempotency-keys) · [retries](https://docs.stripe.com/api/idempotent_requests) — lessons 09, 10
- [Google SRE — handling overload](https://sre.google/book/chapter-handling-overload/) — when retries help, when they kill (lesson 10)

## YouTube — Time-Tested Channels
- [Fireship — APIs Explained](https://www.youtube.com/watch?v=-MTSQjw5DrM) — the lesson 01 map in 100 seconds
- [Hussein Nasser — HTTP fundamentals](https://www.youtube.com/watch?v=0ECTd_Xe_fM) — the wire, at speed (lesson 02)
- [Corey Schafer — requests](https://www.youtube.com/watch?v=tb8gHvYlCFs) — lesson 03
- [Corey Schafer — Flask series](https://www.youtube.com/watch?v=MwZwr5Tvylw) — lesson 06
- [Computerphile — JWTs](https://www.youtube.com/watch?v=927ly57jVqI) — lesson 08
- [FastAPI — official channel](https://www.youtube.com/@FastAPIYouTube) — lesson 07

## Articles & Practice
- [Real Python — API integration](https://realpython.com/api-integration-in-python/)
- [Real Python — Flask tutorials](https://realpython.com/tutorials/flask/) · [FastAPI basics](https://realpython.com/courses/python-fastapi-basics/)
- [JSONPlaceholder](https://jsonplaceholder.typicode.com/) — the free fake API used throughout (real HTTP, no key)
- [GitHub REST API — getting started](https://docs.github.com/en/rest/using-the-rest-api/getting-started-with-the-rest-api) — a real contract, read like a document
- [public-apis directory](https://github.com/public-apis/public-apis) — hundreds of APIs to practice consuming

## In This Repo
- [`CURRICULUM/14_apis_requests`](../CURRICULUM/14_apis_requests/) — the root folder's one-page taste of this topic
- [`DATABASE/`](../DATABASE/) — APIs grow databases: the REST-to-SQL patterns live in `RESOURCES/sql_cheatsheet.md` §39–43
- [`API/quest/questions/`](../quest/questions/) — 24 original problems, four difficulty tiers
