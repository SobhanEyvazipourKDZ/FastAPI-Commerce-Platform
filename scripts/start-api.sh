#!/usr/bin/env bash
set -euo pipefail

# Apply pending migrations before serving traffic.
alembic upgrade head

if [ "${ENVIRONMENT:-development}" = "development" ]; then
    exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
else
    exec gunicorn app.main:app \
        --worker-class uvicorn.workers.UvicornWorker \
        --workers "${WEB_CONCURRENCY:-4}" \
        --bind 0.0.0.0:8000 \
        --timeout 60
fi
