#!/usr/bin/env bash
set -euo pipefail
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
  -v app_password="$OPSPILOT_APP_PASSWORD" <<'SQL'
CREATE ROLE opspilot_app LOGIN PASSWORD :'app_password';
REVOKE ALL ON DATABASE opspilot FROM PUBLIC;
GRANT CONNECT ON DATABASE opspilot TO opspilot_app;
REVOKE ALL ON SCHEMA public FROM PUBLIC;
ALTER SCHEMA public OWNER TO opspilot_app;
SQL
