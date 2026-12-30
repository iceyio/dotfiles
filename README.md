<img src="assets/desktop.png" alt="desktop screenshot"/>

## Packages

Official repos:

```sh
sudo pacman -S --needed foot fuzzel mako awww hyprlock swayidle hyprpicker \
  grim slurp satty wl-clipboard cliphist wtype curl libnotify brightnessctl \
  wireplumber pamixer pavucontrol networkmanager networkmanager-dmenu wlr-randr \
  dolphin neovim zathura zathura-pdf-mupdf polkit-gnome gnome-keyring xdg-desktop-portal-gtk xdg-desktop-portal-wlr \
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

## Keybinds

| Key                                      | Action                                                  |
| ---------------------------------------- | ------------------------------------------------------- |
| `Super + Space` / `Super + A`            | App launcher (`fuzzel`)                                 |
| `Super + T`                              | Terminal (`foot`)                                       |
| `Super + E`                              | File manager (`dolphin`)                                |
| `Super + C`                              | Neovim (`foot -e nvim`)                                 |
| `Super + F`                              | Browser (`zen-browser`)                                 |
| `Super + Shift + W`                      | Wallpaper picker (`matuwall`)                           |
| `Super + Q` / `Alt + F4`                 | Close focused window                                    |
| `Super + Return`                         | Toggle fullscreen                                       |
| `Super + W`                              | Toggle floating                                         |
| `Super + N`                              | Toggle layout (tile / monocle)                          |
| `Super + Tab`                            | Switch to previous tag                                  |
| `Super + Left` / `Up` / `Scroll Up`      | Focus previous window in stack                          |
| `Super + Right` / `Down` / `Scroll Down` | Focus next window in stack                              |
| `Super + Shift + Return`                 | Promote window to master (`zoom`)                       |
| `Ctrl + Alt + Left` / `Right`            | Shrink / grow master area                               |
| `Super + Left Click` / `Right Click`     | Move / resize window                                    |
| `Super + 1–9`                            | View tag 1–9                                            |
| `Super + Shift + 1–9`                    | Move window to tag 1–9 and follow                       |
| `Super + Alt + 1–9`                      | Send window to tag 1–9 without switching                |
| `Alt + Shift + Left` / `Right`           | Focus left / right monitor                              |
| `Super + Alt + Left` / `Right`           | Move window to left / right monitor                     |
| `Super + V`                              | Clipboard history (`cliphist` + `fuzzel`)               |
| `Super + .`                              | Emoji picker (`fuzzel` + `wtype`)                       |
| `Super + I`                              | Network menu (`networkmanager-dmenu` + `fuzzel`)        |
| `Super + L`                              | Power menu (`wlogout`)                                  |
| `Super + R`                              | Rotate monitor 90° (`wlr-randr`)                        |
| `Super + P`                              | Region screenshot (`slurp` + `grim` + `satty`)          |
| `Super + Alt + P`                        | Fullscreen screenshot with cursor (`grim -c` + `satty`) |
| `Print`                                  | Fullscreen screenshot (`grim` + `satty`)                |
| `Super + Shift + P`                      | Color picker (`hyprpicker`)                             |
| `F11` / `F12` / Volume keys              | Volume down / up                                        |
| `XF86AudioMute` / `XF86AudioMicMute`     | Toggle audio / mic mute                                 |
| `XF86MonBrightnessUp` / `Down`           | Brightness up / down                                    |
| `Ctrl + Alt + BackSpace`                 | Quit dwl                                                |
| `Ctrl + Alt + F1–F12`                    | Switch to VT 1–12                                       |
