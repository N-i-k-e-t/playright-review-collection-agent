from __future__ import annotations

import asyncio
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any

import yaml
from playwright.async_api import Page

from workers.selectors.registry import SelectorNotFoundError, SelectorRegistry


class WorkflowRunner:
    def __init__(self, page: Page, plugin_dir: Path, selectors_map: dict[str, Any]):
        self.page = page
        self.plugin_dir = plugin_dir
        self.selectors_map = selectors_map
        self.logger = logging.getLogger("workflow_runner")

    async def run(self, workflow: dict[str, Any], plugin: Any) -> list[dict[str, Any]]:
        result_rows: list[dict[str, Any]] = []
        for step in workflow.get("steps", []):
            action = step.get("action")
            target = step.get("target")
            value = step.get("value")
            retry = int(step.get("retry", 3))
            timeout = int(step.get("timeout", 30000))
            self.logger.debug("%s %s", datetime.utcnow().isoformat(), step)
            if action == "open_url":
                await self.page.goto(target, wait_until="networkidle")
            elif action == "wait_selector":
                selector = await self._resolve_selector(target)
                await self.page.locator(selector).first.wait_for(timeout=timeout)
            elif action == "click":
                selector = await self._resolve_selector(target)
                await self.page.locator(selector).first.click(timeout=timeout)
            elif action == "type":
                selector = await self._resolve_selector(target)
                await self.page.locator(selector).first.fill(value or "")
            elif action == "hover":
                selector = await self._resolve_selector(target)
                await self.page.locator(selector).first.hover()
            elif action == "scroll":
                await self.page.mouse.wheel(0, 800)
            elif action == "evaluate":
                await self.page.evaluate(value or "")
            elif action == "extract":
                rows = await plugin.extract(self.page, self.selectors_map)
                result_rows.extend(rows)
            elif action == "store":
                await plugin.store(result_rows)
            elif action == "paginate":
                await self.page.locator("text=Next").first.click(timeout=timeout)
            elif action == "repeat_until":
                break
            else:
                raise ValueError(f"Unsupported action: {action}")
        return result_rows

    async def _resolve_selector(self, selector_name: str) -> str:
        registry = SelectorRegistry(self.page)
        return await registry.resolve(selector_name, self.selectors_map)
