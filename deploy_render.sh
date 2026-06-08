#!/usr/bin/env bash
# Deploy ESI-EWS API to Render
set -euo pipefail
cd "$(dirname "$0")"

echo "=== ESI-EWS Render Deploy ==="

# Install Render CLI if missing
if ! command -v render &>/dev/null; then
  echo "Installing Render CLI..."
  ARCH=$(uname -m)
  case "$ARCH" in
    arm64) CLI_ARCH="darwin_arm64" ;;
    *) CLI_ARCH="darwin_amd64" ;;
  esac
  curl -fsSL "https://github.com/render-oss/cli/releases/download/v1.1.0/cli_1.1.0_${CLI_ARCH}.zip" -o /tmp/render-cli.zip
  unzip -qo /tmp/render-cli.zip -d /tmp/render-cli
  sudo mv "/tmp/render-cli/cli_v1.1.0" /usr/local/bin/render 2>/dev/null || mv "/tmp/render-cli/cli_v1.1.0" ./render-bin && export PATH="$PWD:$PATH"
  echo "Render CLI installed."
fi

# Check auth
if ! render whoami -o json &>/dev/null; then
  echo ""
  echo "Not logged in to Render. Run:"
  echo "  render login"
  echo ""
  echo "Then re-run: ./deploy_render.sh"
  exit 1
fi

echo "Logged in as: $(render whoami -o json 2>/dev/null | head -1 || render whoami)"

# Ensure git repo for blueprint
if [ ! -d .git ]; then
  git init
  git add -A
  git commit -m "ESI-EWS API for Render" || true
fi

echo "Launching Render blueprint..."
render blueprint apply render.yaml --confirm

echo ""
echo "=== Done ==="
echo "Service URL: https://esi-ews-api.onrender.com"
echo "Test: curl https://esi-ews-api.onrender.com/health"
echo ""
echo "First deploy takes ~3-5 min (pip install + data refresh)."
