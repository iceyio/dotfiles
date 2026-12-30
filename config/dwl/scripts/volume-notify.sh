#!/bin/bash
case "$1" in
up) wpctl set-volume -l 1.0 @DEFAULT_SINK@ 5%+ ;;
down) wpctl set-volume @DEFAULT_SINK@ 5%- ;;
mute) wpctl set-mute @DEFAULT_SINK@ toggle ;;
esac

status=$(wpctl get-volume @DEFAULT_SINK@)
raw=$(echo "$status" | awk '{print $2}')
value=$(awk -v v="$raw" 'BEGIN{printf "%.0f", v*100}')

if echo "$status" | grep -q MUTED; then
  body="Muted"
else
  body="${value}%"
fi

notify-send -t 1200 -a 'dwl-volume' \
  -h string:x-canonical-private-synchronous:volume \
  -h int:value:"$value" \
  "Volume" "$body"
