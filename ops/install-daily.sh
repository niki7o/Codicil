#!/bin/bash
# Install (or remove) the daily launchd job for this checkout. Does NOT start a run: the plist has RunAtLoad false,
# so the first run is the next 12:00. Run from anywhere:  ops/install-daily.sh   |   ops/install-daily.sh --remove
set -eu
LABEL="com.codicil.daily"
DOMAIN="gui/$(id -u)"
REPO="$(cd "$(dirname "$0")/.." && pwd)"
SUPPORT="$HOME/Library/Application Support/Codicil"
AGENT="$HOME/Library/LaunchAgents/$LABEL.plist"

launchctl bootout "$DOMAIN/$LABEL" 2>/dev/null || true      # an earlier copy, loaded or not
if [ "${1:-}" = "--remove" ]; then
  rm -f "$AGENT" "$SUPPORT/codicil-daily.command"
  echo "removed $LABEL"; exit 0
fi

mkdir -p "$SUPPORT" "$HOME/Library/LaunchAgents" "$HOME/Library/Logs"
sed "s#__CODICIL_DIR__#$REPO#g" "$REPO/ops/codicil-daily.command" > "$SUPPORT/codicil-daily.command"
chmod 755 "$SUPPORT/codicil-daily.command"
sed "s#__HOME__#$HOME#g" "$REPO/ops/$LABEL.plist" > "$AGENT"
plutil -lint "$AGENT" >/dev/null
launchctl bootstrap "$DOMAIN" "$AGENT"
echo "installed $LABEL: every day at 12:00 opens Terminal and runs $REPO/pipeline/daily.sh (no run started now)"
