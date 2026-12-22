# PinLite

[中文](README.md) · GPL-3.0-or-later · Desktop validation pending

Pin images from GNOME Screenshots, a browser or a single local file on Debian 13, GNOME Shell 48 and Wayland. PinLite leaves Print Screen and screenshot saving alone. This preview has no tray, startup service, history or telemetry.

## Install

Run in the download directory. APT resolves gnome-shell, python3, python3-gi, python3-pil and gir1.2-gtk-4.0. The unsigned package installs a system extension. Enable it per user.

```sh
sudo apt install ./pinlite_0.1.0-1_all.deb
```

Log out and back in. Run as your desktop user.

```sh
gnome-extensions enable pinlite@pinlite.local
gnome-extensions info pinlite@pinlite.local
```

Check for ACTIVE. Check the Extensions master switch and shortcut conflicts if necessary. Capture with Print Screen and Enter. If the image was not copied, copy pixels in an image viewer. Press F3 once per pin. Drag with the left button, scroll to zoom, Ctrl+scroll for opacity, double-click to close. The Chinese context menu offers copy, save as PNG, original size, reset opacity and close, in that order.

## Settings

F3 overrides application shortcuts. Change it and optionally turn off sticky windows with these commands.

```sh
schema=/usr/share/gnome-shell/extensions/pinlite@pinlite.local/schemas
gsettings --schemadir "$schema" set org.gnome.shell.extensions.pinlite pinlite-pin "['<Super><Shift>v']"
gsettings --schemadir "$schema" set org.gnome.shell.extensions.pinlite all-workspaces false
```

The Shell streams the selection to one GTK process per pin. Only an explicit copy replaces clipboard contents. PNG, JPEG and WebP are limited to 32 MiB, 16,777,216 pixels and 16,384 pixels per side. Only the first frame is shown. Original size uses logical units. Fullscreen and system surfaces can cover pins. Closing the last clipboard owner may lose a copy. Disabling the extension, locking or ending a session may discard all pins. Save important images first.

## Remove

The settings reset is optional. Log out and back in after removal.

```sh
gnome-extensions disable pinlite@pinlite.local
gsettings --schemadir /usr/share/gnome-shell/extensions/pinlite@pinlite.local/schemas reset-recursively org.gnome.shell.extensions.pinlite
sudo apt remove pinlite
```

## Build and test

Install dpkg, libglib2.0-bin and python3-pil. Run `/usr/bin/python3 -m unittest discover -s tests` and `./build.sh`. Install the result from dist as above. See [architecture](docs/architecture.md) and [verification](docs/testing.md) in Chinese. Real GNOME Wayland acceptance remains pending.
