from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.base import Job
from workers.celery_app import celery_app


class JobService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_job(self, *, url: str, plugin_name: str) -> Job:
        job = Job(plugin_name=plugin_name, url=url, status="queued")
        self.db.add(job)
        await self.db.commit()
        await self.db.refresh(job)
        celery_app.send_task("workers.tasks.execute_job", args=[job.id, url, plugin_name])
        return job

    async def update_status(self, job_id: int, status: str) -> None:
        job = await self.db.get(Job, job_id)
        if job is None:
            raise ValueError("Job not found")
        job.status = status
        await self.db.commit()

    async def retry_job(self, job_id: int) -> None:
        job = await self.db.get(Job, job_id)
        if job is None:
            raise ValueError("Job not found")
        job.retries += 1
        job.status = "queued"
        await self.db.commit()
        celery_app.send_task("workers.tasks.retry_job", args=[job_id])
