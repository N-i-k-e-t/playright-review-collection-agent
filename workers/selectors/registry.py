from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from playwright.async_api import Page


class SelectorNotFoundError(RuntimeError):
    def __init__(self, name: str, context: dict[str, Any]):
        super().__init__(f"Selector '{name}' not found: {context}")
        self.name = name
        self.context = context


class SelectorRegistry:
    def __init__(self, page: Page, cache_file: str | None = None):
        self.page = page
        self.cache_file = Path(cache_file or os.getenv("SELECTOR_CACHE_FILE", ".selector_cache.json"))
        self.cache = self._load_cache()

    def _load_cache(self) -> dict[str, Any]:
        if self.cache_file.exists():
            return json.loads(self.cache_file.read_text(encoding="utf-8"))
        return {}

    def _save_cache(self) -> None:
        self.cache_file.write_text(json.dumps(self.cache, indent=2), encoding="utf-8")

    async def resolve(self, selector_name: str, selectors_map: dict[str, Any]) -> Any:
        if selector_name in self.cache:
            return self.cache[selector_name]
        target = selectors_map.get(selector_name)
        if not isinstance(target, dict):
            raise SelectorNotFoundError(selector_name, {"reason": "missing mapping"})
        strategies = [
            ("css", target.get("css")),
            ("xpath", target.get("xpath")),
            ("aria", target.get("aria")),
            ("text", target.get("text")),
        ]
        for strategy, value in strategies:
            if value:
                try:
                    if strategy == "css":
                        await self.page.locator(value).first.wait_for(timeout=3000)
                    elif strategy == "xpath":
                        await self.page.locator(f"xpath={value}").first.wait_for(timeout=3000)
                    elif strategy == "aria":
                        await self.page.get_by_role(value).first.wait_for(timeout=3000)
                    else:
                        await self.page.get_by_text(value).first.wait_for(timeout=3000)
                    self.cache[selector_name] = value
                    self._save_cache()
                    return value
                except Exception:
                    continue
        raise SelectorNotFoundError(selector_name, {"reason": "all strategies failed", "selectors_map": selectors_map})
