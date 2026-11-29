#!/bin/bash
# Launcher for the daily pipeline, opened in Terminal by launchd (ops/com.codicil.daily.plist).
# Installed by ops/install-daily.sh into ~/Library/Application Support/Codicil/, OUTSIDE the checkout: macOS privacy
# protection does not let a background job read ~/Desktop or ~/Documents ("Operation not permitted", 29 Nov 2026), but
# Terminal can be given that access (macOS asks once: "Terminal would like to access files in your Desktop folder").
# Running in a Terminal window also shows the run and lets you stop it with Ctrl-C.
# __CODICIL_DIR__ is replaced with the checkout's path by the installer.
cd "__CODICIL_DIR__" || { echo "Codicil checkout not found or not readable: __CODICIL_DIR__"; exit 1; }
pipeline/daily.sh
status=$?
echo
echo "daily pipeline finished with status $status (log: data/raw/logs/daily-$(date +%Y-%m-%d).log)"
exit "$status"
