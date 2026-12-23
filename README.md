<img src="assets/ss.png" alt="screenshot"/>

## Packages

Official repos:

```sh
sudo pacman -S --needed mangowm foot fuzzel mako awww hyprlock swayidle hyprpicker \
  grim slurp satty wl-clipboard cliphist wtype jq curl libnotify brightnessctl \
  wireplumber pamixer pavucontrol networkmanager nm-connection-editor wlr-randr \
  dolphin neovim polkit-gnome gnome-keyring xdg-desktop-portal-gtk xdg-desktop-portal-wlr \
  qt6ct gtk-layer-shell python-gobject python-cairo system76-scheduler \
  papirus-icon-theme ttf-cascadia-code-nerd
```

AUR:

```sh
yay -S --needed mangobar-git matuwall-bin wlogout zen-browser-bin bibata-cursor-theme ttf-geist
```

Not packaged here:

- [system76-scheduler-mango](https://github.com/iceyio/system76-scheduler-mango), expected in `~/.cargo/bin`
- the `Adwaita-AMOLED` GTK theme, expected in `~/.themes`
- wallpapers, expected in `~/wallpapers`

## Install

```sh
./install.sh -n   # preview
./install.sh
```

If your username is not `isaiah`, change `color_scheme_path` in `config/qt6ct/qt6ct.conf`.
