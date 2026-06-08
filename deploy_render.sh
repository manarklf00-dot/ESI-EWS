#!/usr/bin/env bash
# Deploy ESI-EWS API to Render (requires GitHub repo + Render login)
set -euo pipefail
cd "$(dirname "$0")"

RENDER_BIN="${RENDER_BIN:-./render-bin}"
if [ ! -x "$RENDER_BIN" ] && command -v render &>/dev/null; then
  RENDER_BIN="render"
fi

OWNER_ID="tea-d8jb5o67r5hc73dn9d9g"
SERVICE_NAME="esi-ews-api"
REPO_URL="${GITHUB_REPO:-https://github.com/manarklf00-dot/ESI-EWS}"
CLI_CONFIG="${RENDER_CLI_CONFIG_PATH:-$HOME/.render/cli.yaml}"

echo "=== ESI-EWS Render Deploy ==="

# Auth check
if ! "$RENDER_BIN" whoami -o text &>/dev/null; then
  echo "Run: $RENDER_BIN login"
  exit 1
fi
echo "Render: $($RENDER_BIN whoami -o text 2>/dev/null | head -1)"

# Workspace
"$RENDER_BIN" workspace set "Manar's workspace" --confirm -o text &>/dev/null || true

# Git push (needs GitHub repo + gh auth)
if ! git remote get-url origin &>/dev/null; then
  git remote add origin "$REPO_URL.git" 2>/dev/null || git remote set-url origin "$REPO_URL.git"
fi

if ! git push -u origin main 2>/dev/null; then
  echo ""
  echo "GitHub push failed. Do this once:"
  echo "  1. Create repo: https://github.com/new  → name: esi-ews-api (public)"
  echo "  2. gh auth login   (code at https://github.com/login/device)"
  echo "  3. git push -u origin main"
  echo "  4. Re-run: ./deploy_render.sh"
  exit 1
fi

# API key from CLI config
API_KEY=$(grep '^    key: rnd_' "$CLI_CONFIG" | awk '{print $2}')
if [ -z "$API_KEY" ]; then
  echo "No Render API key in $CLI_CONFIG"
  exit 1
fi

# Check if service exists
EXISTING=$(curl -s "https://api.render.com/v1/services?name=$SERVICE_NAME" \
  -H "Authorization: Bearer $API_KEY" -H "Accept: application/json")

if echo "$EXISTING" | grep -q '"name"'; then
  SERVICE_ID=$(echo "$EXISTING" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d[0]['service']['id'] if d else '')" 2>/dev/null || true)
  echo "Service exists: $SERVICE_ID — triggering deploy..."
  curl -s -X POST "https://api.render.com/v1/services/${SERVICE_ID}/deploys" \
    -H "Authorization: Bearer $API_KEY" -H "Content-Type: application/json" \
    -d '{"clearCache":"do_not_clear"}' | python3 -m json.tool 2>/dev/null | head -15
else
  echo "Creating Render service..."
  curl -s -X POST "https://api.render.com/v1/services" \
    -H "Authorization: Bearer $API_KEY" -H "Content-Type: application/json" \
    -d "{
      \"type\": \"web_service\",
      \"name\": \"$SERVICE_NAME\",
      \"ownerId\": \"$OWNER_ID\",
      \"repo\": \"$REPO_URL\",
      \"branch\": \"main\",
      \"autoDeploy\": \"yes\",
      \"serviceDetails\": {
        \"runtime\": \"python\",
        \"plan\": \"free\",
        \"region\": \"frankfurt\",
        \"healthCheckPath\": \"/health\",
        \"envSpecificDetails\": {
          \"buildCommand\": \"pip install -r requirements.txt\",
          \"startCommand\": \"bash start.sh\"
        }
      }
    }" | python3 -m json.tool 2>/dev/null | head -25
fi

echo ""
echo "URL: https://esi-ews-api.onrender.com"
echo "Test (wait 3-5 min): curl https://esi-ews-api.onrender.com/health"
