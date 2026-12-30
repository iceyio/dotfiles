#!/bin/bash
selected=$(cliphist list | fuzzel --dmenu)
[ -z "$selected" ] && exit 0

echo "$selected" | cliphist decode | wl-copy

preview=$(echo "$selected" | cut -c1-60)
notify-send -t 1500 -a 'dwl-clipboard' \
  -h string:x-canonical-private-synchronous:clipboard \
  "Copied to clipboard" "$preview"
