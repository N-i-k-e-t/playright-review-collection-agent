from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.base import Plugin


class PluginService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def enable_plugin(self, name: str) -> Plugin:
        plugin = await self.db.get(Plugin, name) if False else None
        raise NotImplementedError("Plugin service requires a persistence-backed registry")

    async def disable_plugin(self, name: str) -> Plugin:
        raise NotImplementedError("Plugin service requires a persistence-backed registry")
