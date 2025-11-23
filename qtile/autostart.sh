#!/usr/bin/env bash
set -euo pipefail

LOG="$HOME/.config/qtile/autostart.log"
exec >>"$LOG" 2>&1
echo "----- $(date) autostart -----"

# 1) Start compositor (don’t spawn duplicates)
if pgrep -x picom >/dev/null; then
  echo "picom already running"
else
  (picom -b || echo "picom failed") &
fi

# 2) Set monitor layout (give X a moment to settle)
if [ -x "$HOME/.screenlayout/triple_monitor.sh" ]; then
  "$HOME/.screenlayout/triple_monitor.sh" || echo "screenlayout failed"
  sleep 0.3
fi

# Set lockscreen time
killall xautolock >/dev/null 2>&1
xautolock -time 5 -locker "betterlockscreen -l" &

