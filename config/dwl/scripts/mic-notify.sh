#!/bin/bash
wpctl set-mute @DEFAULT_SOURCE@ toggle
if wpctl get-volume @DEFAULT_SOURCE@ | grep -q MUTED; then
  body="Muted"
else
  body="Unmuted"
fi

notify-send -t 1200 -a 'dwl-mic' \
  -h string:x-canonical-private-synchronous:mic \
  "Microphone" "$body"
