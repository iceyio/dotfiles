#!/bin/bash
# only rotates the first output
mon=$(wlr-randr | grep -v '^ ' | awk '{print $1}' | head -n 1)
cur=$(wlr-randr | awk -v mon="$mon" '$1==mon {f=1} f && /Transform:/ {print $2; exit}')

case "$cur" in
normal) next=90 ;;
90) next=180 ;;
180) next=270 ;;
*) next=normal ;;
esac

wlr-randr --output "$mon" --transform "$next"
notify-send -t 1200 -a 'dwl-monitor' \
  -h string:x-canonical-private-synchronous:rotation \
  "Rotation" "Screen set to $next"
