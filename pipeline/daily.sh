#!/bin/bash
# Daily update: runs the whole pipeline once, adding new data to what is already cached.
#   - fetch_all.py downloads only new bills/files and refreshes bills still in progress (stages, reports)
#   - ocr.py reads only scanned bills not read before, with a small daily spending cap
#   - summarize.py writes AI summaries (OpenAI) only for rewritten paragraphs not summarised before, with a cap
#   - every later step rebuilds its output from the cache; nothing already downloaded is fetched again
# Scheduled by launchd every day at 12:00 (ops/com.codicil.daily.plist). Run by hand: pipeline/daily.sh
# Dry run (print the steps only):  DRY_RUN=1 pipeline/daily.sh
# Settings: OCR_DAILY_USD (default 0.50), AI_DAILY_USD (default 0.30), SINCE (default 2025-01), PYTHON
set -u
cd "$(dirname "$0")/.." || exit 1
export PATH="/opt/anaconda3/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:${PATH:-}"
PY="${PYTHON:-$(command -v python3)}"
SINCE="${SINCE:-2025-01}"
OCR_DAILY_USD="${OCR_DAILY_USD:-0.50}"
AI_DAILY_USD="${AI_DAILY_USD:-0.30}"
LOGDIR="data/raw/logs"; mkdir -p "$LOGDIR"
LOG="$LOGDIR/daily-$(date +%Y-%m-%d).log"
LOCK="data/raw/.daily.lock"

log() { echo "$(date '+%Y-%m-%d %H:%M:%S') $*" | tee -a "$LOG"; }

# one run at a time; and never start while a fetch or OCR someone started by hand is still running
if ! mkdir "$LOCK" 2>/dev/null; then log "SKIP: another daily run holds $LOCK"; exit 0; fi
trap 'rmdir "$LOCK" 2>/dev/null' EXIT
if pgrep -f "pipeline/(fetch_all|ocr|summarize)\.py" >/dev/null; then
  log "SKIP: a fetch_all.py, ocr.py or summarize.py run is already in progress; trying again tomorrow"; exit 0
fi

failed=0
step() {  # step <name> <command...>; a failing step is logged and the next steps still run
  local name="$1"; shift
  if [ "${DRY_RUN:-0}" = "1" ]; then log "DRY  $name: $*"; return; fi
  log "START $name: $*"
  local t0=$SECONDS
  if "$@" >>"$LOG" 2>&1; then log "OK    $name ($((SECONDS - t0)) s)"
  else log "FAIL  $name (exit $?, $((SECONDS - t0)) s) - see $LOG"; failed=$((failed + 1)); fi
}

log "=== daily pipeline run ==="
step fetch      "$PY" -u pipeline/fetch_all.py --since "$SINCE" --reports
if [ -f .env ]; then
  step ocr      "$PY" -u pipeline/ocr.py --assembly 52 --max-usd "$OCR_DAILY_USD"
else
  log "SKIP  ocr: no .env (OCR_API_KEY, OCR_MODEL)"
fi
step extract    "$PY" pipeline/extract.py
step detect     "$PY" pipeline/detect.py
if [ -d data/raw/stan ] && [ -n "$(ls -A data/raw/stan 2>/dev/null)" ]; then
  step reports    "$PY" pipeline/reports.py
  step auto       "$PY" pipeline/auto.py
  step diffreport "$PY" pipeline/diffreport.py --all
  step eval       "$PY" pipeline/eval_diff.py
  step summarize  "$PY" -u pipeline/summarize.py --max-usd "$AI_DAILY_USD"   # skips itself without AI_API_KEY
  step aiscan     "$PY" -u pipeline/ai_scan.py --max-usd "$AI_DAILY_USD"     # whole-bill AI detector (cached)
else
  log "SKIP  reports/auto/diffreport/eval: no committee reports in data/raw/stan yet"
fi
step site       "$PY" pipeline/build_site.py
step statuses   "$PY" pipeline/statuses.py     # every bill's status and timeline (parliament.bg records)
step aichanges  "$PY" pipeline/ai_changes.py   # high-level AI-confirmed changes for /api/ai-changes (uses statuses);
                                               # also writes the full first- vs second-reading text per bill
                                               # (fulltext.align -> data/out/bills/, web/public/data/bills/)
step signals    "$PY" pipeline/signals.py      # every signal type for every page (/api/signals, /api/laws)
step snapshot   "$PY" scripts/export_snapshot.py   # web/public/data/snapshot.json (same as /api/export/snapshot)
step committees "$PY" scripts/build_committees.py  # bill -> lead committee and open/closed, for the "send an opinion" line (web/src/committees.json)
log "=== done: $failed failed step(s) ==="

# keep 30 days of logs
find "$LOGDIR" -name 'daily-*.log' -mtime +30 -delete 2>/dev/null
exit "$failed"
