import logging
from pydantic import ValidationError
from app import database
from app.client import fetch_books
from app.models import parse_book

logger = logging.getLogger(__name__)

def sync_books(db_path: str | None = None) -> dict:
    database.init_db(db_path)
    raw_records = fetch_books()
    inserted = duplicates = invalid = 0
    for raw in raw_records:
        try:
            if not isinstance(raw, dict):
                raise ValueError("record is not an object")
            book = parse_book(raw)
        except (ValidationError, ValueError):
            invalid += 1
            logger.warning("Invalid record rejected")
            continue
        if database.insert_book(book, db_path):
            inserted += 1
        else:
            duplicates += 1
    logger.info("%d inserted", inserted)
    if duplicates:
        logger.warning("%d duplicate records skipped", duplicates)
    if invalid:
        logger.warning("%d invalid records rejected", invalid)
    return {"fetched": len(raw_records), "inserted": inserted,
            "duplicates_skipped": duplicates, "invalid_rejected": invalid}
