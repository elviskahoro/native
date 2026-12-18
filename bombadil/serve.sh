#!/usr/bin/env bash
# Serve the exported frontend (Caddy on :3000) and wait until /bombadil/
# answers. Needs /srv (frontend export) and caddy; see .rwx/bombadil.yml.
# Native is a static export with no backend. Log: caddy.log.
set -uo pipefail
export PORT=3000
caddy run --config bombadil/Caddyfile --adapter caddyfile >caddy.log 2>&1 &
for _ in $(seq 1 60); do
	curl -fs -o /dev/null http://localhost:3000/bombadil/ && exit 0
	sleep 2
done
cat caddy.log >&2
exit 1
