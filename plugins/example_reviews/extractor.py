from __future__ import annotations

from typing import Any

from playwright.async_api import Page

from workers.extractors.base_extractor import BaseExtractor


class ExampleReviewsExtractor(BaseExtractor):
    async def extract(self, page: Page, selectors: dict[str, Any]) -> list[dict[str, Any]]:
        cards = page.locator("article")
        results = []
        count = await cards.count()
        for index in range(count):
            card = cards.nth(index)
            text = await card.inner_text()
            results.append({"source_record_id": f"review-{index}", "payload": {"text": text}})
        return results
