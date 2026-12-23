#!/usr/bin/env bash
set -euo pipefail

CONFIG="$HOME/.config/mango/config.conf"
# mmsg cannot report options, so remember the toggle until logout.
STATE="${XDG_RUNTIME_DIR:-/tmp}/mango-animations"

if ! command -v mmsg >/dev/null 2>&1; then
  echo "error: mmsg not found (is mango running / installed?)" >&2
  exit 1
fi

if [ -f "$STATE" ]; then
  current=$(<"$STATE")
elif grep -qE '^\s*animations\s*=\s*1' "$CONFIG"; then
  current=1
else
  current=0
fi

case "${1:-toggle}" in
on) new=1 ;;
off) new=0 ;;
toggle) [ "$current" = "1" ] && new=0 || new=1 ;;
*)
  echo "Usage: $(basename "$0") [on|off]" >&2
  exit 1
  ;;
esac

mmsg dispatch setoption,animations,"$new"
mmsg dispatch setoption,layer_animations,"$new"

echo "$new" >"$STATE"

if [ "$new" = "1" ]; then
  notify-send -a mango -r 91190 -i preferences-desktop-theme "Animations" "Enabled"
else
  notify-send -a mango -r 91190 -i preferences-desktop-theme "Animations" "Disabled"
fi
