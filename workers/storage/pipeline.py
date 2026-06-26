from __future__ import annotations

import hashlib
import json
from typing import Any

from sqlalchemy import insert, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.base import StructuredResult


class AsyncBatchPipeline:
    def __init__(self, db: AsyncSession, plugin_id: str, batch_size: int = 50):
        self.db = db
        self.plugin_id = plugin_id
        self.batch_size = batch_size

    @staticmethod
    def _hash_payload(payload: dict[str, Any]) -> str:
        return hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()

    async def upsert(self, records: list[dict[str, Any]]) -> list[dict[str, Any]]:
        results = []
        for chunk in [records[i:i + self.batch_size] for i in range(0, len(records), self.batch_size)]:
            for record in chunk:
                payload = record["payload"]
                content_hash = self._hash_payload(payload)
                source_record_id = str(record["source_record_id"])
                existing = await self.db.execute(select(StructuredResult).where(StructuredResult.plugin_id == self.plugin_id, StructuredResult.source_record_id == source_record_id))
                current = existing.scalar_one_or_none()
                if current and current.content_hash == content_hash:
                    continue
                stmt = insert(StructuredResult).values(
                    plugin_id=self.plugin_id,
                    source_record_id=source_record_id,
                    content_hash=content_hash,
                    payload=payload,
                    job_id=record.get("job_id"),
                )
                stmt = stmt.on_conflict_do_update(
                    index_elements=["plugin_id", "source_record_id"],
                    set_={"payload": payload, "content_hash": content_hash, "updated_at": __import__("datetime").datetime.utcnow()},
                )
                await self.db.execute(stmt)
                results.append({"source_record_id": source_record_id, "content_hash": content_hash, "status": "upserted"})
            await self.db.commit()
        return results
