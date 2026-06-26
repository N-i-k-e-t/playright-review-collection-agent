from __future__ import annotations

from fastapi import APIRouter
from prometheus_client import CollectorRegistry, Counter, Gauge, generate_latest
from fastapi.responses import Response

router = APIRouter()

registry = CollectorRegistry(auto_describe=True)
job_counter = Counter("automation_jobs_total", "Total jobs", registry=registry)
gauge = Gauge("automation_active_jobs", "Active jobs", registry=registry)


@router.get("")
async def metrics() -> Response:
    gauge.set(1)
    return Response(generate_latest(registry), media_type="text/plain")
