#!/usr/bin/env bash
# Run as the VPS deploy login (root).
set -euo pipefail
cd /opt/breakout-scheduler
uv pip install --python .venv/bin/python -r pyproject.toml
.venv/bin/python -c 'import pywebpush, ortools'

# Take the final snapshot with the writer stopped, then migrate as the app user.
systemctl stop breakout-scheduler.service
systemd-run --quiet --wait --pipe --collect --uid=breakout-scheduler \
  --working-directory="$PWD" -p EnvironmentFile=/etc/breakout-scheduler.env \
  -p UMask=0077 "$PWD/.venv/bin/python" scripts/migrate.py
systemctl start breakout-scheduler.service
curl -fsS --retry 45 --retry-all-errors --retry-delay 2 --retry-max-time 90 \
  --max-time 2 http://127.0.0.1:8000/healthz
systemctl is-active --quiet breakout-scheduler.service
