#!/bin/bash

set -e

export PYTHONPATH=/workspace:$PYTHONPATH
export PYTHONPATH=/workspace/grpc/account:$PYTHONPATH
export PYTHONPATH=/workspace/grpc/rag:$PYTHONPATH
export PYTHONPATH=/workspace/app:$PYTHONPATH

if [[ "${ALEMBIC_ENABLED}" == "true" ]]; then
  echo "Running alembic upgrade"
  alembic upgrade head
fi

if [[ "${MODE}" == "worker" ]]; then

  if [ "${CELERY_AUTO_SCALE,,}" = "true" ]; then
    AVAILABLE_CORES=$(nproc)
    MAX_WORKERS=${CELERY_MAX_WORKERS:-$AVAILABLE_CORES}
    MIN_WORKERS=${CELERY_MIN_WORKERS:-1}
    CONCURRENCY_OPTION="--autoscale=${MAX_WORKERS},${MIN_WORKERS}"
  else
    CONCURRENCY_OPTION="-c ${CELERY_WORKER_AMOUNT:-1}"
  fi
  exec celery -A app.celery_worker worker "$CONCURRENCY_OPTION" --loglevel "${LOG_LEVEL:-INFO}" \
    -Q "${CELERY_QUEUES:-dataset}"

elif [[ "${MODE}" == "beat" ]]; then
  exec celery -A app.celery_worker beat --loglevel ${LOG_LEVEL:-INFO}
else
  if [[ "${DEBUG}" == "true" ]]; then
    exec fastapi dev --host 0.0.0.0 --port "${APP_PORT:-80}"
  else
    exec uvicorn app.main:app --proxy-headers --host 0.0.0.0 --port "${APP_PORT:-80}" --workers "${APP_WORKERS:-4}"
  fi
fi