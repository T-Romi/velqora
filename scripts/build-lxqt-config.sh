#!/bin/sh
set -eu
patcher=$1
output=$2
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
set -- /lxqt-config_*.dsc
[ "$#" -eq 1 ] && [ -f "$1" ]
dpkg-source -x "$1" "$scratch/lxqt-config"
cd "$scratch/lxqt-config"
python3 "$patcher" lxqt-config-monitor/loadsettings.cpp
base_version=$(dpkg-parsechangelog -S Version)
version=$base_version+0velqora1
timestamp=$(LC_ALL=C dpkg-parsechangelog -S Date)
{
    printf 'lxqt-config (%s) trixie; urgency=medium\n\n' "$version"
    printf '  * Preserve saved monitor profiles during transient display events.\n\n'
    printf ' -- Velqora Build <build@velqora.invalid>  %s\n\n' "$timestamp"
    cat debian/changelog
} > debian/changelog.velqora
mv debian/changelog.velqora debian/changelog
DEB_BUILD_OPTIONS='parallel=4 noddebs' DEB_CFLAGS_MAINT_STRIP=-g DEB_CXXFLAGS_MAINT_STRIP=-g \
    dpkg-buildpackage -B -us -uc
install -D -m 0644 "$scratch/lxqt-config_${version}_amd64.deb" "$output/lxqt-config_${version}_amd64.deb"
