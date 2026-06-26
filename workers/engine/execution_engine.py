from __future__ import annotations

import asyncio
import importlib
import inspect
import json
import logging
import os
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

import yaml

from workers.browser.manager import BrowserManager
from workers.engine.plugin_loader import PluginLoader
from workers.engine.workflow_runner import WorkflowRunner
from workers.normalizers.base_normalizer import BaseNormalizer
from workers.selectors.registry import SelectorRegistry
from workers.storage.pipeline import AsyncBatchPipeline


class ReviewSource(ABC):
    def __init__(self, plugin_dir: Path):
        self.plugin_dir = plugin_dir
        self.workflow = None
        self.selectors = None

    async def initialize(self) -> None:
        raise NotImplementedError

    async def validate(self) -> None:
        raise NotImplementedError

    async def prepare(self) -> None:
        raise NotImplementedError

    async def execute(self, browser_manager: Any, context: dict[str, Any] | None = None) -> Any:
        raise NotImplementedError

    async def extract(self, page: Any, selectors: dict[str, Any]) -> list[dict[str, Any]]:
        raise NotImplementedError

    async def normalize(self, items: list[dict[str, Any]]) -> list[dict[str, Any]]:
        raise NotImplementedError

    async def sync(self, records: list[dict[str, Any]]) -> list[dict[str, Any]]:
        raise NotImplementedError

    async def shutdown(self) -> None:
        raise NotImplementedError


class ExecutionEngine:
    def __init__(self, plugin_name: str, plugin_root: str | None = None):
        self.plugin_name = plugin_name
        self.plugin_root = Path(plugin_root or "plugins")
        self.loader = PluginLoader(str(self.plugin_root))
        self.logger = logging.getLogger("execution_engine")

    async def run(self, job_id: int | None = None, url: str | None = None) -> dict[str, Any]:
        plugin_module, _ = self.loader.load_plugin(self.plugin_name)
        plugin_cls = getattr(plugin_module, "Plugin")
        plugin = plugin_cls(plugin_dir=self.plugin_root / self.plugin_name)
        await plugin.initialize()
        await plugin.validate()
        await plugin.prepare()
        browser_manager = BrowserManager(headless=True)
        await browser_manager.start()
        try:
            result = await plugin.execute(browser_manager, {"job_id": job_id, "url": url})
            return {"status": "ok", "result": result}
        finally:
            await plugin.shutdown()
            await browser_manager.stop()

    async def sync(self) -> dict[str, Any]:
        plugin_module, _ = self.loader.load_plugin(self.plugin_name)
        plugin_cls = getattr(plugin_module, "Plugin")
        plugin = plugin_cls(plugin_dir=self.plugin_root / self.plugin_name)
        await plugin.initialize()
        await plugin.validate()
        await plugin.prepare()
        return {"status": "synced", "plugin": self.plugin_name}
