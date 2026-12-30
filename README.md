<img src="assets/ss.png" alt="screenshot"/>
<img src="assets/terminal.png" alt="terminal screenshot"/>

## Packages

Official repos:

```sh
sudo pacman -S --needed foot fuzzel mako awww hyprlock swayidle hyprpicker \
  grim slurp satty wl-clipboard cliphist wtype curl libnotify brightnessctl \
  wireplumber pamixer pavucontrol networkmanager wlr-randr \
  dolphin neovim polkit-gnome gnome-keyring xdg-desktop-portal-gtk xdg-desktop-portal-wlr \
  qt6ct system76-scheduler \
  papirus-icon-theme ttf-nerd-fonts-symbols-mono ttf-sarasa-gothic noto-fonts
```

AUR:

```sh
yay -S --needed matuwall-bin wlogout zen-browser-bin bibata-cursor-theme
```

dwl and dwlb are built from `packages/`:

```sh
(cd packages/dwlb && makepkg -si)
(cd packages/dwl && makepkg -si)
```

Also needed:

- the `Adwaita-AMOLED` GTK theme, expected in `~/.themes`
- wallpapers, expected in `~/wallpapers`

## Install

```sh
./install.sh -n   # preview
./install.sh
./install.sh -c   # check the links
```

`config/` is linked into `~/.config` and `home/` into `~`. `archive/` holds old configs and is not linked.

## Session

There is no display manager. `~/.config/zsh/.zprofile` runs `dwl-session` when logging in on tty1.

`/etc/pam.d/login` needs these lines so the login password also unlocks gnome-keyring:

```
-auth       optional     pam_gnome_keyring.so
-session    optional     pam_gnome_keyring.so auto_start
```

Keybinds, window rules and colours are in `packages/dwl/config.h`. After editing it, run `makepkg -sif` in
`packages/dwl` and log in again. The bar, autostart and helper scripts are in `config/dwl/`.
