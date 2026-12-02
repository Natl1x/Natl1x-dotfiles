# Natl1x dotfiles — Iridium Shell / Hyprland + Quickshell

Personal fork of [Iridium Shell](https://github.com/sarodscommits/IridumShell-IridiumDots-BETA), with local changes for NVIDIA GPU telemetry, window navigation, networking, brightness and Dota 2 filters. Original authorship and the MIT license are retained.
o algo

## Important notice: 
As the repository name suggests, this is a beta version, one that I will also be experimenting with and testing, so it is important that you report any bugs, issues, questions, or other concerns you may have here
pspspspsps

Hyprland (Lua config) desktop with a full Quickshell shell: bar/island, control center,
launcher, notifications, lockscreen, wallpaper picker, infinite desktop, gaming panel and
built-in apps (file explorer, text editor, gallery, music player).

Potential issue: If your monitor turns off momentarily and displays an odd color filter when you set an app to full screen, uncomment the last lines in `hyprland.lua`.

## Clarifications: 
A portion of this code was assisted by Claude; all translations into other languages ​​were performed by Claude. It is important to be clear about this, as it could otherwise lead to confusion or frustration.
Yeayeayeayeayea, I’m a fk vibecoder

## Install (Arch/Arch-based)

One line (clones into `~/dotfiles`, or updates it, then runs the installer):

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/Natl1x/Natl1x-dotfiles/main/bootstrap.sh)
```

Arguments after `bootstrap.sh` are passed to `install.sh`. Running it again pulls the
latest changes and re-links everything.

Then log out and pick the **Hyprland** session.

Options:

| Flag | Effect |
|---|---|
| `--skip-packages` | only link configs and do system setup |
| `--skip-system` | skip groups, `i2c-dev` and services |
| `--dry-run` | print what would be done |

What the installer does:

1. Installs `packages/pacman.txt`, `yay` (if missing), `packages/aur.txt` and `packages/pipx.txt`.
2. Symlinks `config/*` into `~/.config/`, `home/.bashrc` into `~/`, and the custom tools and service from `home/` into `~/.local/` and `~/.config/systemd/user/`.
   Existing files are moved to `~/.dotfiles-backup/<date>/`.
3. Creates `~/Wallpapers` and the cache folders the shell uses.
4. Adds you to the `input` and `i2c` groups, loads `i2c-dev`, enables NetworkManager,
   bluetooth, power-profiles-daemon, lactd, ydotool and sddm (if no display manager is set).

## Layout

```
config/quickshell   the shell (shell.qml entry point, backends in scripts/)
config/hypr         hyprland.lua + window scripts used by binds (scripts/)
config/matugen      color templates
config/kitty        terminal
config/cava         visualizer
config/fastfetch    fetch
config/yazi         file manager (TUI)
config/MangoHud     FPS logging for the gaming panel
home/.bashrc
home/.local/bin/  custom Dota filter and brightness tools
home/.local/share/dota-colors/  Dota shader generator
home/.config/systemd/user/  brightness service
packages/           pacman / AUR / pipx lists
```

Files the shell generates per machine (`hypr/monitors.lua`, `hypr/keyboard.lua`,
`hypr/appearance.lua`, `quickshell/prefs.json`, colors…) are git-ignored; `hyprland.lua`
falls back to defaults when they're missing.

The Dota 2 filter editor is included in `home/.local/bin/dota-colors`. Its live
shader reload requires the separately installed HyprWindowShade plugin at
`~/.local/share/hyprland/plugins/HyprWindowShade.so`. The brightness service uses
Gammastep on the internal `eDP-1` display; adjust its output name for another panel.

## Wallpapers

Put images or videos in `~/Wallpapers` and open the picker with **Super+W**.

## Source Credits:
-Magnific.com -Upbeat.io (And I don't remember the others srry)
