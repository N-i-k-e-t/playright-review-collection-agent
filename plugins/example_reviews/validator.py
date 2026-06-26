from __future__ import annotations

from pydantic import BaseModel, Field


class ReviewRecord(BaseModel):
    text: str = Field(min_length=1)
    date: str | None = None
