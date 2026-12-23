#!/usr/bin/env bash
# Build-time step: creates the database and loads the CSVs in data/.
# The loaded data is baked into the image, so startup is fast.
set -euo pipefail
cd "$(dirname "$0")/.."
source deploy/mariadb.sh
mariadb-install-db --no-defaults --datadir="$DATADIR" --auth-root-authentication-method=normal --skip-test-db >/dev/null
start_db
mariadb --no-defaults --socket="$SOCK" -uroot <<SQL
CREATE DATABASE IF NOT EXISTS FinSight;
CREATE USER IF NOT EXISTS 'loader'@'127.0.0.1' IDENTIFIED BY 'loader';
GRANT ALL ON FinSight.* TO 'loader'@'127.0.0.1';
CREATE USER IF NOT EXISTS 'finsight'@'127.0.0.1' IDENTIFIED BY 'finsight';
GRANT SELECT ON FinSight.* TO 'finsight'@'127.0.0.1';
FLUSH PRIVILEGES;
SQL
DB_HOST=127.0.0.1 DB_LOAD_USER=loader DB_LOAD_PASSWORD=loader python services/upload_csv.py
mariadb-admin --no-defaults --socket="$SOCK" -uroot shutdown
