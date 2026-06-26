from __future__ import annotations

from pathlib import Path

from playwright.async_api import BrowserContext


class SessionManager:
    def __init__(self, context: BrowserContext, storage_path: str | None = None):
        self.context = context
        self.storage_path = Path(storage_path or ".playwright_state.json")

    async def save_state(self) -> None:
        state = await self.context.storage_state(path=str(self.storage_path))
        return None

    async def restore_state(self) -> None:
        if self.storage_path.exists():
            await self.context.add_cookies([])
