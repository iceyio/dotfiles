#!/bin/sh
# 5s poll, volume lags behind the keys
while :; do
  bat=$(cat /sys/class/power_supply/BAT0/capacity)
  vol=$(pamixer --get-volume-human)
  dwlb -status all "bat $bat% | ^lm(pavucontrol)^us(pamixer -i 2)^ds(pamixer -d 2)vol $vol^ds()^us()^lm() | $(date '+%a %d %b | %I:%M %p')" 2>/dev/null
  sleep 5
done
