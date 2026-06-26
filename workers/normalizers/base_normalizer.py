from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime
import hashlib
import re
from typing import Any


class BaseNormalizer(ABC):
    @abstractmethod
    def normalize(self, data: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError

    @staticmethod
    def clean_text(value: str | None) -> str | None:
        if value is None:
            return None
        return re.sub(r"\s+", " ", value).strip()

    @staticmethod
    def parse_date(value: str | None) -> str | None:
        if not value:
            return None
        try:
            return datetime.fromisoformat(value).date().isoformat()
        except ValueError:
            return value

    @staticmethod
    def hash_payload(payload: dict[str, Any]) -> str:
        return hashlib.sha256(__import__("json").dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()
