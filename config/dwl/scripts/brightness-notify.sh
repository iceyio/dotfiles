#!/bin/bash
case "$1" in
up) brightnessctl s +5% >/dev/null ;;
down) brightnessctl s 5%- >/dev/null ;;
esac

current=$(brightnessctl g)
max=$(brightnessctl m)
value=$((current * 100 / max))

notify-send -t 1200 -a 'dwl-brightness' \
  -h string:x-canonical-private-synchronous:brightness \
  -h int:value:"$value" \
  "Brightness" "${value}%"
