from __future__ import annotations

import importlib
import importlib.util
import sys
from pathlib import Path
from types import ModuleType
from typing import Any


class PluginLoader:
    def __init__(self, plugin_root: str | None = None):
        self.plugin_root = Path(plugin_root or "plugins")

    def load_plugin(self, plugin_name: str) -> tuple[ModuleType, str]:
        plugin_dir = self.plugin_root / plugin_name
        if not plugin_dir.exists():
            raise FileNotFoundError(f"Plugin '{plugin_name}' not found")
        plugin_path = plugin_dir / "__init__.py"
        if not plugin_path.exists():
            plugin_path = plugin_dir / "extractor.py"
        module_name = f"plugins.{plugin_name}"
        if module_name in sys.modules:
            return sys.modules[module_name], module_name
        spec = importlib.util.spec_from_file_location(module_name, plugin_path)
        if spec is None or spec.loader is None:
            raise ImportError(f"Unable to load plugin module from {plugin_path}")
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)
        return module, module_name
