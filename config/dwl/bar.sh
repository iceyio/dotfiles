#!/bin/sh
exec dwlb -font "Sarasa Mono J:size=14" -hide-vacant-tags -no-active-color-title \
  -tags 9 I II III IV V VI VII VIII IX \
  -active-fg-color 000000 -active-bg-color ffffff \
  -occupied-fg-color ffffff -occupied-bg-color 000000 \
  -inactive-fg-color ffffff -inactive-bg-color 000000 \
  -urgent-fg-color 000000 -urgent-bg-color ffffff \
  -middle-bg-color 000000 -middle-bg-color-selected 000000
