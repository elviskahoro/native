#!/usr/bin/env bash
# One-command local run, inside the RWX sandbox (Chrome, Bombadil, bun, uv):
#   rwx sandbox exec -- bombadil/local.sh [healthy|counter|notifications|form|leak]
set -euo pipefail
cd "$(dirname "$0")/.."
mode="${1:-healthy}"
uv sync --frozen
uv run reflex init
uv run reflex export --frontend-only
sudo mkdir -p /srv
sudo unzip -qo frontend.zip -d /srv
rm -f frontend.zip
command -v caddy >/dev/null || { sudo apt-get update && sudo apt-get install -y --no-install-recommends caddy unzip; }
bombadil/serve.sh
bombadil/run.sh "${mode}"
