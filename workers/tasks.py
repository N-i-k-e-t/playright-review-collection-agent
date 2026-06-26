from __future__ import annotations

import asyncio
import os

from celery import shared_task

from workers.engine.execution_engine import ExecutionEngine


@shared_task(name="workers.tasks.execute_job")
def execute_job(job_id: int, url: str, plugin_name: str) -> dict[str, object]:
    engine = ExecutionEngine(plugin_name=plugin_name)
    return asyncio.run(engine.run(job_id=job_id, url=url))


@shared_task(name="workers.tasks.retry_job")
def retry_job(job_id: int) -> dict[str, object]:
    return {"job_id": job_id, "status": "retrying"}


@shared_task(name="workers.tasks.sync_plugin")
def sync_plugin(plugin_name: str) -> dict[str, object]:
    engine = ExecutionEngine(plugin_name=plugin_name)
    return asyncio.run(engine.sync())
