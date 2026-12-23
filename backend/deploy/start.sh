#!/usr/bin/env bash
# Container start: MariaDB in the background, then the API on port 7860.
set -euo pipefail
cd "$(dirname "$0")/.."
source deploy/mariadb.sh
start_db
export DB_HOST=127.0.0.1 DB_USER=finsight DB_PASSWORD=finsight DB_NAME=FinSight
exec uvicorn main:app --host 0.0.0.0 --port "${PORT:-7860}"
