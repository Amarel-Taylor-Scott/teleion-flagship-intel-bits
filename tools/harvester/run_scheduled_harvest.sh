#!/usr/bin/env bash
# Lock-safe recurring runner for near_realtime_bit_harvester.py.
# Safe for cron or systemd user timers: deduplicates via bits-line / placed.json,
# honors Two-Places routing, and never prints secrets.
set -euo pipefail
HARV_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LANE_DIR="$(dirname "$HARV_DIR")"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
OUT_DIR="$HARV_DIR/runs/$STAMP"
mkdir -p "$OUT_DIR"

python3 "$HARV_DIR/near_realtime_bit_harvester.py" \
  --grid "$HARV_DIR/harvester_grid.json" \
  --out-dir "$OUT_DIR" \
  --gate-dir /home/username/agent-coordination/teleion_labs_direction/tools/intel \
  --by flagship-systems

if [ -s "$OUT_DIR/public_live.jsonl" ]; then
  wb bits later "$OUT_DIR/public_live.jsonl" --to live --first --slice 250
fi
if [ -s "$OUT_DIR/private_own.jsonl" ]; then
  wb bits later "$OUT_DIR/private_own.jsonl" --to private --first --slice 250
fi
echo "[$STAMP] Harvest complete: $OUT_DIR/harvest_receipt.json"
