#!/bin/bash
# Emoji picker: fuzzel menu, types the emoji into the focused window and copies it.
set -o pipefail
list="${XDG_CACHE_HOME:-$HOME/.cache}/emoji-list.txt"

if [ ! -s "$list" ]; then
  mkdir -p "$(dirname "$list")"
  curl -fsSL https://unicode.org/Public/emoji/latest/emoji-test.txt |
    awk '/; fully-qualified/ { sub(/.*# /, ""); sub(/E[0-9.]+ /, ""); print }' >"$list.tmp" &&
    [ -s "$list.tmp" ] && mv "$list.tmp" "$list" || {
      rm -f "$list.tmp"
      notify-send -a 'mango-emoji' "Emoji picker" "Failed to download emoji list"
      exit 1
    }
fi

emoji=$(fuzzel --dmenu --prompt='emoji ' <"$list" | cut -d' ' -f1)
[ -z "$emoji" ] && exit 0

printf '%s' "$emoji" | wl-copy
wtype "$emoji"
