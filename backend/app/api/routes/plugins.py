from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models.base import Plugin
from app.services.plugin_service import PluginService

router = APIRouter()


@router.get("")
async def list_plugins(db: AsyncSession = Depends(get_db)) -> list[dict[str, Any]]:
    result = await db.execute(select(Plugin).order_by(Plugin.created_at.desc()))
    plugins = result.scalars().all()
    return [
        {
            "id": plugin.id,
            "name": plugin.name,
            "version": plugin.version,
            "enabled": plugin.enabled,
            "installed": plugin.installed,
            "capabilities": plugin.capabilities,
        }
        for plugin in plugins
    ]


@router.post("/{name}/enable")
async def enable_plugin(name: str, db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    service = PluginService(db)
    plugin = await service.enable_plugin(name)
    return {"name": plugin.name, "enabled": plugin.enabled}


@router.post("/{name}/disable")
async def disable_plugin(name: str, db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    service = PluginService(db)
    plugin = await service.disable_plugin(name)
    return {"name": plugin.name, "enabled": plugin.enabled}
