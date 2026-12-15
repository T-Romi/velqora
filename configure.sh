#!/bin/sh
set -eu
umask 022

if [ "$#" -ne 1 ]; then
    printf 'Usage: %s WORK_DIRECTORY\n' "$0" >&2
    exit 2
fi
if ! command -v lb >/dev/null 2>&1; then
    printf 'Install Debian live-build to configure the image.\n' >&2
    exit 1
fi

project=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd -P)
mkdir -p -- "$1"
work=$(CDPATH='' cd -- "$1" && pwd -P)
if [ -n "$(ls -A -- "$work")" ]; then
    printf 'Use an empty work directory. Found files in %s\n' "$work" >&2
    exit 1
fi

cp -R -- "$project/config" "$work/"
cd -- "$work"

# live-build records which packages to drop after the Debian Installer
# copies the live filesystem. Keep the Docker manifest as the common input.
packages=config/package-lists
live_list=$packages/live.list.chroot_live
: > "$packages/live.list.chroot"
awk -v live="$live_list" '
    /^(live-boot|live-config|live-config-systemd|calamares|calamares-settings-debian)$/ {
        print > live
        next
    }
    { print }
' "$packages/desktop.list.chroot" > "$packages/desktop.list.chroot.tmp"
mv -- "$packages/desktop.list.chroot.tmp" "$packages/desktop.list.chroot"

# Keep all build state in the caller-selected directory.
lb config \
    --ignore-system-defaults \
    --mode debian \
    --distribution trixie \
    --architectures amd64 \
    --archive-areas 'main contrib non-free non-free-firmware' \
    --mirror-bootstrap https://deb.debian.org/debian \
    --mirror-chroot https://deb.debian.org/debian \
    --mirror-chroot-security https://deb.debian.org/debian-security \
    --mirror-binary https://deb.debian.org/debian \
    --mirror-binary-security https://deb.debian.org/debian-security \
    --mirror-debian-installer https://deb.debian.org/debian \
    --apt-recommends false \
    --apt-secure true \
    --binary-images iso-hybrid \
    --bootloaders 'grub-pc grub-efi' \
    --checksums sha256 \
    --debian-installer live \
    --debian-installer-gui true \
    --image-name velqora-debian-lxqt \
    --iso-volume VELQORA_DEBIAN \
    --iso-publisher Velqora \
    --iso-application 'Velqora LXQt (Debian 13 Live)' \
    --bootappend-live 'boot=live components username=velqora hostname=velqora'
