#!/bin/sh
set -eu
cd "$(dirname "$0")"
root=$(mktemp -d)
trap 'rm -rf "$root"' EXIT
ext="$root/usr/share/gnome-shell/extensions/pinlite@pinlite.local"
doc="$root/usr/share/doc/pinlite"
mkdir -p "$ext" "$doc" "$root/DEBIAN" "$root/usr/lib/pinlite" dist
chmod 755 "$root" "$root/DEBIAN"
cp extension/metadata.json extension/extension.js "$ext/"
cp -r extension/schemas "$ext/"
glib-compile-schemas --strict "$ext/schemas"
cp app/*.py "$root/usr/lib/pinlite/"
cp README*.md docs/*.md "$doc/"
cp LICENSE "$doc/copyright"
cat >"$root/DEBIAN/control" <<'CONTROL'
Package: pinlite
Version: 0.1.0-1
Section: gnome
Priority: optional
Architecture: all
Maintainer: PinLite contributors <pinlite@users.noreply.github.com>
Depends: gnome-shell (>= 48), gnome-shell (<< 49), python3, python3-gi, python3-pil, gir1.2-gtk-4.0 (>= 4.12)
Description: Pin clipboard images on GNOME Wayland
 A GNOME Shell shortcut and a GTK 4 image window for each pin.
CONTROL
chmod -R a+rX "$root"
dpkg-deb --root-owner-group --build "$root" dist/pinlite_0.1.0-1_all.deb
