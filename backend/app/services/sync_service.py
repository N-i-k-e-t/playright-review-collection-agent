from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.base import StructuredResult, SyncHistory


class SyncService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def run_sync(self, plugin_name: str, records: list[dict[str, Any]]) -> SyncHistory:
        latest = await self.db.execute(select(StructuredResult).where(StructuredResult.plugin_id == plugin_name))
        existing = {row.source_record_id: row.content_hash for row in latest.scalars().all()}
        upserted = 0
        for record in records:
            record_hash = record.get("content_hash")
            if existing.get(record.get("source_record_id")) != record_hash:
                upserted += 1
        summary = {"plugin_name": plugin_name, "records_seen": len(records), "upserted": upserted}
        sync_history = SyncHistory(plugin_name=plugin_name, summary=summary)
        self.db.add(sync_history)
        await self.db.commit()
        await self.db.refresh(sync_history)
        return sync_history
