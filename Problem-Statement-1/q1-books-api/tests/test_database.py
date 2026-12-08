import pytest
from app import database
from app.models import Book

@pytest.fixture
def db(tmp_path):
    path = str(tmp_path / "test.db")
    database.init_db(path)
    return path

def test_duplicates_prevented(db):
    b = Book(external_id="OL1W", title="Dup Book")
    assert database.insert_book(b, db) is True
    assert database.insert_book(b, db) is False
    assert len(database.list_books(db_path=db)) == 1
