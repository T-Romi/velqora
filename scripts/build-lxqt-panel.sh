#!/bin/sh
set -eu

patch_file=$1
output=$2
menu_patch=$3
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT

set -- /lxqt-panel_*.dsc
[ "$#" -eq 1 ] && [ -f "$1" ]
dpkg-source -x "$1" "$scratch/lxqt-panel"
cd "$scratch/lxqt-panel"
patch --batch --forward -p1 < "$patch_file"
patch --batch --forward --fuzz=0 -p1 < "$menu_patch"
# A mount path is a local filesystem path, not an already encoded URL.
# In particular, spaces and # characters in volume labels must survive.
mount_source=plugin-mount/menudiskitem.cpp
old='QDesktopServices::openUrl(QUrl(mDevice.as<Solid::StorageAccess>()->filePath()));'
new='QDesktopServices::openUrl(QUrl::fromLocalFile(mDevice.as<Solid::StorageAccess>()->filePath()));'
if grep -Fq "$old" "$mount_source"; then
    sed -i "s|$old|$new|" "$mount_source"
fi
grep -Fq "$new" "$mount_source"

base_version=$(dpkg-parsechangelog -S Version)
# Sort after the base release and before Debian's stable release updates.
version=$base_version+0velqora3
timestamp=$(LC_ALL=C dpkg-parsechangelog -S Date)
{
    printf 'lxqt-panel (%s) trixie; urgency=medium\n\n' "$version"
    printf '  * Update clock, open local mount URLs and reveal the panel on fullscreen menu shortcuts.\n\n'
    printf ' -- Velqora Build <build@velqora.invalid>  %s\n\n' "$timestamp"
    cat debian/changelog
} > debian/changelog.velqora
mv debian/changelog.velqora debian/changelog

DEB_BUILD_OPTIONS='parallel=4 noddebs' DEB_CFLAGS_MAINT_STRIP=-g DEB_CXXFLAGS_MAINT_STRIP=-g \
    dpkg-buildpackage -B -us -uc
install -D -m 0644 "$scratch/lxqt-panel_${version}_amd64.deb" "$output/lxqt-panel_${version}_amd64.deb"
