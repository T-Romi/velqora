# AGENTS.md — Velqora engineering instructions

## Mission

Velqora is a general-purpose, performance-first Linux distribution designed for the lowest practical keyboard, mouse and input-to-display latency, consistent frame times, and minimal unnecessary background activity. It must remain reliable, easy to use, and visually familiar to Windows users on both old and modern PCs.

Extreme competitive gaming (including Minecraft PvP) is a demanding validation workload, not the only purpose of the OS. Do not turn Velqora into a game-specific distribution or bundle gaming utilities merely because they are popular.

Treat performance as a measurable engineering objective, not a marketing claim. The aim is to improve on earlier Velqora builds under equivalent test conditions. Use only Velqora releases or commits as performance baselines; do not require benchmarking other distributions. Never claim that this has been achieved without evidence.

## Priorities and decision rules

1. Preserve security, data integrity, hardware compatibility and reliable boot/install/recovery.
2. Minimize actual input latency and frame-time spikes under load; prioritize consistency over headline FPS.
3. Minimize idle CPU work, wakeups, resident memory, and unnecessary disk activity.
4. Preserve everyday usability, Windows-like controls, and a polished, lightweight desktop.
5. Prefer maintainability, small changes, mature upstream implementations and reproducible builds over clever custom optimizations.

Do not sacrifice an earlier priority for a later one without explaining the trade-off and obtaining maintainer approval. Prefer removing redundant work to adding a new optimization daemon. Do not optimize a proxy metric at the expense of real responsiveness.

## Current architecture and scope

The current development checkpoint is 0.7.8, based on Debian 13 (Trixie), amd64, LXQt, X11, Openbox, Mesa, PipeWire, Calamares and Docker Buildx. The repository is the source of truth; verify actual versions, dependencies and behavior rather than relying on this description if it becomes stale.

- Keep Debian's stable package ecosystem and security updates. Prefer native Debian packages and upstream functionality; use signed Flathub for applications when justified.
- Keep the current desktop architecture unless the maintainer requests a migration. Do not rewrite the desktop or switch the base distro as a shortcut around bugs.
- Support hardware acceleration where available, including Mesa OpenGL/Vulkan and necessary 32-bit graphics compatibility. Never assume that a GPU supports Vulkan or a particular codec; handle old hardware gracefully.
- Keep the desktop free of an additional compositor by default unless evidence and maintainer approval justify a change. Do not forcibly disable application-specific synchronization settings.
- Maintain the existing everyday application set unless removal/replacement is explicitly approved. Installed packages are not necessarily running processes; measure the difference.
- CopyQ, XScreenSaver, the custom gesture helper and the custom Gaming Performance program were intentionally removed. Do not silently reintroduce them, GameMode or similar tools. Keep ordinary clipboard functionality and native libinput touchpad support.
- Use the existing on-demand slock integration, with correct lock/unlock, suspend and hibernate behavior. Validate authentication and automatic locking rather than assuming an invocation is secure.
- Use native LXQt and Openbox shortcuts. The latency revision removes xcape and the standalone Win tap based on paired input measurements.

## Work to do first: performance and stability

Freeze feature expansion until the known regressions are understood. When asked to improve performance, begin with an audit and baseline, not a bundle of speculative tweaks.

- Compare the current checkout against one available earlier known-good Velqora release or commit (0.4.x if available) when investigating a regression. Otherwise, use the immediate pre-change Velqora checkout as the baseline. Record the exact versions. Do not require multiple historical releases or other distributions. If an older baseline is unavailable, use the current pre-change measurements and disclose the limitation.
- Inventory installed packages, enabled/active system and user services, sockets, timers, XDG autostarts, D-Bus activation, background app helpers, polling and wakeups. Distinguish a running process from a sleeping process or merely installed package.
- Investigate reported increases in input latency and idle RAM; determine which process or subsystem owns the extra memory. Compare display refresh rates, GPU rendering paths, CPU frequency behavior, thermal limits, interrupts, memory pressure, storage and X11 input configuration.
- Audit custom LXQt panel/clock and monitor patches, desktop initialization hooks and helper programs against upstream. Verify their necessity and effects before changing or deleting them.
- Investigate mounted USB HDD activity using kernel traces, including ext4lazyinit, JBD2, filesystem access, UDisks/SMART/SCSI commands and USB bridge behavior. Compare mounted and unmounted conditions. Do not assume every LED blink means disk writes, or that noinit_itable eliminates all activity. Do not defer essential maintenance indefinitely to achieve an idle target.
- Evaluate Discover/PackageKit/Flatpak and other background integrations for avoidable activity after applications close. Do not replace a software center solely because another appears lighter.
- Make logically scoped changes. Use targeted before/after tests for the affected subsystem when performance may change, and revert or revise changes that regress important metrics. Group compatible fixes where sensible to avoid repeated expensive ISO builds. Keep unrelated fixes out of performance experiments.

## Performance acceptance criteria

These are targets, not established results. No fixed RAM or latency number is guaranteed across hardware.

| Metric | Goal and measurement |
| --- | --- |
| Idle CPU | Aim below 0.5% mean total CPU usage where feasible, with the desktop idle; also inspect bursts and sustained activity. |
| Wakeups | Minimize unnecessary periodic wakeups; use supported tools such as powertop/perf and inspect interrupts and CPU idle residency. |
| Idle memory | Reduce resident PSS and improve MemAvailable; report swap/zram and memory pressure separately. Do not count reclaimable file cache as wasted RAM. |
| Input latency | Reduce median and tail input-to-display latency; no reproducible regression. Software timestamps are partial measurements, not end-to-end latency. |
| Gaming | Preserve or improve average FPS, 1% lows, p95/p99 frame times and stutter frequency on repeatable workloads. |
| Idle disk | Near-zero avoidable I/O between necessary maintenance events; identify any recurring source. |
| Power and heat | Avoid unnecessary CPU/GPU activity and thermal throttling; test AC and battery where relevant. |
| Reliability | No regression in boot, install, updates, security, data integrity, device compatibility or desktop functionality. |

Benchmark protocol (proportional to the task):

- Start with inexpensive source checks and targeted diagnostics. Benchmark only the metrics plausibly affected by the change; do not run a complete performance suite for documentation, cosmetic changes or unrelated fixes. Use one Velqora baseline per investigation unless a specific regression requires another. Reserve full-system benchmarks and ISO/VM test matrices for release candidates, major architectural changes or explicit maintainer requests.

- Use identical hardware, firmware, game/Java versions, scene, settings, resolution, refresh rate, VSync/FPS cap, drivers (where comparable), network conditions and power source. Document unavoidable differences. Prefer repeatable offline workloads for latency/FPS comparisons; separate network latency from input latency.
- Compare live USB to live USB and installed OS to installed OS. Do not confuse SquashFS/overlay or USB storage bottlenecks with an installed-system regression.
- For idle tests, wait for boot/login initialization to settle, leave the desktop untouched, and record a representative interval (e.g. five minutes, plus a longer trace for intermittent activity). Use lightweight diagnostics; account for observer overhead.
- Use consistent warm-up. Begin with a short representative run; repeat when results are noisy, a regression is suspected, or a performance claim requires stronger evidence (at least three runs where feasible in those cases). Report variability rather than cherry-picking a best run. For real input-to-display latency use an external high-speed camera or suitable hardware measurement when available; explicitly label any software-only proxy.
- Prefer the available target hardware, such as the Dell Inspiron N5110 (Sandy Bridge, Intel HD 3000 / NVIDIA GT 525M). Test additional hardware only when relevant to a change or release validation and available; do not require a hardware matrix for routine tasks. Test only hardware and GPU APIs actually supported. VMs are suitable for functional tests, not physical input latency or GPU performance claims.
- Record commit/build ID, package/kernel versions, environment, commands, raw results, units, and limitations. If performance cannot be measured, say so and provide an exact reproducible test procedure. Do not label an unmeasured optimization a success.

Useful diagnostics include vmstat, pidstat, iostat, /proc/pressure, /proc/*/smaps_rollup, systemd-analyze, systemctl (system and user), xrandr, glxinfo -B, libinput list-devices, and targeted kernel tracing. Some tools require additional packages or privileges; prefer optional test tools over shipping them as runtime services. Never log actual keystrokes or passwords.

## Desktop behavior to preserve and verify

- Alt+F1 opens or closes the application menu. The Windows key acts as a modifier. Win+D toggles desktop visibility and restores windows; Win+E opens PCManFM-Qt; Win+L locks; Win+R runs a command; Win+arrow keys perform window management. Preserve documented shortcuts in KEYBOARD-SHORTCUTS.md and check for conflicting Openbox/LXQt/XKB grabs. Keep Ctrl+Alt+T, Ctrl+Shift+Esc, Alt+Tab, Alt+F4 and screenshot shortcuts functional.
- Default typing layout is English (US) only. Users can add languages; Alt+Shift switches configured layouts and the panel layout indicator remains visible. Caps Lock, Num Lock and Scroll Lock indicators are hidden by default; NumLock itself is enabled on login.
- File manager: PCManFM-Qt, modification time descending (newest first); working Open Terminal Here, Extract Here and Compress via QTerminal/LXQt Archiver. Preserve the user's ability to change preferences.
- Bottom panel: visible Velqora logo, application pinning, taskbar, Show Desktop and removable-device integration. Correct file and icon associations, including GNOME Disks and Discover.
- Monitor resolution, refresh rate, orientation and layout must persist across lock/unlock, display power saving and suspend. Do not let transient DRM events reset working configurations. Test hotplug and changed monitor combinations as well.
- Provide working signed Flathub access by default, correct icons, standard native desktop apps, and no unsolicited first-login downloads.
- Maintain safe USB HDD mount/unmount and power-off/eject, encrypted storage, native touchpad scrolling, secure screen locking, suspend, hibernation and recovery. Hibernation needs sufficient disk swap and correct resume configuration; zram alone is not a resume device.
- Apply distribution defaults to new profiles without overwriting existing user customizations unless an explicitly requested migration requires it.

## Implementation safeguards

- Prefer event-driven existing components and on-demand utilities. No new always-running helper, input interception layer, periodic polling, autostart program, indexing daemon or custom performance service without demonstrated need, alternatives, measured cost and maintainer approval.
- Do not disable security mitigations, authentication, signed package verification, filesystem journaling, write barriers, integrity checking, essential updates or hardware safety mechanisms for speed. Do not introduce unsafe real-time priorities, blanket IRQ pinning, forced CPU clocks, universal sysctl recipes or aggressive disk spin-down policies without evidence and a reviewed scope.
- Prefer upstream patches or minimal documented downstream patches. Explain every custom patch, pin its compatible source version where needed, and verify that it actually applies. Fail clearly on incompatible upstream changes; never silently produce an unpatched release when a patch is required.
- Keep package manifests explicit, lean and valid for Debian 13. Check required integrations when APT recommends are disabled. Audit dependency and runtime impact; do not remove essential packages to improve a RAM chart.
- Keep build scripts noninteractive where feasible, idempotent, correctly quoted, and fail-fast with useful diagnostics. Use temporary directories and cleanup safely. Require elevated privileges only where necessary, never broad passwordless sudo. Preserve reproducibility and record actual dependency versions for benchmarks.
- Inspect git status and existing modifications before editing; preserve user changes. Do not reset, force-push, publish, rewrite history, format/mount real disks, alter host security, install host packages or make other destructive or privileged host changes without authorization. Use disposable VMs or loopback images for installer/storage tests.
- Do not hide warnings, suppress failing checks or change expected results just to pass tests. Investigate failures and add targeted regression coverage. Do not invent build/test results.
- Preserve upstream licenses and notices. Check redistribution and patent/licensing implications of bundled software and codecs; flag missing project licensing instead of selecting a license without approval.

## Repository map and build/test workflow

Read README.md, TECHNICAL.md and KEYBOARD-SHORTCUTS.md, then inspect the relevant code. Important paths in the current tree:

- `build.sh`, `Dockerfile`: canonical Docker Buildx release path.
- `configure.sh`, `config/hooks/live/`: native live-build path and desktop hooks; check shared behavior and document deliberate differences. The native path currently lacks the custom panel/monitor packages.
- `config/package-lists/`: package selection.
- `config/includes.chroot/`: filesystem overlay, XDG defaults, autostart, helpers and installer settings.
- `config/patches/`, `scripts/build-lxqt-panel.sh`, `scripts/build-lxqt-config.sh`, `scripts/patch-monitor.py`: downstream package builds and patches.
- `scripts/check-source.py`: offline source/configuration tests; not a runtime test.
- `scripts/smoke-test.sh`: QEMU BIOS/UEFI live boot checks.

Run the following as appropriate from the repo root:

```bash
python3 scripts/check-source.py
bash -n build.sh
docker buildx version
docker info
./build.sh
(cd dist && sha256sum -c SHA256SUMS)
./scripts/smoke-test.sh bios dist/velqora-lxqt-debian13-amd64.iso
./scripts/smoke-test.sh uefi dist/velqora-lxqt-debian13-amd64.iso
```

For a fresh release build, use `VELQORA_FRESH_APT=1 ./build.sh` (sudo only if required and authorized). Do not mix a fresh package refresh into a controlled performance comparison without documenting it. Host setup instructions are in README.md. Verify Docker/Buildx and sufficient resources before starting expensive builds; retain full build logs and propagate errors. Do not report smoke tests as passed merely because QEMU started; observe the actual boot and desktop. Exercise Calamares in a disposable VM, boot the installed system, and validate desktop behavior. Verify encryption, lock/authentication, resume and data integrity as applicable before declaring release readiness.

## Working agreement and completion report

For every task: inspect the relevant source; state the cause or hypothesis where applicable; make the smallest justified change; test at the appropriate level; update documentation/tests when behavior changes. Establish a baseline only when needed for a performance-sensitive change. Avoid redundant builds and stop testing once the relevant acceptance criteria are supported; disclose remaining limitations. For audit-only requests, report findings before editing. Do not spend limited agent usage on unrelated refactors, redundant rebuilds or unnecessary feature expansion.

At completion report:

- What changed and why, with affected files.
- What was tested, including exact commands, failures and results.
- Before/after performance evidence when applicable, including regressions and uncertainty.
- What remains unverified (e.g. full ISO, physical hardware, actual input latency), blockers, trade-offs and next reproducible test.

A syntax check is not a successful package build. A package build is not a boot test. A VM boot is not real hardware validation. Low idle CPU or RAM is not proof of low latency. Never promise 100% reliability or publish performance claims without evidence.

**The standard: less overhead, more control, every millisecond matters — without breaking a reliable general-purpose OS.**
