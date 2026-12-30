#!/bin/bash
lock="${XDG_RUNTIME_DIR:-/tmp}/wlogout.lock"
exec 9>"$lock"
flock -n 9 || exit 0
pgrep -x wlogout >/dev/null && exit 0
wlogout 9>&-
