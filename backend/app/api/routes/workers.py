from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models.base import Worker

router = APIRouter()


@router.get("")
async def list_workers(db: AsyncSession = Depends(get_db)) -> list[dict[str, Any]]:
    result = await db.execute(select(Worker).order_by(Worker.last_heartbeat.desc()))
    workers = result.scalars().all()
    return [
        {
            "id": worker.id,
            "worker_name": worker.worker_name,
            "hostname": worker.hostname,
            "status": worker.status,
            "active_job_id": worker.active_job_id,
            "last_heartbeat": worker.last_heartbeat.isoformat(),
            "cpu_usage": worker.cpu_usage,
            "memory_usage": worker.memory_usage,
        }
        for worker in workers
    ]
