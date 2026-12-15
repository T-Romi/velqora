<div align="center">
  <img src="config/includes.chroot/usr/share/icons/hicolor/scalable/apps/velqora.svg" alt="Velqora logo" width="112" />

  <h1>Velqora</h1>
  <p><strong>Less overhead. More control. Every millisecond matters.</strong></p>
  <p>A performance-first Linux distribution designed for minimum input latency,<br />consistent frame times and minimal background activity.</p>

  <img alt="Version 0.7.8" src="https://img.shields.io/badge/version-0.7.8-309bba?style=flat-square" />
  <img alt="Debian 13" src="https://img.shields.io/badge/base-Debian%2013-A81D33?style=flat-square&logo=debian" />
  <img alt="LXQt and X11" src="https://img.shields.io/badge/desktop-LXQt%20%2F%20X11-65d9ca?style=flat-square" />
  <img alt="amd64" src="https://img.shields.io/badge/architecture-amd64-11283c?style=flat-square" />
  <img alt="In development" src="https://img.shields.io/badge/status-in%20development-e0a04b?style=flat-square" />

  <p><a href="#design-philosophy">Philosophy</a> · <a href="#features">Features</a> · <a href="#build-velqora">Build</a> · <a href="#performance-and-validation">Performance</a> · <a href="#contributing">Contribute</a></p>
</div>

---

## What is Velqora?

Velqora is a general-purpose, performance-focused Linux distribution built on Debian 13. It is designed for people who demand responsive input, predictable performance and a desktop that stays out of the way — particularly in highly competitive games where timing and consistency matter.

From fast-paced shooters to competitive Minecraft PvP, the ambition is the same: reduce avoidable operating-system overhead and leave more resources available for the applications that matter.

Velqora is not exclusively a gaming distribution. It combines a lightweight, familiar desktop with the tools needed for everyday computing, work and content creation, on both older and modern hardware.

## Design philosophy

| Principle | What it means |
| :--- | :--- |
| **Minimum practical input latency** | Prioritize responsive keyboard and mouse input and avoid unnecessary interception or processing. |
| **Consistent frame times** | Value smooth, predictable delivery of frames rather than peak FPS alone. |
| **Minimal background activity** | Prefer event-driven components and on-demand tools over unnecessary resident services or polling. |
| **Efficient resource usage** | Keep avoidable CPU, RAM and storage overhead low, especially on modest hardware. |
| **Familiar desktop** | Provide intuitive window management, a conventional taskbar and useful Windows-style keyboard shortcuts. |
| **Stability without shortcuts** | Retain essential security, filesystem integrity and hardware support; prefer mature upstream software. |

> The goal is not to make Linux do nothing. It is to make Linux do only what it needs to do, when it needs to do it.

## Features

### A lightweight foundation

- Debian 13 (Trixie), LXQt, X11 and Openbox.
- No additional desktop compositor explicitly bundled.
- Native libinput support, with no custom touchpad gesture daemon.
- On-demand `slock` screen locking and standard X11 clipboard without a resident clipboard-history manager.
- No custom gaming optimizer or automatically running game-monitoring application.
- Targeted display-profile persistence and panel-clock improvements in the Docker-built image.

### Graphics, audio and memory

- Mesa OpenGL and Vulkan support, with 32-bit graphics libraries for compatible games.
- PipeWire audio with RTKit scheduling support.
- LZ4-compressed zram, with optional disk-backed swap on installed systems.
- Hardware acceleration where supported by the device and driver.

### A desktop that feels familiar

| Shortcut | Action |
| :--- | :--- |
| `Alt + F1` | Toggle application menu |
| `Win + D` | Show desktop / restore windows |
| `Win + E` | Open file manager |
| `Win + ← / →` | Snap window to the left or right |
| `Win + L` | Lock screen |
| `Ctrl + Shift + Esc` | Open task manager |
| `Ctrl + Alt + T` | Open terminal |
| `Alt + Shift` | Switch configured typing languages |

Alt+F1 opens the menu through LXQt. While a managed fullscreen window is focused, the shortcut requests minimization first so the taskbar can become available. Openbox handles window management through native shortcuts. The Win key is a modifier. See the [complete shortcut reference](KEYBOARD-SHORTCUTS.md).

### Ready for everyday use

| Category | Included software |
| :--- | :--- |
| Desktop essentials | PCManFM-Qt, QTerminal, Qps, Qalculate! Qt, LXQt Archiver |
| Web and software | Firefox ESR, Discover, Flatpak and Flathub |
| Media and creativity | mpv, OBS Studio, GIMP, Kdenlive, KolourPaint |
| Productivity | LibreOffice, Okular, FeatherPad |
| Utilities | qBittorrent, ISO Image Writer, GNOME Disks, ScreenGrab |

The included applications are intended to be available when needed, not to run continuously simply because they are installed.

## Build Velqora

The recommended build uses Docker Buildx on a Debian 13 host. It needs access to Debian's repositories, sufficient disk space and a readable host CA bundle. Discover loads the signed Flathub catalog when the installed system goes online.

### 1. Install dependencies

```bash
sudo apt update
sudo apt install docker.io docker-buildx
sudo systemctl enable --now docker
```

### 2. Verify the build environment

```bash
sudo docker info
sudo docker buildx version
```

### 3. Build the ISO

Open a terminal in the Velqora source directory:

```bash
chmod +x build.sh
sudo VELQORA_FRESH_APT=1 ./build.sh
```

The resulting ISO is written to:

```text
dist/velqora-lxqt-debian13-amd64.iso
```

### 4. Verify the image

```bash
(cd dist && sha256sum -c SHA256SUMS)
```

For a cached build, omit `VELQORA_FRESH_APT=1`. If Docker access is already configured for your user, `sudo` is not required.

### Try before installing

Velqora supports live boot on amd64 systems using BIOS or UEFI with Secure Boot disabled. The graphical Calamares installer offers guided installation and optional LUKS2 encryption.

With QEMU installed on a Linux desktop, try the live image:

```bash
./scripts/smoke-test.sh bios dist/velqora-lxqt-debian13-amd64.iso
./scripts/smoke-test.sh uefi dist/velqora-lxqt-debian13-amd64.iso
```

**Back up your data before installation.** Guided erase-disk installation and writing an ISO to a USB drive destroy data on the selected destination. Test in a virtual machine first.

## Performance and validation

Velqora's performance objectives are engineering targets, not published benchmark results. The current development release has not yet completed full ISO and physical-hardware validation.

| Metric | Engineering objective |
| :--- | :--- |
| Input-to-display latency | Minimum practical latency with no measurable avoidable regressions |
| Frame times | Stable delivery under gaming load |
| Idle CPU | As close to zero as practical between necessary events |
| Memory | Minimize resident overhead |
| CPU wakeups | Avoid unnecessary periodic wakeups |
| Storage | Minimize avoidable idle I/O without compromising filesystem safety |

Actual results depend on hardware, drivers, application settings and workload. Lower idle RAM or CPU usage does not by itself prove lower input latency. Velqora does not claim to outperform Windows or other Linux distributions without controlled measurements.

## Development roadmap

- [ ] Establish reproducible baselines against earlier Velqora releases.
- [ ] Audit background services, memory usage and CPU wakeups.
- [ ] Benchmark input-to-display latency, frame-time percentiles and gaming performance.
- [ ] Validate display persistence, USB storage, suspend, hibernation and screen locking on real hardware.
- [ ] Test across older and modern PCs with supported graphics hardware.
- [ ] Stabilize installation and desktop behavior for a public stable release.

## Documentation

- [Technical guide](TECHNICAL.md) — installation, storage, display settings, troubleshooting and build details.
- [Keyboard shortcuts](KEYBOARD-SHORTCUTS.md) — complete binding reference and known limitations.

## Contributing

Bug reports, reproducible benchmarks, compatibility testing and carefully scoped improvements are welcome. When reporting a performance problem, include the Velqora version, CPU/GPU, RAM, driver version, display refresh rate, whether the session is live or installed, and the steps to reproduce it.

Performance changes should be supported by before-and-after measurements whenever possible. Improvements should preserve security, reliability and usability rather than trade them for speculative gains.

## Acknowledgements

Velqora builds on the work of Debian, LXQt, Openbox, Mesa, the Linux kernel, PipeWire, Calamares and the wider free and open-source software community. Included upstream software retains its respective licenses.

---

<div align="center">
  <strong>VELQORA</strong><br />
  <sub>Designed for responsiveness. Built for everyday use. Driven by performance.</sub>
</div>
