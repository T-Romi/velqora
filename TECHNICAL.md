# Velqora LXQt 0.7.8 for Debian 13

Velqora is a Debian 13 (Trixie) amd64 live desktop with LXQt on X11, Openbox, LightDM, NetworkManager, PipeWire, Firefox ESR, and FeatherPad. The Velqora logo appears in the boot menu, installer and its desktop shortcut, login screen, and bottom-left application menu.

## Try the live image

Boot `velqora-lxqt-debian13-amd64.iso` in a VM and choose **Velqora LXQt Live**. The live session logs in automatically. The ISO supports BIOS and UEFI with Secure Boot disabled.

Run the smoke launcher on a Linux machine with a graphical session and QEMU. It attaches only the read-only ISO.

```sh
./scripts/smoke-test.sh bios dist/velqora-lxqt-debian13-amd64.iso
./scripts/smoke-test.sh uefi dist/velqora-lxqt-debian13-amd64.iso
```

## Install with LUKS2

1. Boot the ISO and open **Install Velqora** on the desktop. Select **Execute** if the desktop displays a confirmation.
2. On **Partitions**, select the destination disk and choose **Erase disk**. This erases the selected disk. Test on a blank virtual disk or back up its contents first.
3. Check **Encrypt system** and enter a disk passphrase you can retrieve at boot. Create your login account in the following step.
4. Finish installation, eject the ISO, and reboot. Enter the disk passphrase at boot, then enter your account password at login.

The guided encrypted layout puts the system, home directories, and the optional swap file inside LUKS2. A separate 1.5 GiB ext4 `/boot` and the UEFI System Partition stay readable by the bootloader. Debian's initramfs unlocks the system volume with the disk passphrase. Manual encrypted layouts also need a separate unencrypted `/boot`.

The default guided disk swap choice creates an ext4 swapfile inside the system volume. Velqora now aims for installed RAM plus 1 GiB, leaving at least 4 GiB of free space after allocation. If space is insufficient, the installer retains the original 512 MiB paging-only file and logs that hibernation is unavailable. When a sufficiently large swapfile is created, the installer computes its physical page offset and filesystem UUID for initramfs and GRUB before generating the boot files. This retains the encrypted root layout rather than creating unencrypted swap. Select no swap only if disk-backed hibernation is not needed. Velqora uses compressed RAM for swap at a higher priority than this file. The same installer can install without encryption by leaving **Encrypt system** unchecked. It uses an offline package pool for bootloader dependencies. The installed system gets updates from Debian.

## Encrypted USB drives

Plug in a LUKS drive, select it in **Files** (PCManFM-Qt), and enter its passphrase. You can also unlock, mount, unmount, and lock it in **Disks**. Unmount and lock the drive before unplugging it.

To create an encrypted volume, select the removable drive in **Disks**, choose **Format Partition**, and select the password-protected Linux filesystem option. New encrypted volumes use LUKS2. Formatting erases the selected volume.

## Android USB file transfer

1. Unlock your phone and connect it with a USB data cable.
2. Open the phone's USB notification and choose **File transfer** or **File transfer / Android Auto**. Allow access if the phone asks.
3. Select the phone under **Devices** in **Files**. Open its internal storage to copy files in either direction.

On an existing Velqora installation, install the same support with APT, then sign out and back in.

```sh
sudo apt update
sudo apt install gvfs-backends gvfs-fuse libmtp-runtime
```

## Software Center

Open **Discover** from the System menu, search for an app, and open its page. Choose **Flathub** if the app has multiple sources, then select **Install**. The image registers the signed system-wide Flathub remote from its bundled configuration. Discover downloads the catalog when it has a network connection.

Open **System → Software Updates** to update Debian packages and Flatpak apps. Follow the confirmation prompts in the terminal. The update commands use nice +10 and low best-effort disk priority, so other applications get more time when they compete for resources.

PackageKit starts when Discover needs it. Velqora sets its daemon timeout to 60 seconds of inactivity, and PackageKit manages the exit after active work completes. An explicit timeout in `/etc/PackageKit/PackageKit.conf` takes precedence over the image setup default.

On an existing Velqora installation, add Discover and Flathub with these commands. Sign out and back in to see shortcuts for installed Flatpak apps.

```sh
sudo apt update
sudo apt install plasma-discover plasma-discover-backend-flatpak flatpak xdg-desktop-portal-lxqt xdg-desktop-portal-gtk
sudo flatpak remote-add --system --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
```

## Everyday applications and desktop defaults

| Purpose | Included program |
| --- | --- |
| Calculator | Qalculate! Qt |
| Task manager | Qps |
| Passwords / application secrets | GNOME Keyring and Seahorse |
| Audio and video | mpv (hardware decoding when safely supported) |
| Office | LibreOffice with Qt 6 integration |
| PDF and document viewer | Okular with extra document backends (default PDF viewer) |
| Paint | KolourPaint |
| Clipboard | Standard X11 clipboard (no resident history manager) |
| Recording | OBS Studio and Debian's extra OBS plugins |
| Archives | LXQt Archiver, with ZIP, 7-Zip and tar tools |
| Image editing | GIMP |
| Video editing | Kdenlive, FFmpeg and frei0r effects |
| Screen locking | slock (on-demand X11 locker) |
| Screenshots | ScreenGrab |

Right-click a local folder and choose **Open Terminal Here** to open QTerminal.
Right-click an archive to extract it, or select files and compress them using LXQt Archiver.
Drag an application from the menu onto the panel's Quick Launch area to pin its launcher.
Print Screen opens ScreenGrab for full-screen capture. Ctrl+Alt+T opens QTerminal. Alt+F1 opens or closes the LXQt application menu. Win+D shows the desktop and restores windows on a second press. Win+L and Ctrl+Alt+L lock using slock. NumLock remains enabled at login and on the greeter. See [KEYBOARD-SHORTCUTS.md](KEYBOARD-SHORTCUTS.md) for the complete shortcut audit, scope and limitations.

LXQt's custom screen lock command is `/usr/bin/slock`; the packaged XScreenSaver autostart is disabled. slock only runs while locking the screen. Type your login password and press Enter to unlock (there is no password text box). Check automatic idle locking and lock-before-suspend/hibernate in LXQt Power Management and Session Settings: the old XScreenSaver ten-minute timer is no longer present. Verify that the screen is locked on wake before relying on suspend security. GNOME Keyring remains enabled. Standard X11 copy/paste works, but clipboard history and persistence after a source application exits are no longer guaranteed.

Touchpads retain the native libinput X11 driver with tap-to-click, tap-and-drag, two-finger scrolling and disable-while-typing. The custom three-finger swipe helper is removed completely. No replacement gesture process is installed.

The custom Gaming Performance application, autostart monitor, GameMode and MangoHud are no longer bundled. Mesa OpenGL/Vulkan, 32-bit game libraries and controller rules remain available.

## Desktop idle activity and USB disks

The Docker-built image retains the minute-boundary panel clock patch. The removed gaming monitor is no longer started. No new periodic updater, file indexer or raw-input monitor is added. Security updates, power management, normal D-Bus services and the audio session remain enabled.

Files leaves removable volumes unmounted until you select them and skips thumbnail generation by default. Velqora uses Debian's ext4 format and mount defaults. After a quick format, ext4 can finish initializing inode tables during the first mounts. A large or slow drive can stay busy for a while as this one-time work completes. GNOME Disks' zero-overwrite erase option writes the entire selected volume and can take much longer than a quick format.

Earlier Velqora images forced initialization during formatting with `lazy_itable_init = false` in the `ext4` section of `/etc/mke2fs.conf`. On an existing installation you can remove that Velqora-added setting for future formats. Existing installations that also have `noinit_itable` in `/etc/udisks2/mount_options.conf` can remove that default and remount after restarting UDisks. Preserve any other local settings. Click a drive in Files to mount it and right-click to unmount or eject.

If the computer remains busy while idle, close applications, leave the USB disk connected, and run:

```sh
/usr/lib/velqora/idle-report --seconds 180 > ~/velqora-idle-report.txt
```

The report takes two snapshots and defaults to 60 seconds. It shows CPU busy time, per-device disk changes, interface traffic, and processes ranked by CPU use, main-thread context switches, and visible storage I/O. It also lists system and user timers and recent UDisks messages. Running it with sudo includes I/O counters for system processes. Processes that both start and exit between snapshots require a trace for attribution. Review device names, mount paths, and process names before sharing the report.

## Hibernation testing

Hibernation requires an installed system, enough free disk-backed swap, working kernel/firmware support and a valid resume configuration. The live ISO is not intended to hibernate. Existing 0.5.0 installations retain their old swap size; this update does not automatically resize an active swapfile or rewrite an existing boot configuration. Avoid testing with unsaved work or mounted filesystems that another OS may change while hibernated.

After a fresh installation and reboot, inspect the configuration:

```sh
swapon --show
cat /etc/initramfs-tools/conf.d/resume
cat /proc/cmdline
cat /sys/power/state
```

The installed system should have a disk-backed `/swapfile` at least as large as RAM and `resume=UUID=... resume_offset=...` on its boot command line. With work saved, test `systemctl hibernate` and verify that power-off and session restoration both work. Encrypted installs must be tested separately, and may require the normal LUKS passphrase at resume. A successful configuration is not proof that particular firmware supports hibernation. Do not move or recreate the swapfile without updating its offset and rebuilding the boot configuration.

Use `findmnt -t ext4 -o TARGET,OPTIONS` to inspect the effective settings of mounted ext4 volumes.

## Sound and memory under load

PipeWire uses RTKit to request realtime scheduling for its audio processing threads. Both 32-bit and 64-bit games using the PulseAudio client library connect to the same audio server. Choose the output device in **Volume Control** and use `pw-top` to inspect the audio graph and its `ERR` counters while a game runs. PipeWire negotiates its buffer size with the applications and devices in the graph.

The optional `filter-chain.service` starts when an audio filter profile is configured. For a personal profile, use `~/.config/pipewire/filter-chain.conf.d/`. For a machine-wide profile, use `/etc/pipewire/filter-chain.conf.d/`. Start it during the current session with `systemctl --user start filter-chain.service` after adding the configuration. PipeWire, its PulseAudio sockets, and WirePlumber handle regular audio.

From the source directory, run this on the desktop session as your regular user. You can repeat it while a game is running.

```sh
python3 scripts/check-audio.py
```

The check plays a short tone from a private directory in `/dev/shm`. You can pass a PCM WAV of at least 22 seconds as an argument. The script stages the input in RAM before playback so shared or removable storage cannot stall the test tone during sampling. It prints `pw-top` snapshots for the graph. Exit status 0 means the test stream recorded zero errors, 1 means it recorded errors, and 2 means the check could not complete. Inspect the output node's counters separately. An external recording is needed to verify what reaches a headset or speakers.

Velqora configures zram with LZ4 compression and a logical swap capacity of half the installed RAM, capped at 8 GiB. It allocates RAM as pages are stored and prefers zram over optional disk swap. Use `zramctl` and `swapon --show` to see how much each device is using and its priority. To compare paging with a CPU-bound game on your hardware, use the GRUB edit method above and append `systemd.zram=0` for one boot.

## ISO writing and torrents

KDE ISO Image Writer (`isoimagewriter`) writes hybrid bootable ISO images to USB drives. Select the destination carefully: writing an ISO erases its contents. qBittorrent (`qbittorrent`) is installed as the graphical BitTorrent client. Both come from Debian 13; neither is added to autostart.

## Typing languages

The bottom panel includes LXQt's native Keyboard Indicator beside the clock. US English is the only initial typing layout. Users can add any additional layouts they need. Alt+Shift cycles through configured layouts using XKB once more than one layout is configured, and the panel indicator allows switching with the mouse. To add, reorder or remove layouts, open Preferences → LXQt Settings → Keyboard and Mouse → Keyboard Layout. The desktop interface language is separate. These are fresh-account defaults; existing users can enable the Keyboard Indicator via Panel Settings and select their own layouts. No extra input-method daemon is required for standard XKB layouts. Caps Lock, Num Lock and Scroll Lock status labels are hidden by default in the panel; the keyboard layout indicator remains visible and users can enable the labels in Keyboard State Indicator settings. Num Lock itself remains enabled at login.

## Monitor settings persistence

LXQt 2.1.1 reacts to DRM device-change events by running its automatic monitor loader. The stock loader can apply a default extended layout if no saved configuration is usable at that instant. A display may transiently disappear or report different mode IDs around locking, power management or hotplug. Velqora rebuilds Debian's `lxqt-config` package with a targeted change: automatic loading no longer applies a synthesized default layout. It tries saved profiles in newest-first order after the current profile, clones the input configuration for each attempt, validates the mode's size and refresh rate rather than trusting a stale ID, and checks whether the backend actually applied the settings. If no profile is usable, the current X11 setup is left alone. This is not a polling daemon and does not disable locking, DPMS or suspend. Unknown monitor combinations can be configured manually in Monitor Settings.

In Monitor Settings use **Save** (not just Apply) and confirm the display change to retain the profile. Test lock/unlock, screen blanking, suspend/resume, external-monitor connect/disconnect, and reboot. Compare resolution, refresh rate, orientation and primary monitor before and afterward with `xrandr --current`. If a reset persists, run `/usr/lib/velqora/display-report > ~/velqora-display-report.txt` before and after the reset (use distinct filenames). This is read-only diagnostic output; it may contain monitor identifiers. Review it before sharing. The patch targets a verified upstream reset path, not a confirmed GPU-driver fault; real hardware testing remains necessary. A later Debian update may replace the patched package; rebuild the release with refreshed package indexes to reapply the patch after reviewing upstream changes.

## Verification

Version 0.7.1 changes the default typing layout to US English only. The build-time checks cover key desktop commands, the Quick Launch panel plugin, signed Flathub registration, and the installer swapfile integration. The static tests also verify the desktop associations, shortcut bindings, Openbox conflict removal and UDisks settings.

After building, test both live and installed sessions. Check menu branding, pinning by drag-and-drop, ZIP and 7z creation/extraction, the terminal context action in a folder with spaces, screenshots, clipboard text and images while the source application remains open, keyring unlock, Flathub catalog and app installation, GNOME Disks icons and power-off, NumLock, USB mount/eject and native touchpad scrolling. Open OBS and record a short clip. Verify GIMP and Kdenlive launch. Test the mounted-drive panel button using a volume label containing a space or #, Print Screen, Ctrl+Alt+T, Win+D, Alt+F1, Win+L and Lock Screen. Then check an idle session using the report above. Check physical touchpad/USB behavior on real hardware.

## Build the ISO

The build uses Docker with Buildx, a working Debian HTTPS connection, and a host CA bundle. It stages the Debian root filesystem and assembles a hybrid ISO without privileged container mounts. The standard host CA bundle is used by default. Set `VELQORA_APT_CA` to a different combined trust bundle when necessary. BuildKit mounts this file during package downloads and leaves it out of the image.

### Install build dependencies (Debian 13 host)

```sh
sudo apt update
sudo apt install docker.io docker-buildx
sudo systemctl enable --now docker
```

Verify that Docker and Buildx are available:

```sh
sudo docker info
sudo docker buildx version
```

### Build and verify the ISO

Extract the source archive, open a terminal in the extracted project directory, and run:

```sh
chmod +x build.sh
sudo VELQORA_FRESH_APT=1 ./build.sh
(cd dist && sha256sum -c SHA256SUMS)
```

If your user already has permission to access Docker, you can omit `sudo`. Membership in the Docker group grants root-equivalent privileges. For a cached build, omit `VELQORA_FRESH_APT=1`.

The output directory contains the ISO, its SHA-256 checksum, and a report identifying both El Torito boot entries. The build tracks Debian 13 security and point updates, so the exact package versions can change between builds. The ISO includes the package inventory at `/live/filesystem.packages`.

Use `VELQORA_FRESH_APT=1 ./build.sh` for a release build that refreshes Debian package indexes and rebuilds the patched LXQt packages as well as the desktop from the current repositories. The first build of the new monitor package requires additional build time and disk space.

The desktop profile also supports Debian's native `live-build` workflow. Use a Debian 13 amd64 host with `live-build` installed and an empty work directory. The native path does not include the patched panel or monitor packages; use Docker Buildx for the complete release and display-reset fix.

```sh
./configure.sh .live-build
cd .live-build
sudo lb build
```

## 0.7.3: File manager sorting

New live and installed user profiles sort files by modification time in descending order (newest first within the existing folder grouping). Users can change this in View → Sorting. Existing user settings and desktop icon sorting are not overwritten.

## 0.7.2: Discover icons and USB disk investigation

Discover now explicitly includes Debian's recommended 64/128 pixel and HiDPI catalog icon downloads, Breeze's KDE Frameworks icon library, and KDE's Qt Quick desktop and icon theme modules. The build refreshes the AppStream cache. This does not install Plasma as a desktop or add a login service. On an existing installation, close Discover, install these packages, refresh the caches and reopen it:

```sh
sudo apt update
sudo apt install apt-config-icons apt-config-icons-hidpi apt-config-icons-large apt-config-icons-large-hidpi libkf6breezeicons6 qml6-module-org-kde-desktop qml6-module-org-kde-iconthemes
sudo apt update
sudo appstreamcli refresh-cache --force
sudo flatpak update --system --appstream flathub
```

Missing upstream catalog artwork may still use a generic icon. Visual verification needs a running desktop.

### Trace the external HDD without waking it intentionally

The trace can show journal commits, filesystem activity, and SCSI queries for the selected device. Disk counters can stay flat during control requests, and the USB bridge can perform work on its own. A short sample can miss intermittent activity.

With the disk already connected, identify its whole-disk name using kernel sysfs information (no filesystem probes):

```sh
lsblk -o NAME,TRAN,ROTA,SIZE,MOUNTPOINTS
```

Replace `sdb` below with the correct USB disk. Save reports to the internal disk, never to the external HDD under test. Run a mounted idle test, then safely unmount using Files and repeat. Leave the disk connected throughout each test.

```sh
sudo /usr/lib/velqora/disk-trace /dev/sdb 180 > ~/hdd-mounted.txt
# after safely unmounting the volume:
sudo /usr/lib/velqora/disk-trace /dev/sdb 180 > ~/hdd-unmounted.txt
```

If tracefs is not mounted, run `sudo mount -t tracefs tracefs /sys/kernel/tracing` before tracing. This helper only uses kernel counters, sysfs, mountinfo and a private ftrace instance. It does not open the block device, run SMART, flush data, alter mount options or start a persistent service. It traces block submission and dispatch, ext4 initialization and metadata, JBD2 commits, and SCSI commands when the kernel provides those tracepoints. Device-mapper holders existing at the start of the trace are included. Ctrl+C stops a recording early; the helper cleans up its private tracing instance. Review mount paths and process names for privacy before sharing.

`ext4_lazy_itable_init` identifies deferred inode-table initialization. `jbd2` identifies the journal commit and block queue events can help identify the writer. SCSI TEST_UNIT_READY and ATA PASS-THROUGH can appear with unchanged sector counts. The trace header shows whether the kernel marks the device as removable, its supported media-change events, and the device and default polling intervals. A device interval of `-1` inherits the default. If the LED flashes without a matching event, check trace coverage and buffer overruns before attributing the activity to the enclosure.

## 0.7.6: Reduce resident desktop processes

CopyQ and its plugins, XScreenSaver, and the custom gesture helper are removed. The native Openbox desktop toggle is bound to Win+D, and the LXQt menu to Alt+F1. slock replaces the screen locker. Rebuild and compare idle RSS/PSS, CPU use and responsiveness under identical conditions. This is a source update for new images, not an in-place migration of installed user settings.


## 0.7.7: Windows-style shortcuts

Openbox owns window management. LXQt owns the menu and Run dialog. The latency revision removes the xcape package and standalone Win-key autostart from the image. For an existing installation that has the old configuration, disable **Windows key menu** in LXQt Session Settings or remove the obsolete autostart entry if it came from Velqora, then sign out and back in.

## 0.7.8: Fullscreen Start menu access

The existing LXQt Fancy Menu global shortcut callback now requests minimization of the active managed X11 fullscreen window before opening the menu. It reuses the panel backend and existing popup timer; no new services. This is not a universal override of exclusive X11 keyboard or pointer grabs. Full build and physical game testing are required. Use build.sh; legacy live-build does not compile the panel patch.
