# Problem Statement 1 - Run Guide

This folder contains five assignment answers. Questions 1–3 are runnable Python projects/scripts. Questions 4–5 are written responses in Markdown files.

## Folder layout

```text
Problem-Statement-1/
|-- requirements.txt                 # Python packages used by Q1 and Q2
|-- q1-books-api/                    # FastAPI book API and tests
|-- q2-student-scores/               # Fetch student scores and create a chart
|-- q3-csv-import/                   # Import users.csv into SQLite
|-- q4-complex-python-code.md        # Written answer for Question 4
`-- q5-complex-data_base-code-.md    # Written answer for Question 5
```

Run commands from the folder specified in each section. In PowerShell, check your current folder with `Get-Location`.

## 1. Set up Python

Use Python 3.10 or newer. The shared virtual environment and requirements file belong in this `Problem-Statement-1` folder. If your terminal is currently at the repository root (the folder containing `Problem-Statement-1`), enter:

```powershell
cd .\Problem-Statement-1
```

If your prompt already ends in `Problem-Statement-1`, do not run that `cd` command again. Create and activate the environment, then install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

The active environment is shown as `(.venv)` at the start of the PowerShell prompt. If PowerShell blocks activation, you can invoke the environment's Python directly instead:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

For macOS/Linux, run these from the `Problem-Statement-1` folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## 2. Q1 — Secure Books API

From the `Problem-Statement-1` folder, activate `.venv` as shown above, then enter the API project:

```powershell
cd .\q1-books-api
```

Start the API:

```powershell
python -m uvicorn app.main:app --reload
```

Keep this terminal open while using the API. Open the interactive API page at <http://127.0.0.1:8000/docs>. The root URL `/` is not an endpoint, so it returns `{"detail":"Not Found"}`; use one of the routes below instead.

| Method | URL | What it does |
|---|---|---|
| `GET` | `http://127.0.0.1:8000/books?limit=50&offset=0` | Lists books already saved in SQLite |
| `GET` | `http://127.0.0.1:8000/books/search?title=the%20hobbit` | Fetches books from Open Library by title, validates and saves them, then returns matching saved books |
| `GET` | `http://127.0.0.1:8000/books/local?title=the%20hobbit` | Searches only books already in SQLite |
| `POST` | `http://127.0.0.1:8000/books/sync` | Fetches books from the configured external API and saves them |
| `GET` | `http://127.0.0.1:8000/health` | Returns the service health status |

Use `/books/search?title=...` to fetch books by title, validate and save them, then return matching saved records. This route contacts Open Library and requires internet access. `/books/local?title=...` searches the database only. The SQLite database is `q1-books-api/books.db`.

Run the test suite from `q1-books-api`:

```powershell
python -m pytest -v
```

## 3. Q2 — Student scores and chart

The script fetches JSON over HTTP. The included `students.json` is a local sample, so start a small web server in one PowerShell terminal. From `Problem-Statement-1`:

```powershell
cd .\q2-student-scores
python -m http.server 8001
```

Leave that terminal running. In a second terminal, activate the same environment if needed, enter the Q2 folder, and run the script with the sample URL:

```powershell
cd .\Problem-Statement-1
.\.venv\Scripts\Activate.ps1
cd .\q2-student-scores
python .\student_scores.py http://localhost:8001/students.json
```

The script prints the average score, displays a chart, and saves `scores_chart.png` in `q2-student-scores`. If your terminal is already in `Problem-Statement-1`, omit the first `cd .\Problem-Statement-1` line. Port `8001` avoids a clash with the books API, which uses port `8000`.

## 4. Q3 — CSV to SQLite

From the `Problem-Statement-1` folder, run:

```powershell
cd .\q3-csv-import
python .\csv_to_db.py
```

The script reads `users.csv`, creates or updates `users.db`, skips invalid rows and duplicate email addresses, and prints the imported users. Run it from this folder because the script expects the CSV and database files in its current directory.

## 5. Written responses

- Question 4: open [`q4-complex-python-code.md`](./q4-complex-python-code.md).
- Question 5: open [`q5-complex-data_base-code-.md`](./q5-complex-data_base-code-.md).

## Common issues

- **`requirements.txt` not found:** move to `Problem-Statement-1` before installing, or pass its path to pip.
- **`source` is not recognized:** `source` is for macOS/Linux shells. In Windows PowerShell, use `..\.venv\Scripts\Activate.ps1` from a subfolder, or `\.venv\Scripts\Activate.ps1` from `Problem-Statement-1`.
- **Pydantic import error while starting Q1:** from `Problem-Statement-1` with `.venv` active, run `python -m pip install --force-reinstall --no-cache-dir -r requirements.txt` to reinstall the pinned packages and their compiled components.
- **`{"detail":"Not Found"}` in the browser:** open `/docs` or a listed API route. The API does not define a `/` route.
- **Address already in use:** stop the other local server with `Ctrl+C`, or use a different port. Q2's example uses port `8001`.
