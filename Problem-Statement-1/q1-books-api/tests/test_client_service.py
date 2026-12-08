import pytest, requests
from unittest.mock import patch, MagicMock
from app import client, service, database
from app.client import ExternalAPIError

def mock_resp(json_data=None, status=200, bad_json=False, content=b"{}"):
    r = MagicMock()
    r.status_code = status
    r.content = content
    r.raise_for_status = MagicMock()
    if bad_json:
        r.json.side_effect = ValueError("bad json")
    else:
        r.json.return_value = json_data
    return r

@patch("app.client.requests.get")
def test_default_query_is_sent_to_the_fixed_url(mock_get):
    mock_get.return_value = mock_resp({"docs": []})

    assert client.fetch_books() == []

    args, kwargs = mock_get.call_args
    assert args == ("https://openlibrary.org/search.json",)
    assert kwargs["params"] == {
        "q": "python programming",
        "limit": 50,
        "fields": "key,title,author_name,first_publish_year",
    }
    assert kwargs["allow_redirects"] is False
    assert kwargs["timeout"] == (client.CONNECT_TIMEOUT, client.READ_TIMEOUT)

@patch("app.client.requests.get", side_effect=requests.exceptions.Timeout)
def test_timeout_handled(_):
    with pytest.raises(ExternalAPIError):
        client.fetch_books()

@patch("app.client.requests.get")
def test_invalid_json_rejected(mock_get):
    mock_get.return_value = mock_resp(bad_json=True)
    with pytest.raises(ExternalAPIError):
        client.fetch_books()

@patch("app.client.requests.get")
def test_unexpected_structure_rejected(mock_get):
    mock_get.return_value = mock_resp({"unexpected": []})
    with pytest.raises(ExternalAPIError):
        client.fetch_books()

@patch("app.client.requests.get")
def test_redirect_blocked(mock_get):
    mock_get.return_value = mock_resp({"docs": []}, status=302)
    with pytest.raises(ExternalAPIError):
        client.fetch_books()

def test_unapproved_url_blocked():
    with pytest.raises(ExternalAPIError):
        client._assert_allowed("http://internal-server/")
    with pytest.raises(ExternalAPIError):
        client._assert_allowed("https://evil.example.com/")

@patch("app.service.fetch_books")
def test_invalid_records_rejected_valid_stored(mock_fetch, tmp_path):
    mock_fetch.return_value = [
        {"key": "/works/OL1W", "title": "Good Book", "author_name": ["A"], "first_publish_year": 2001},
        {"key": "/works/OL2W", "title": "", "author_name": None, "first_publish_year": 2001},
        {"key": "/works/OL3W", "title": "Bad Year", "first_publish_year": "unknown"},
        {"key": "/works/OL4W", "first_publish_year": 1999},          # missing title
    ]
    db = str(tmp_path / "t.db")
    result = service.sync_books(db_path=db)
    assert result["inserted"] == 1
    assert result["invalid_rejected"] == 3

@patch("app.service.fetch_books")
def test_sync_twice_no_duplicates(mock_fetch, tmp_path):
    mock_fetch.return_value = [{"key": "/works/OL1W", "title": "Once", "first_publish_year": 2000}]
    db = str(tmp_path / "t.db")
    service.sync_books(db_path=db)
    r2 = service.sync_books(db_path=db)
    assert r2["inserted"] == 0 and r2["duplicates_skipped"] == 1
    assert len(database.list_books(db_path=db)) == 1

