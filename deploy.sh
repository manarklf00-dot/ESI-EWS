#!/usr/bin/env bash
# Jury-ready deploy: refresh real data → export → build (hybrid API+static) → Cloudflare
set -euo pipefail
cd "$(dirname "$0")"
PY="${PY:-../sfai/.venv/bin/python}"

echo "=== 1/4 Refresh real data ==="
"$PY" refresh_data.py

echo "=== 2/4 Build frontend (API fallback to static) ==="
cd frontend
NEXT_PUBLIC_STATIC_DEPLOY=false \
  NEXT_PUBLIC_API_URL="${NEXT_PUBLIC_API_URL:-https://esi-ews-api.onrender.com}" \
  npm run build
cd ..

echo "=== 3/4 Deploy to Cloudflare ==="
wrangler pages deploy frontend/out --project-name=esi-ews --commit-dirty=true

echo "=== 4/4 Done ==="
echo "Live: https://esi-ews.pages.dev"
echo "Examiner guide: https://esi-ews.pages.dev/guide/"
