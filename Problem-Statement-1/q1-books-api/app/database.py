import logging
import sqlite3
from contextlib import contextmanager
from app.config import DB_PATH
from app.models import Book
    
logger = logging.getLogger(__name__)

SCHEMA = """
CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY,
    external_id TEXT UNIQUE NOT NULL,
    title TEXT NOT NULL CHECK (length(title) > 0),
    author TEXT,
    publication_year INTEGER
);
"""

@contextmanager
def get_conn(db_path: str | None = None):
    conn = sqlite3.connect(db_path or DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def init_db(db_path: str | None = None) -> None:
    with get_conn(db_path) as conn:
        conn.execute(SCHEMA)

def insert_book(book: Book, db_path: str | None = None) -> bool:
    """Returns True if inserted, False if it was a duplicate."""
    with get_conn(db_path) as conn:
        cur = conn.execute(
            """INSERT INTO books (external_id, title, author, publication_year)
               VALUES (?, ?, ?, ?)
               ON CONFLICT(external_id) DO NOTHING""",
            (book.external_id, book.title, book.author, book.publication_year),
        )
        return cur.rowcount == 1

def list_books(limit: int = 50, offset: int = 0, db_path: str | None = None):
    with get_conn(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM books ORDER BY id LIMIT ? OFFSET ?", (limit, offset)
        ).fetchall()
        return [dict(r) for r in rows]
