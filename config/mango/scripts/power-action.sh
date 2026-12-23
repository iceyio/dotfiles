#!/bin/bash

notify_err() {
  notify-send -u critical -a 'mango-power' "$1" "$2" 2>/dev/null || true
}

run_power() {
  local title="$1"
  shift
  local err
  if ! err=$("$@" 2>&1); then
    notify_err "$title" "${err:-Command failed: $*}"
    exit 1
  fi
}

case "${1:-}" in
lock)
  if ! command -v hyprlock >/dev/null 2>&1; then
    notify_err "Lock unavailable" "No screen locker installed. Run: sudo pacman -S hyprlock"
    exit 1
  fi
  pgrep -x hyprlock >/dev/null && exit 0
  setsid -f sh -c 'sleep 0.15; exec hyprlock' >/dev/null 2>&1
  ;;
hibernate)
  if ! err=$(systemctl hibernate 2>&1); then
    notify_err "Hibernate unavailable" "${err:-Hibernate is not supported (no disk swap/resume configured).}"
    exit 1
  fi
  ;;
logout)
  if ! mmsg dispatch quit >/dev/null 2>&1; then
    if [ -n "${XDG_SESSION_ID:-}" ]; then
      loginctl terminate-session "$XDG_SESSION_ID" >/dev/null 2>&1 || pkill -TERM -x mango
    else
      pkill -TERM -x mango
    fi
  fi
  ;;
suspend)
  run_power "Suspend failed" systemctl suspend
  ;;
reboot)
  run_power "Reboot failed" systemctl reboot
  ;;
shutdown)
  run_power "Shutdown failed" systemctl poweroff
  ;;
*)
  echo "Usage: $(basename "$0") {lock|hibernate|logout|shutdown|suspend|reboot}" >&2
  exit 2
  ;;
esac
