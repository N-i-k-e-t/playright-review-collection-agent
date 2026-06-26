from __future__ import annotations

import random
import time
from typing import Any

from playwright.async_api import Page
from tenacity import retry, stop_after_attempt, wait_random


class BrowserStealth:
    def __init__(self, user_agents: list[str] | None = None):
        self.user_agents = user_agents or [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15",
        ]

    async def apply(self, page: Page) -> None:
        await page.add_init_script(
            """
            Object.defineProperty(navigator, 'webdriver', {get: () => false});
            window.navigator.chrome = { runtime: {} };
            """
        )
        width = random.randint(1280, 1600)
        height = random.randint(720, 1200)
        await page.set_viewport_size({"width": width, "height": height})
        user_agent = random.choice(self.user_agents)
        await page.set_extra_http_headers({"User-Agent": user_agent})

    @staticmethod
    async def delay() -> None:
        await BrowserStealth._sleep_with_jitter()

    @staticmethod
    @retry(stop=stop_after_attempt(3), wait=wait_random(min=0.5, max=2.0), reraise=True)
    async def _sleep_with_jitter() -> None:
        time.sleep(random.uniform(1.0, 3.0))
