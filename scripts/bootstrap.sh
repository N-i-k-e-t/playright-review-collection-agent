#!/usr/bin/env bash
set -euo pipefail
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r backend/requirements.txt pytest
python -m playwright install chromium
alembic upgrade head
python - <<'PY'
from app.database.session import engine
from app.models.base import Base
import asyncio
asyncio.run(engine.dispose())
PY
