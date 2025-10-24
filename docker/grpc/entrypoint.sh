#!/bin/bash

set -e

export PYTHONPATH=/workspace:$PYTHONPATH
export PYTHONPATH=/workspace/grpc/account:$PYTHONPATH
export PYTHONPATH=/workspace/grpc/rag:$PYTHONPATH
export PYTHONPATH=/workspace/app:$PYTHONPATH

exec python -m app.grpc_services.grpc_server
