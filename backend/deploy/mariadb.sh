#!/usr/bin/env bash
# Starts a private MariaDB inside the container (no root needed).
set -euo pipefail
DATADIR="${MYSQL_DATADIR:-$HOME/mysql}"
SOCK="$HOME/mysqld.sock"
start_db() {
  mariadbd --no-defaults --datadir="$DATADIR" --socket="$SOCK" \
    --pid-file="$HOME/mysqld.pid" --log-error="$HOME/mysqld.err" \
    --bind-address=127.0.0.1 --port=3306 --skip-name-resolve \
    --innodb-buffer-pool-size=256M &
  for i in $(seq 1 60); do
    if mariadb-admin --no-defaults --socket="$SOCK" -uroot ping >/dev/null 2>&1; then return 0; fi
    sleep 1
  done
  echo "MariaDB did not start"; cat "$HOME/mysqld.err" || true; exit 1
}
