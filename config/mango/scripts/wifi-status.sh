#!/bin/bash

if [ "$(nmcli radio wifi 2>/dev/null)" = "disabled" ]; then
  echo "󰖪"
  exit 0
fi

wifi_line=$(nmcli -t -f TYPE,STATE,CONNECTION dev status 2>/dev/null | awk -F: '$1=="wifi"{print; exit}')
if [ -z "$wifi_line" ]; then
  echo "󰤭"
  exit 0
fi

rest="${wifi_line#wifi:}"
state="${rest%%:*}"

if [ "$state" = "connected" ]; then
  sig=$(nmcli -t -f IN-USE,SIGNAL dev wifi list --rescan no 2>/dev/null | awk -F: '$1=="*"{print $2; exit}')
  if [ -z "$sig" ]; then
    echo "󰤨"
  elif [ "$sig" -ge 75 ]; then
    echo "󰤨"
  elif [ "$sig" -ge 50 ]; then
    echo "󰤥"
  elif [ "$sig" -ge 25 ]; then
    echo "󰤢"
  else
    echo "󰤟"
  fi
elif [[ "$state" == connecting* ]]; then
  echo "󰤩"
else
  echo "󰤭"
fi
