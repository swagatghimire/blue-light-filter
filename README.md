# Blue Light Filter

A persistent GTK GUI for Redshift that adjusts screen warmth with default and custom color-temperature presets, a slider, tray minimization, saved settings, and login autostart — no terminal needed.

![Blue Light Filter window](docs/screenshot.png)

## Install (auto-installs dependencies)
```sh
unzip blue-light-filter-portable.zip
cd blf-portable
./install.sh
```
Supports apt (Debian/Ubuntu/Mint), dnf (Fedora), pacman (Arch) and zypper (openSUSE).
The script installs `redshift`, Python GTK3 bindings, the app, Start Menu entry,
icon and login autostart. On Debian/Ubuntu/Mint you can also use
`sudo dpkg -i blue-light-filter_1.0_all.deb` instead.

## Features
- Default presets: Off (6500K), Mild (5200K), Medium (4200K), Warm (3300K), Extra Warm (2600K)
- Slider (2500K–6500K), "Save as preset…" for named custom presets
- Remembers last color + custom presets in ~/.config/blue-light-filter/config.json
- Creates ~/.config/redshift.conf automatically on first run (X11 randr method)
- "Auto schedule" hands control to redshift-gtk day/night schedule (uses geoclue2 or manual lat/lon in redshift.conf)
- Window X hides to system tray; only Exit button (or ending task) quits
- Autostarts at login
