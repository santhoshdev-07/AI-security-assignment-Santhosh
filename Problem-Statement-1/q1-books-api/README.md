# Secure Books API

A small, security-focused Python application. It fetches book data from the [Open Library API](https://openlibrary.org/dev/docs/api/search), validates it, stores it in a local **SQLite** database, and displays it. Everything runs with a single script: `run_sync.py`.

## Features

- Fetch books from Open Library, validate them, and save them in SQLite
- Print the saved books as a table in the terminal
- Skip duplicates, so running the script twice is harmless
- Reject invalid or malformed data before it reaches the database
- Optional REST API (FastAPI) to view the saved books
- Automated functional and security tests

## Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.10+ | Application logic |
| Requests | External API communication |
| Pydantic | Data validation |
| SQLite | Local database |
| FastAPI + Uvicorn | Optional REST API |
| Pytest | Testing |

## Project Structure

```
q1-books-api/
├── app/
│   ├── config.py      # fixed API URL, limits, timeouts, DB path
│   ├── models.py      # Pydantic validation
│   ├── database.py    # all SQL (parameterized queries only)
│   ├── client.py      # safe calls to the external API
│   ├── service.py     # fetch -> validate -> store
│   └── main.py        # optional FastAPI endpoints
├── tests/             # functional and security tests
├── run_sync.py        # run the project with this file
├── requirements.txt
└── README.md
```

## Setup

Open a terminal **inside the `q1-books-api` folder**, then run:

**Windows (PowerShell):**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

You only need to do this once. Next time, just activate the virtual environment again.

## Run the Project

With the virtual environment active, run:

```bash
python run_sync.py
```

What happens:

1. The SQLite database (`books.db`) is created if it does not exist
2. Books are fetched from the Open Library API
3. Each record is validated, and invalid ones are skipped
4. Valid books are saved, and duplicates are skipped
5. A summary and the saved books are printed as a table

Run the same command a second time and nothing new is added. The summary reports the books as `duplicates_skipped`.

The default search text comes from `DEFAULT_TITLE` in `app/config.py`. It can be changed with the `BOOKS_TITLE` environment variable.

## Run the Tests

```bash
pytest -v
```

The tests use a temporary database and mocked API responses, so they need no internet connection and do not touch your real data. They cover:

- SQL injection text treated as plain data
- Duplicate records not being stored twice
- Request timeouts handled gracefully
- Invalid JSON and unexpected structures rejected
- Records with missing titles or invalid years rejected
- Requests to unapproved URLs blocked

## View the Saved Data

```bash
python -c "import sqlite3; c=sqlite3.connect('books.db'); [print(r) for r in c.execute('SELECT id, title, author, publication_year FROM books')]"
```

You can also open `books.db` with [DB Browser for SQLite](https://sqlitebrowser.org/).

## Configuration

| Variable | Default | Description |
|---|---|---|
| `BOOKS_DB_PATH` | `books.db` | Location of the SQLite database file |
| `BOOKS_TITLE` | `python programming` | Default search text |

Example (PowerShell):

```powershell
$env:BOOKS_DB_PATH = "D:\data\books.db"
```

Other settings (fixed URL, allowed host, timeouts, response size, maximum records) are in `app/config.py` and `app/client.py`.

## Security Measures

I tried to cover the main ways this kind of app can go wrong. Here is what I added and where to find it.

| Problem | What I did about it | File |

| SQL injection | Every query uses `?` placeholders, so text is only ever treated as data, never as SQL | `database.py` |
| SSRF | The Open Library URL is hard-coded. It must be HTTPS, the host is checked against an allowed list, and redirects are not followed | `client.py`, `config.py` |
| Bad data from the API | Each book is checked with Pydantic before saving. A missing title or a silly year gets rejected | `models.py` |
| Broken API responses | If the JSON is invalid or not shaped the way I expect, the whole response is thrown away | `client.py` |
| API hanging or being slow | Connect and read timeouts, plus a cap on how big a response can be | `client.py` |
| Duplicates | `external_id` is `UNIQUE` and inserts use `ON CONFLICT DO NOTHING`, so running it twice is harmless | `database.py` |
| Oversized input | Result counts are capped, and API inputs have length limits | `main.py`, `client.py` |
| Leaking internals | Users only see a short generic error. The full details go to the logs | `main.py` |

Users cannot change which server the app contacts.

## Optional: REST API

The same saved data is also available through a small API:

```bash
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` to try the endpoints. The root address `/` has no page, so it shows `{"detail":"Not Found"}`.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/books?limit=50&offset=0` | Returns books already stored in SQLite |
| POST | `/books/sync` | Fetches from Open Library and stores the results |
| GET | `/health` | Returns the service health status |

Stop the server with `Ctrl + C`.
