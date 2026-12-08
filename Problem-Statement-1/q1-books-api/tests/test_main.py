from fastapi.testclient import TestClient

from app import main


def test_health_endpoint_is_available(monkeypatch):
    monkeypatch.setattr(main.database, "init_db", lambda: None)
    with TestClient(main.app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_list_books_route_remains_available(monkeypatch):
    expected_books = [{"id": 1, "title": "The Hobbit"}]
    monkeypatch.setattr(main.database, "init_db", lambda: None)
    monkeypatch.setattr(main.database, "list_books", lambda limit, offset: expected_books)

    with TestClient(main.app) as client:
        response = client.get("/books")

    assert response.status_code == 200
    assert response.json() == expected_books
