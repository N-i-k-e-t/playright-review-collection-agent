from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class BaseExtractor(ABC):
    @abstractmethod
    async def extract(self, page, selectors: dict[str, Any]) -> list[dict[str, Any]]:
        raise NotImplementedError
