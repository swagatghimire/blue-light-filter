#!/bin/sh
# Install Blue Light Filter + its dependencies on Debian/Ubuntu/Mint, Fedora, Arch, openSUSE
set -e
D="$(cd "$(dirname "$0")" && pwd)"

SUDO=""
if [ "$(id -u)" -ne 0 ]; then
  if command -v sudo >/dev/null 2>&1; then SUDO="sudo"
  elif command -v pkexec >/dev/null 2>&1; then SUDO="pkexec"
  else echo "Need sudo or pkexec to install dependencies" >&2; exit 1; fi
fi

install_deps() {
  if command -v apt-get >/dev/null 2>&1; then
    $SUDO env DEBIAN_FRONTEND=noninteractive apt-get update
    $SUDO env DEBIAN_FRONTEND=noninteractive apt-get install -y redshift python3 python3-gi gir1.2-gtk-3.0
  elif command -v dnf >/dev/null 2>&1; then
    $SUDO dnf install -y redshift python3 python3-gobject gtk3
  elif command -v pacman >/dev/null 2>&1; then
    $SUDO pacman -Sy --needed --noconfirm redshift python python-gobject gtk3
  elif command -v zypper >/dev/null 2>&1; then
    $SUDO zypper --non-interactive install redshift python3 python3-gobject gtk3
  else
    echo "Unsupported package manager; install redshift, python3-gi and GTK3 bindings manually" >&2
    exit 1
  fi
}

have_deps() {
  command -v redshift >/dev/null 2>&1 &&
  python3 -c "import gi; gi.require_version('Gtk','3.0'); from gi.repository import Gtk" >/dev/null 2>&1
}

if ! have_deps; then
  echo "Installing required components (redshift, GTK3 bindings)..."
  install_deps
fi
have_deps || { echo "Dependencies still missing; install them manually" >&2; exit 1; }

mkdir -p "$HOME/.local/bin" "$HOME/.local/share/applications" \
         "$HOME/.local/share/icons/hicolor/scalable/apps" "$HOME/.config/autostart"
cp "$D/blue-light-filter.py" "$HOME/.local/bin/blue-light-filter"
chmod +x "$HOME/.local/bin/blue-light-filter"
cp "$D/blue-light-filter.svg" "$HOME/.local/share/icons/hicolor/scalable/apps/"
sed "s|__PREFIX__|$HOME/.local|" "$D/blue-light-filter.desktop" \
    > "$HOME/.local/share/applications/blue-light-filter.desktop"
cp "$HOME/.local/share/applications/blue-light-filter.desktop" \
    "$HOME/.config/autostart/blue-light-filter.desktop"
echo "Installed. Launch from the Start Menu or run: $HOME/.local/bin/blue-light-filter"
