#!/usr/bin/env bash
# Runs inside the image assembly container.
set -euo pipefail
root=$1
out=$2
stage=$(mktemp -d)
trap 'rm -rf -- "$stage"' EXIT
install -d "$stage/live" "$stage/boot/grub" "$stage/.disk" "$out"

shopt -s nullglob
kernels=("$root"/boot/vmlinuz-*)
[[ ${#kernels[@]} == 1 ]] || { echo 'Expected exactly one Debian kernel in the live root' >&2; exit 1; }
version=${kernels[0]##*/vmlinuz-}
cp -- "${kernels[0]}" "$stage/live/vmlinuz"
cp -- "$root/boot/initrd.img-$version" "$stage/live/initrd.img"
install -m 0644 "$root/boot/grub/velqora.png" "$stage/boot/grub/velqora.png"
printf '%s\n' 'Velqora LXQt (Debian 13 Live amd64)' > "$stage/.disk/info"
# Stock Debian Calamares installs the appropriate bootloader from this pool.
cp -a -- "$root/installer-pool" "$stage/pool"
index=dists/trixie/main/binary-amd64
mkdir -p -- "$stage/$index"
(
    cd "$stage"
    apt-ftparchive packages pool > "$index/Packages"
    grep -Fxq 'Package: grub-pc' "$index/Packages"
    grep -Fxq 'Package: grub-efi' "$index/Packages"
    gzip -n -c "$index/Packages" > "$index/Packages.gz"
    apt-ftparchive -o APT::FTPArchive::Release::Suite=stable \
        -o APT::FTPArchive::Release::Codename=trixie \
        -o APT::FTPArchive::Release::Architectures=amd64 \
        -o APT::FTPArchive::Release::Components=main \
        release dists/trixie > dists/trixie/Release
)
dpkg-query --admindir="$root/var/lib/dpkg" -W -f='${binary:Package} ${Version}\n' > "$stage/live/filesystem.packages"
du -sx --exclude=installer-pool --block-size=1 "$root" | cut -f1 > "$stage/live/filesystem.size"

# Retain normal uid/gid ownership, permissions and package capabilities.
# The compressed live root contains the Debian package database and kernel.
mksquashfs "$root" "$stage/live/filesystem.squashfs" \
    -noappend -comp zstd -Xcompression-level 8 -processors 4 -no-progress \
    -e installer-pool
cat > "$stage/boot/grub/grub.cfg" <<'GRUB'
set default=0
set timeout=8

if loadfont /boot/grub/fonts/unicode.pf2; then
    set gfxmode=auto
    insmod all_video
    insmod gfxterm
    terminal_output gfxterm
    insmod png
    background_image /boot/grub/velqora.png
fi
set menu_color_normal=white/black
set menu_color_highlight=black/light-cyan

menuentry 'Velqora LXQt Live' {
    linux /live/vmlinuz boot=live components quiet hostname=velqora username=velqora
    initrd /live/initrd.img
}

menuentry 'Velqora LXQt Live (boot messages)' {
    linux /live/vmlinuz boot=live components hostname=velqora username=velqora
    initrd /live/initrd.img
}
GRUB

name=velqora-lxqt-debian13-amd64.iso
grub-mkrescue -o "$out/$name" "$stage" -- -volid VELQORA_DEBIAN13
xorriso -indev "$out/$name" -report_el_torito plain > "$out/boot-catalog.txt"
grep -Eq 'El Torito boot img.*BIOS' "$out/boot-catalog.txt"
grep -Eq 'El Torito boot img.*UEFI' "$out/boot-catalog.txt"
(cd "$out"; sha256sum "$name" > SHA256SUMS)
