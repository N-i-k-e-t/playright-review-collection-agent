from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models.base import StructuredResult

router = APIRouter()


@router.get("")
async def list_results(
    plugin_name: str | None = None,
    job_id: int | None = None,
    db: AsyncSession = Depends(get_db),
) -> list[dict[str, Any]]:
    query = select(StructuredResult)
    if plugin_name:
        query = query.where(StructuredResult.plugin_id == plugin_name)
    if job_id is not None:
        query = query.where(StructuredResult.job_id == job_id)
    result = await db.execute(query.order_by(StructuredResult.created_at.desc()))
    rows = result.scalars().all()
    return [
        {
            "id": row.id,
            "plugin_id": row.plugin_id,
            "source_record_id": row.source_record_id,
            "content_hash": row.content_hash,
            "payload": row.payload,
            "created_at": row.created_at.isoformat(),
        }
        for row in rows
    ]


@router.get("/export")
async def export_results(format: str = "json", db: AsyncSession = Depends(get_db)) -> StreamingResponse:
    result = await db.execute(select(StructuredResult).order_by(StructuredResult.created_at.desc()))
    rows = result.scalars().all()
    if format == "csv":
        import csv
        import io

        buffer = io.StringIO()
        writer = csv.DictWriter(buffer, fieldnames=["id", "plugin_id", "source_record_id", "payload"])
        writer.writeheader()
        for row in rows:
            writer.writerow({"id": row.id, "plugin_id": row.plugin_id, "source_record_id": row.source_record_id, "payload": row.payload})
        buffer.seek(0)
        return StreamingResponse(iter([buffer.getvalue()]), media_type="text/csv")
    return StreamingResponse(iter([__import__("json").dumps([{"id": row.id, "payload": row.payload} for row in rows])]), media_type="application/json")
