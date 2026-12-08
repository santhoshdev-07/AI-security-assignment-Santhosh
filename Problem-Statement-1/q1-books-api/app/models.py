from pydantic import BaseModel, Field, field_validator

class Book(BaseModel):
    external_id: str = Field(min_length=1, max_length=100)
    title: str = Field(min_length=1, max_length=500)
    author: str | None = Field(default=None, max_length=500)
    publication_year: int | None = Field(default=None, ge=0, le=2100)

    @field_validator("title", "author", mode="before")
    @classmethod
    def strip_text(cls, v):
        return v.strip() if isinstance(v, str) else v

def parse_book(raw: dict) -> Book:
    """Map a raw Open Library record to a validated Book.
    Raises pydantic.ValidationError if it breaks our rules."""
    authors = raw.get("author_name")
    author = ", ".join(authors) if isinstance(authors, list) and authors else None
    return Book(
        external_id=raw.get("key"),
        title=raw.get("title"),
        author=author,
        publication_year=raw.get("first_publish_year"),
    )