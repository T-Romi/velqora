# Velqora 0.7.8 keyboard shortcut audit

## Windows-like defaults

| Shortcut | Action | Owner |
|---|---|---|
| Win+D | Show desktop / restore windows | Openbox |
| Win+E | Open PCManFM-Qt file manager | Openbox |
| Win+L | Lock via slock | Openbox |
| Win+R | LXQt Run dialog | LXQt |
| Win+I | LXQt settings | Openbox |
| Win+P | Monitor settings (not Windows projection flyout) | Openbox |
| Win+Up | Maximize | Openbox |
| Win+Down | Restore maximized window, otherwise minimize | Openbox |
| Win+Left/Right | Snap to left/right half of current monitor | Openbox |
| Win+Alt+Up/Down | Snap to top/bottom half | Openbox |
| Win+Shift+Left/Right | Move to previous/next monitor | Openbox |
| Win+Ctrl+Left/Right | Switch workspace without wrapping | Openbox |
| Win+Ctrl+D | Add workspace at end (does not automatically switch) | Openbox |
| Win+Ctrl+F4 | Remove current workspace, moving its windows | Openbox |
| Win+Tab | Cycle windows across workspaces (not thumbnail Task View) | Openbox |
| Win+Shift+S | Select screenshot region in ScreenGrab | Openbox |
| Ctrl+Shift+Esc | Qps task manager | Openbox |
| Alt+Tab / Alt+Shift+Tab | Next / previous window | Openbox |
| Alt+F4 | Close window | Openbox |
| Alt+Space | Window menu | Openbox |
| Alt+Print | Active window screenshot in ScreenGrab | Openbox |
| Print | Full-screen screenshot in ScreenGrab | LXQt |
| Alt+F1 | Toggle application menu and request minimization of a managed fullscreen window first | LXQt |
| Alt+F2 | Run dialog | LXQt |
| Ctrl+Alt+T | Terminal | LXQt |
| Ctrl+Alt+L | Lock via slock | LXQt |
| Alt+Shift | Switch input layouts, once multiple layouts exist | XKB |

## Audit of inherited defaults

0.7.6 did not implement tapping Win alone; it only bound Win+D and Win+L explicitly in the Openbox patch. Packaged Openbox defaults vary by file: the upstream-style configuration also has Win+E bound to an obsolete Konqueror command, Win+Shift+arrows for directional focus, Alt+Print for a scrot selection, Alt+Escape for lowering windows, Ctrl+Alt+arrows to switch desktops, Alt+Shift+arrows to move windows, Win+F1–F4 to select desktops and Ctrl+Alt+Tab for extended cycling. The new patch explicitly replaces conflicting actions and preserves nonconflicting defaults, including brightness, volume and hardware keys. LXQt's packaged Ctrl+Alt+E and Ctrl+Alt+I remain file manager and web browser shortcuts when present. No custom global binding for Ctrl+C/V/X/Z/A, F2, Delete, or other application-specific keys: apps handle those themselves. Ctrl+Alt+Delete and VT-switch shortcuts remain system-controlled, not the Windows security screen.

The build filters conflicting modifier orders in packaged LXQt defaults and Openbox's top-level keys, and retains unrelated settings. Existing user configurations are not overwritten by a rebuilt image. Exact retained shortcuts depend on the Debian package version; inspect `~/.config/lxqt/globalkeyshortcuts.conf` and `~/.config/openbox/` (or packaged `/etc/xdg/openbox/`) in the installed session.

## Limits and performance

The Win key acts as a modifier. Use Alt+F1 or click the panel icon to open the menu. The previous standalone Win tap used xcape, which observed X11 keyboard events. In a one-vCPU QEMU test under CPU contention, median synthetic X11 event delivery was 1.98 ms with xcape off and 4.34 ms with it on. The current image omits the helper. Physical input-to-display latency depends on the keyboard, mouse, display, drivers, and game.

## Verification on actual desktop

After a fresh boot, press Alt+F1 twice to open and close the menu. Check Win+D, Win+E, Win+R, and Win+L. With two windows open, test snapping, maximize, restore, minimize, and Show Desktop. Check both Super keys as modifiers and verify screenshot and language-switching shortcuts. Test a two-monitor setup separately.

## Fullscreen menu behavior (0.7.8)

The existing Fancy Menu shortcut handler requests minimization of the active managed fullscreen window on X11, then uses its existing delayed popup. Ordinary windows remain unchanged. Restore the game from the taskbar or Alt+Tab. No new resident process or polling is introduced. If an application exclusively grabs the keyboard, the X11 shortcut may never reach LXQt. Use the game’s pause menu, windowed/borderless mode, or Alt+Tab/Win+D if available. A minimized managed window normally loses its pointer grab, but game-specific behavior must be tested. Test Alt+F1 in Minecraft fullscreen, cursor access to the taskbar, restore from taskbar, Win+D and Win combinations. Test with a normal window and verify screen locking remains intact. The Docker build includes this panel patch; the legacy live-build configuration does not compile patched panel packages.
