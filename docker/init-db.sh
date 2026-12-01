#!/bin/sh
# Run once by the PostgreSQL image on an empty volume.
# The application gets its own NON-superuser account, which limits what the
# intentional SQL injection can reach.
set -e
psql -v ON_ERROR_STOP=1 -v pw="$DB_PASSWORD" --username "${POSTGRES_USER:-postgres}" --dbname postgres <<'SQL'
CREATE ROLE helpdesk LOGIN PASSWORD :'pw';
CREATE DATABASE helpdesk OWNER helpdesk;
CREATE DATABASE helpdesk_test OWNER helpdesk;
SQL
