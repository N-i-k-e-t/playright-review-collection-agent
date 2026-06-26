from __future__ import annotations

import asyncio
import os
from typing import Any

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse, StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models.base import Job
from app.services.job_service import JobService

router = APIRouter()


@router.post("", status_code=201)
async def create_job(url: str, plugin_name: str = "example_reviews", db: AsyncSession = Depends(get_db)) -> JSONResponse:
    service = JobService(db)
    job = await service.create_job(url=url, plugin_name=plugin_name)
    return JSONResponse(status_code=201, content={"job_id": job.id, "status": job.status})


@router.get("")
async def list_jobs(db: AsyncSession = Depends(get_db)) -> list[dict[str, Any]]:
    result = await db.execute(select(Job).order_by(Job.created_at.desc()))
    jobs = result.scalars().all()
    return [
        {
            "id": job.id,
            "plugin_name": job.plugin_name,
            "url": job.url,
            "status": job.status,
            "progress": job.progress,
            "worker_id": job.worker_id,
            "created_at": job.created_at.isoformat(),
        }
        for job in jobs
    ]


@router.post("/{job_id}/pause")
async def pause_job(job_id: int, db: AsyncSession = Depends(get_db)) -> dict[str, str]:
    service = JobService(db)
    await service.update_status(job_id, "paused")
    return {"status": "paused"}


@router.post("/{job_id}/resume")
async def resume_job(job_id: int, db: AsyncSession = Depends(get_db)) -> dict[str, str]:
    service = JobService(db)
    await service.update_status(job_id, "queued")
    return {"status": "queued"}


@router.post("/{job_id}/retry")
async def retry_job(job_id: int, db: AsyncSession = Depends(get_db)) -> dict[str, str]:
    service = JobService(db)
    await service.retry_job(job_id)
    return {"status": "retrying"}


@router.post("/{job_id}/cancel")
async def cancel_job(job_id: int, db: AsyncSession = Depends(get_db)) -> dict[str, str]:
    service = JobService(db)
    await service.update_status(job_id, "cancelled")
    return {"status": "cancelled"}


@router.get("/{job_id}/logs")
async def stream_logs(job_id: int, request: Request):
    channel = f"job:{job_id}:logs"

    async def event_generator():
        pubsub = None
        try:
            import redis.asyncio as redis

            client = redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379/0"))
            pubsub = client.pubsub()
            await pubsub.subscribe(channel)
            while True:
                if await request.is_disconnected():
                    break
                message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1)
                if message:
                    payload = message["data"]
                    yield f"data: {payload.decode()}\\n\\n"
                else:
                    await asyncio.sleep(0.1)
        finally:
            if pubsub is not None:
                await pubsub.close()

    return StreamingResponse(event_generator(), media_type="text/event-stream")
