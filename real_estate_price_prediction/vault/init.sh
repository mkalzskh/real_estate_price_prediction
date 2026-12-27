#!/bin/sh
set -eu

# KV v2 secret with DB connection parameters for the real estate app.
printf %s "$DB_PASSWORD" | vault kv put secret/realestate/db \
  host=db \
  port=5432 \
  dbname=realestate \
  user=realestate \
  password=-

# Policy: only read this one path.
vault policy write realestate-read - <<'POLICY'
path "secret/data/realestate/db" {
  capabilities = ["read"]
}
POLICY

# Short-lived token for API and listener (no default policy).
vault token create -no-default-policy -policy=realestate-read -ttl=24h -field=token > /tokens/reader
chmod 400 /tokens/reader
# App runs as non-root in some setups; make readable by container user if needed.
chown 10001 /tokens/reader 2>/dev/null || true
