from datetime import datetime, timezone

from beanie import Document, Indexed
from pydantic import Field


class Company(Document):
    name: str
    slug: Indexed(str, unique=True)
    is_active: bool = True
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    class Settings:
        name = "companies"