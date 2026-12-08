import os

# Fixed, trusted destination. Users can never change this (SSRF prevention).
OPEN_LIBRARY_URL = "https://openlibrary.org/search.json"
ALLOWED_HOSTS = {"openlibrary.org"}

DB_PATH = os.getenv("BOOKS_DB_PATH", "books.db")
DEFAULT_QUERY = os.getenv("BOOKS_QUERY", "python programming")
MAX_RECORDS = 50
CONNECT_TIMEOUT = 3
READ_TIMEOUT = 10
MAX_RESPONSE_BYTES = 1_000_000   # 1 MB cap
USER_AGENT = "SecureBooksAPI/1.0 (assessment project)"
