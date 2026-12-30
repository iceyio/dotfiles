#!/bin/sh
# dwl pipes its status to stdin, keep the dwlb exec last so it reads it

dbus-update-activation-environment --systemd WAYLAND_DISPLAY DISPLAY XDG_CURRENT_DESKTOP XDG_SESSION_TYPE

gsettings set org.gnome.desktop.interface gtk-theme 'Adwaita-AMOLED'
gsettings set org.gnome.desktop.interface icon-theme 'Papirus-Dark'
gsettings set org.gnome.desktop.interface cursor-theme 'Bibata-Modern-Ice'
gsettings set org.gnome.desktop.interface cursor-size 24
gsettings set org.gnome.desktop.interface font-name 'Sarasa Mono J 11'
gsettings set org.gnome.desktop.interface monospace-font-name 'Sarasa Mono J 11'

awww-daemon &
mako &
/usr/lib/polkit-gnome/polkit-gnome-authentication-agent-1 &
swayidle -w before-sleep '~/.config/dwl/scripts/power-action.sh lock; sleep 1' &
wl-paste --type text --watch cliphist store &
wl-paste --type image/png --watch cliphist store &
~/.config/dwl/status.sh &

exec ~/.config/dwl/bar.sh
