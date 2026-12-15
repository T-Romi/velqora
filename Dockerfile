# syntax=docker/dockerfile:1
FROM debian:trixie-slim AS panel-build
RUN --mount=type=secret,id=apt_ca,target=/run/apt-ca.pem,mode=0444,required=true \
    sed -i 's|http://deb.debian.org|https://deb.debian.org|g; s/^Types: deb$/Types: deb deb-src/' /etc/apt/sources.list.d/debian.sources && \
    apt-get -o Acquire::https::CaInfo=/run/apt-ca.pem --error-on=any update && \
    apt-get -o Acquire::https::CaInfo=/run/apt-ca.pem install -y --no-install-recommends build-essential dpkg-dev cmake ninja-build && \
    apt-get -o Acquire::https::CaInfo=/run/apt-ca.pem build-dep -y --no-install-recommends lxqt-panel && \
    apt-get -o Acquire::https::CaInfo=/run/apt-ca.pem source --download-only lxqt-panel && \
    apt-get clean && rm -rf /var/lib/apt/lists/*
RUN --mount=type=bind,source=config/patches/lxqt-worldclock-wall-time.patch,target=/tmp/worldclock.patch \
    --mount=type=bind,source=config/patches/lxqt-fancymenu-fullscreen.patch,target=/tmp/fancymenu.patch \
    --mount=type=bind,source=scripts/build-lxqt-panel.sh,target=/tmp/build-lxqt-panel.sh \
    sh /tmp/build-lxqt-panel.sh /tmp/worldclock.patch /out /tmp/fancymenu.patch

FROM debian:trixie-slim AS monitor-build
RUN --mount=type=secret,id=apt_ca,target=/run/apt-ca.pem,mode=0444,required=true \
    sed -i 's|http://deb.debian.org|https://deb.debian.org|g; s/^Types: deb$/Types: deb deb-src/' /etc/apt/sources.list.d/debian.sources && \
    apt-get -o Acquire::https::CaInfo=/run/apt-ca.pem --error-on=any update && \
    apt-get -o Acquire::https::CaInfo=/run/apt-ca.pem install -y --no-install-recommends build-essential dpkg-dev cmake ninja-build python3 && \
    apt-get -o Acquire::https::CaInfo=/run/apt-ca.pem build-dep -y --no-install-recommends lxqt-config && \
    apt-get -o Acquire::https::CaInfo=/run/apt-ca.pem source --download-only lxqt-config && \
    apt-get clean && rm -rf /var/lib/apt/lists/*
RUN --mount=type=bind,source=scripts/patch-monitor.py,target=/tmp/patch-monitor.py \
    --mount=type=bind,source=scripts/build-lxqt-config.sh,target=/tmp/build-lxqt-config.sh \
    sh /tmp/build-lxqt-config.sh /tmp/patch-monitor.py /out

FROM scratch AS panel-package
COPY --from=panel-build /out/ /

FROM debian:trixie-slim AS desktop
ARG DEBIAN_FRONTEND=noninteractive
RUN sed -i 's|http://deb.debian.org|https://deb.debian.org|g; s|^Components: main$|Components: main contrib non-free-firmware|' /etc/apt/sources.list.d/debian.sources

COPY config/package-lists/desktop.list.chroot /tmp/velqora-packages
RUN --mount=type=secret,id=apt_ca,target=/run/apt-ca.pem,mode=0444,required=true \
    export SSL_CERT_FILE=/run/apt-ca.pem && \
    apt-get -o Acquire::https::CaInfo=/run/apt-ca.pem --error-on=any update && \
    # The package list contains names, one per line. APT resolves signed Debian packages.
    awk 'NF && $1 !~ /^#/ { print $1 }' /tmp/velqora-packages > /tmp/packages && \
    xargs -r apt-get -o Acquire::https::CaInfo=/run/apt-ca.pem install -y --no-install-recommends -- < /tmp/packages && \
    rm -f /etc/apt/apt.conf.d/docker-clean && \
    apt-get clean && \
    apt-get -o Acquire::https::CaInfo=/run/apt-ca.pem install -y --no-install-recommends --download-only grub-pc cryptsetup-initramfs keyutils && \
    apt-get -o Acquire::https::CaInfo=/run/apt-ca.pem install -y --no-install-recommends --download-only grub-efi grub-efi-amd64-signed shim-signed cryptsetup-initramfs keyutils && \
    mkdir /installer-pool && mv /var/cache/apt/archives/*.deb /installer-pool/ && \
    apt-get clean && rm -rf /var/lib/apt/lists/* /tmp/velqora-packages /tmp/packages

COPY config/package-lists/installer-tools.list.chroot /tmp/installer-tools
RUN --mount=type=secret,id=apt_ca,target=/run/apt-ca.pem,mode=0444,required=true \
    apt-get -o Acquire::https::CaInfo=/run/apt-ca.pem --error-on=any update && \
    awk 'NF && $1 !~ /^#/ { print $1 }' /tmp/installer-tools | \
      xargs -r apt-get -o Acquire::https::CaInfo=/run/apt-ca.pem install -y --no-install-recommends -- && \
    test -s /var/cache/cracklib/cracklib_dict.pwd && command -v unsquashfs >/dev/null && \
    apt-get clean && rm -rf /var/lib/apt/lists/* /tmp/installer-tools

RUN --mount=type=secret,id=apt_ca,target=/run/apt-ca.pem,mode=0444,required=true \
    --mount=type=bind,source=config/package-lists/hardware-storage.list.chroot,target=/tmp/hardware-storage \
    --mount=type=bind,source=config/package-lists/software-center.list.chroot,target=/tmp/software-center \
    --mount=type=bind,source=config/hooks/live/0100-velqora-multiarch.hook.chroot,target=/tmp/velqora-multiarch \
    sed -i 's|^Components:.*|Components: main contrib non-free non-free-firmware|' /etc/apt/sources.list.d/debian.sources && \
    sh /tmp/velqora-multiarch -o Acquire::https::CaInfo=/run/apt-ca.pem && \
    awk 'NF && $1 !~ /^#/ { print $1 }' /tmp/hardware-storage /tmp/software-center | \
      xargs -r apt-get -o Acquire::https::CaInfo=/run/apt-ca.pem install -y --no-install-recommends -- && \
    # APT must refresh again AFTER the AppStream icon target snippets are installed. \
    apt-get -o Acquire::https::CaInfo=/run/apt-ca.pem --error-on=any update && \
    appstreamcli refresh-cache --force && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

RUN --mount=type=bind,source=config/includes.chroot,target=/tmp/velqora-overlay \
    --mount=type=bind,source=config/hooks/live/0900-velqora-desktop.hook.chroot,target=/tmp/velqora-desktop \
    --mount=type=bind,from=panel-build,source=/out,target=/tmp/velqora-panel \
    --mount=type=bind,from=monitor-build,source=/out,target=/tmp/velqora-monitor \
    set -eu; \
    panel_deb=$(find /tmp/velqora-panel -name 'lxqt-panel_*_amd64.deb' -print); \
    if dpkg --compare-versions "$(dpkg-deb -f "$panel_deb" Version)" gt "$(dpkg-query -W -f='${Version}' lxqt-panel)"; then \
        dpkg -i "$panel_deb"; \
    else \
        echo 'Panel patch package older than installed Debian package; refresh build caches.' >&2; exit 1; \
    fi; \
    monitor_deb=$(find /tmp/velqora-monitor -name 'lxqt-config_*_amd64.deb' -print); \
    test -f "$monitor_deb"; \
    if dpkg --compare-versions "$(dpkg-deb -f "$monitor_deb" Version)" gt "$(dpkg-query -W -f='${Version}' lxqt-config)"; then \
        dpkg -i "$monitor_deb"; \
    else \
        echo 'Monitor patch package older than installed Debian package; refresh build caches.' >&2; exit 1; \
    fi; \
    cp -a --no-preserve=ownership /tmp/velqora-overlay/. /; \
    sh /tmp/velqora-desktop; \
    kernel="$(basename "$(find /boot -maxdepth 1 -name 'vmlinuz-*' -type f | sort -V | tail -1)")"; \
    test -n "$kernel"; \
    version="${kernel#vmlinuz-}"; \
    update-initramfs -u -k "$version"; \
    test -s "/boot/initrd.img-$version"; \
    lsinitramfs "/boot/initrd.img-$version" > /tmp/initramfs-files; \
    grep -Fxq scripts/live /tmp/initramfs-files; \
    rm /tmp/initramfs-files; \
    test -e /usr/share/xsessions/lxqt.desktop; \
    systemctl --root=/ set-default graphical.target; \
    systemctl --root=/ enable NetworkManager.service lightdm.service; \
    apt-mark auto calamares; \
    # Calamares removes base.list before using only the ISO package pool. \
    printf '%s\n' \
      'deb https://deb.debian.org/debian trixie main contrib non-free non-free-firmware' \
      'deb https://deb.debian.org/debian trixie-updates main contrib non-free non-free-firmware' \
      'deb https://deb.debian.org/debian-security trixie-security main contrib non-free non-free-firmware' \
      > /etc/apt/sources.list.d/base.list; \
    rm /etc/apt/sources.list.d/debian.sources; \
    truncate -s 0 /etc/machine-id; \
    ln -sfn /etc/machine-id /var/lib/dbus/machine-id; \
    rm -f /usr/sbin/policy-rc.d /etc/dpkg/dpkg.cfg.d/docker /etc/apt/apt.conf.d/docker-*


FROM debian:trixie-slim AS image
ARG DEBIAN_FRONTEND=noninteractive
RUN sed -i 's|http://deb.debian.org|https://deb.debian.org|g' /etc/apt/sources.list.d/debian.sources
RUN --mount=type=secret,id=apt_ca,target=/run/apt-ca.pem,mode=0444,required=true \
    apt-get -o Acquire::https::CaInfo=/run/apt-ca.pem --error-on=any update && \
    apt-get -o Acquire::https::CaInfo=/run/apt-ca.pem install -y --no-install-recommends \
      grub-pc-bin grub-efi-amd64-bin xorriso mtools squashfs-tools apt-utils && \
    apt-get clean && rm -rf /var/lib/apt/lists/*
RUN --mount=type=bind,from=desktop,source=/,target=/live-root \
    --mount=type=bind,source=scripts/assemble-iso.sh,target=/tmp/assemble-iso.sh \
    bash /tmp/assemble-iso.sh /live-root /out

FROM scratch AS export
COPY --from=image /out/ /
