#!/bin/sh
# Rebuild the .deb and portable .zip from this repo
set -e
cd "$(dirname "$0")"
B="$(mktemp -d)"
trap 'rm -rf "$B"' EXIT
mkdir -p "$B/DEBIAN" "$B/usr/bin" "$B/usr/share/applications" \
         "$B/etc/xdg/autostart" "$B/usr/share/icons/hicolor/scalable/apps" \
         "$B/usr/share/doc/blue-light-filter"
cp debian/control "$B/DEBIAN/control"
cp blue-light-filter.py "$B/usr/bin/blue-light-filter"
chmod 755 "$B/usr/bin/blue-light-filter"
cat > "$B/usr/share/applications/blue-light-filter.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=Blue Light Filter
Comment=Adjust screen warmth / blue light (Redshift)
Exec=blue-light-filter
Icon=blue-light-filter
Terminal=false
Categories=Settings;
DESKTOP
cp "$B/usr/share/applications/blue-light-filter.desktop" "$B/etc/xdg/autostart/"
cp blue-light-filter.svg "$B/usr/share/icons/hicolor/scalable/apps/"
cp README.md "$B/usr/share/doc/blue-light-filter/"
mkdir -p dist
dpkg-deb --build "$B" dist/blue-light-filter_1.0_all.deb
rm -rf "$B/portable"
mkdir -p "$B/portable"
cp blue-light-filter.py install.sh README.md blue-light-filter.svg "$B/portable/"
cp blue-light-filter.desktop "$B/portable/blue-light-filter.desktop"
mv "$B/portable" "$B/blf-portable"
rm -f dist/blue-light-filter-portable.zip
(cd "$B" && zip -q -r "$OLDPWD/dist/blue-light-filter-portable.zip" blf-portable)
echo "Built dist/blue-light-filter_1.0_all.deb and dist/blue-light-filter-portable.zip"
