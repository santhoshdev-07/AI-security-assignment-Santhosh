import logging
from urllib.parse import urlparse
import requests
from app.config import (
    ALLOWED_HOSTS,
    CONNECT_TIMEOUT,
    DEFAULT_QUERY,
    MAX_RECORDS,
    MAX_RESPONSE_BYTES,
    OPEN_LIBRARY_URL,
    READ_TIMEOUT,
    USER_AGENT,
)

logger = logging.getLogger(__name__)

class ExternalAPIError(Exception):
    """Any failure talking to the external API."""

def _assert_allowed(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HOSTS:
        raise ExternalAPIError(f"Blocked request to unapproved URL: {url}")

def fetch_books(query: str = DEFAULT_QUERY, limit: int = MAX_RECORDS) -> list:
    _assert_allowed(OPEN_LIBRARY_URL)
    params = {
        "q": query,
        "limit": min(limit, MAX_RECORDS),
        "fields": "key,title,author_name,first_publish_year",
    }
    logger.info("External API request initiated")
    try:
        resp = requests.get(
            OPEN_LIBRARY_URL,
            params=params,
            headers={"User-Agent": USER_AGENT},
            timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            allow_redirects=False,        # don't follow untrusted redirects
        )
        resp.raise_for_status()
    except requests.exceptions.Timeout as e:
        logger.error("API request timed out")
        raise ExternalAPIError("External API timed out") from e
    except requests.exceptions.HTTPError as e:
        logger.error("External API returned an error status")
        raise ExternalAPIError("External API returned an error") from e
    except requests.exceptions.RequestException as e:
        logger.error("API connection failed")
        raise ExternalAPIError("API connection failed") from e

    if 300 <= resp.status_code < 400:
        raise ExternalAPIError("Unexpected redirect blocked")
    if len(resp.content) > MAX_RESPONSE_BYTES:
        raise ExternalAPIError("Response too large")

    try:
        data = resp.json()
    except ValueError as e:
        logger.error("API returned invalid JSON")
        raise ExternalAPIError("Invalid JSON from API") from e

    docs = data.get("docs") if isinstance(data, dict) else None
    if not isinstance(docs, list):
        raise ExternalAPIError("Unexpected JSON structure")

    logger.info("Received %d records", len(docs))
    return docs[:MAX_RECORDS]
