#!/usr/bin/env bash
set -euo pipefail

if [ -z "${POSTGRES_MULTIPLE_DATABASES:-}" ]; then
  exit 0
fi

echo "Creating databases: ${POSTGRES_MULTIPLE_DATABASES}"
IFS=',' read -ra DBS <<< "${POSTGRES_MULTIPLE_DATABASES}"
for db in "${DBS[@]}"; do
  echo "  -> ${db}"
  psql -v ON_ERROR_STOP=1 --username "${POSTGRES_USER}" <<-EOSQL
    SELECT 'CREATE DATABASE ${db}' WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = '${db}')\gexec
EOSQL
done
