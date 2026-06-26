from __future__ import annotations

import json
import yaml
from pathlib import Path
from typing import Any

from playwright.async_api import Page

from workers.engine.execution_engine import ReviewSource
from workers.extractors.base_extractor import BaseExtractor
from workers.normalizers.base_normalizer import BaseNormalizer
from plugins.example_reviews.extractor import ExampleReviewsExtractor
from plugins.example_reviews.normalizer import ExampleReviewsNormalizer
from plugins.example_reviews.validator import ReviewRecord


class Plugin(ReviewSource):
    def __init__(self, plugin_dir: Path):
        super().__init__(plugin_dir)
        self.extractor = ExampleReviewsExtractor()
        self.normalizer = ExampleReviewsNormalizer()
        self.workflow = yaml.safe_load((plugin_dir / "workflow.yaml").read_text(encoding="utf-8"))
        self.selectors = yaml.safe_load((plugin_dir / "selectors.yaml").read_text(encoding="utf-8"))

    async def initialize(self) -> None:
        return None

    async def validate(self) -> None:
        return None

    async def prepare(self) -> None:
        return None

    async def execute(self, browser_manager: Any, context: dict[str, Any] | None = None) -> Any:
        page = browser_manager.page
        assert page is not None
        await page.goto(context.get("url") or "https://example.com", wait_until="networkidle")
        await page.locator("body").wait_for(timeout=3000)
        return {"completed": True}

    async def extract(self, page: Page, selectors: dict[str, Any]) -> list[dict[str, Any]]:
        items = await self.extractor.extract(page, selectors)
        normalized = []
        for item in items:
            payload = self.normalizer.normalize(item["payload"])
            normalized.append({"source_record_id": item["source_record_id"], "payload": payload})
        return normalized

    async def normalize(self, items: list[dict[str, Any]]) -> list[dict[str, Any]]:
        return items

    async def sync(self, records: list[dict[str, Any]]) -> list[dict[str, Any]]:
        return records

    async def shutdown(self) -> None:
        return None

    async def store(self, records: list[dict[str, Any]]) -> None:
        return None
