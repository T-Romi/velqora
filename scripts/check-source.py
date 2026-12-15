#!/usr/bin/env python3
"""Offline checks for the desktop defaults; no claim of runtime verification."""
from pathlib import Path
import configparser
import re
import subprocess
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[1]
overlay = root / 'config/includes.chroot'
manifest = set()
for p in (root / 'config/package-lists').glob('*.list.chroot'):
    manifest.update(line.split()[0] for line in p.read_text().splitlines()
                    if line.strip() and not line.lstrip().startswith('#'))
required = {'qalculate-qt','qps','gnome-keyring','libpam-gnome-keyring','seahorse',
            'mpv','libreoffice','libreoffice-qt6','kolourpaint',
            'obs-studio','obs-plugins','lxqt-archiver','qterminal','screengrab','numlockx',
            'scrot','suckless-tools','gimp','kdenlive','ffmpeg','frei0r-plugins','adwaita-icon-theme','adwaita-icon-theme-legacy','flatpak','plasma-discover-backend-flatpak','lxqt-config','x11-xkb-utils','isoimagewriter','qbittorrent','okular','okular-extra-backends'}
required.update({'apt-config-icons','apt-config-icons-hidpi','apt-config-icons-large','apt-config-icons-large-hidpi','libkf6breezeicons6','qml6-module-org-kde-desktop','qml6-module-org-kde-iconthemes'})
assert required <= manifest, required - manifest
assert not {'gamemode','libgamemodeauto0','mangohud','file-roller','copyq','copyq-plugins','xscreensaver','xcape','kdeconnect'} & manifest
assert not list(overlay.rglob('*velqora-gaming*'))
for p in root.rglob('*'):
    if p.is_file() and (p.suffix == '.sh' or p.name.endswith('.hook.chroot') or p.name in ('updates','configure-resume','display-report')):
        first = p.read_text().splitlines()[0]
        subprocess.run(['bash' if 'bash' in first else 'sh','-n',str(p)],check=True)
for p in overlay.rglob('*.desktop'):
    c = configparser.ConfigParser(interpolation=None); c.read(p)
    assert c.has_section('Desktop Entry'), p
    assert c['Desktop Entry']['Type'] == 'Application', p
c = configparser.ConfigParser(interpolation=None)
c.read(overlay/'etc/skel/.config/pcmanfm-qt/lxqt/settings.conf')
assert c['System']['Terminal'] == 'qterminal'
assert c['System']['Archiver'] == 'lxqt-archiver'
assert c['Volume']['MountRemovable'] == 'false'
assert c['Thumbnail']['ShowThumbnails'] == 'false'
assert c['FolderView']['SortColumn'] == 'mtime'
assert c['FolderView']['SortOrder'] == 'descending'
logo = overlay/'usr/share/icons/hicolor/scalable/apps/velqora.svg'
ET.parse(logo)
assert (overlay/'usr/share/icons/hicolor/128x128/apps/velqora.png').read_bytes().startswith(b'\x89PNG\r\n\x1a\n')
hook = (root/'config/hooks/live/0900-velqora-desktop.hook.chroot').read_text()
assert 'remote-add --system --if-not-exists flathub /usr/share/flatpak/remotes.d/flathub.flatpakrepo' in hook
assert '--enable --enumerate --use-for-deps --gpg-verify flathub' in hook
assert not re.search(r'^\s*flatpak\s+(install|update)\b', hook, re.M)
assert not list(overlay.rglob('*kdeconnect*'))
assert 'quicklaunch' in hook
assert 'icon=/usr/share/icons/hicolor/128x128/apps/velqora.png' in hook
assert not (root/'src/gestures.c').exists()
assert not list(overlay.rglob('*gestures*'))
assert not list(overlay.rglob('*copyq*'))
assert not (overlay/'etc/skel/.xscreensaver').exists()
assert 'gestures' not in (root/'Dockerfile').read_text()
assert 'gestures' not in (root/'configure.sh').read_text()
assert 'gestures' not in (root/'.dockerignore').read_text()
locker = configparser.ConfigParser(interpolation=None)
locker.read(overlay/'etc/skel/.config/lxqt/lxqt.conf')
assert locker['Screensaver']['lock_command'] == '/usr/bin/slock'
assert 'Hidden=true' in hook

# Exercise the actual panel transformation against representative upstream defaults.
awk_code = hook.split("awk '\n",1)[1].split("\n' \"$panel_source\"",1)[0]
original = 'panels=panel1\n[panel1]\nplugins=fancymenu,desktopswitch,quicklaunch,taskbar\n[fancymenu]\ntype=fancymenu\nownIcon=false\nicon=old.svg\n[quicklaunch]\ntype=quicklaunch\n'
result = subprocess.run(['awk',awk_code],input=original,text=True,check=True,capture_output=True).stdout
assert 'plugins=fancymenu,desktopswitch,quicklaunch,taskbar,kbindicator' in result
assert result.count('[kbindicator]') == 1 and 'type=kbindicator' in result
assert subprocess.run(['awk',awk_code],input=result,text=True,check=True,capture_output=True).stdout == result
clock_input = original.replace('quicklaunch,taskbar','quicklaunch,taskbar,worldclock,showdesktop')
clock_result = subprocess.run(['awk',awk_code],input=clock_input,text=True,check=True,capture_output=True).stdout
assert 'taskbar,kbindicator,worldclock,showdesktop' in clock_result
# Hide only the lock-status labels; retain the typing-layout indicator.
for panel_input in (original, clock_input, result.replace('show_caps_lock=false', 'show_caps_lock=true').replace('show_num_lock=false', 'show_num_lock=true').replace('show_scroll_lock=false', 'show_scroll_lock=true').replace('show_layout=true', 'show_layout=false')):
    panel_output = subprocess.run(['awk',awk_code],input=panel_input,text=True,check=True,capture_output=True).stdout
    panel_config = configparser.ConfigParser(interpolation=None)
    panel_config.read_string('[General]\n' + panel_output)
    for key in ('show_caps_lock','show_num_lock','show_scroll_lock'):
        assert not panel_config['kbindicator'].getboolean(key)
    assert panel_config['kbindicator'].getboolean('show_layout')
    assert subprocess.run(['awk',awk_code],input=panel_output,text=True,check=True,capture_output=True).stdout == panel_output
keyboard = configparser.ConfigParser(interpolation=None)
keyboard.read(overlay/'etc/skel/.config/lxqt/session.conf')
assert keyboard['Keyboard']['layout'] == 'us'
assert keyboard['Keyboard']['variant'] == ''
assert keyboard['Keyboard']['options'] == 'grp:alt_shift_toggle'
assert result.count('ownIcon=true') == 1 and 'old.svg' not in result
assert re.search(r'^plugins=(?:[^,]+,)*quicklaunch(?:,|$)',result,re.M)
# Let older ext4 volumes complete their normal one-time initialization.
mount_options = configparser.ConfigParser(interpolation=None)
mount_options.read(overlay/'etc/udisks2/mount_options.conf')
for section in mount_options.sections():
    defaults = mount_options[section].get('ext4_defaults', '')
    assert 'noinit_itable' not in {option.strip() for option in defaults.split(',')}
assert 'lazy_itable_init' not in hook
for f in ('mimeapps.list','lxqt-mimeapps.list'):
    m = configparser.ConfigParser(interpolation=None)
    m.read(overlay/'etc/xdg'/f)
    assert m['Default Applications']['inode/directory'] == 'pcmanfm-qt.desktop;'
    assert m['Default Applications']['application/zip'] == 'lxqt-archiver.desktop;'
    assert m['Default Applications']['application/pdf'] == 'okularApplication_pdf.desktop;'
assert 'globalkeyshortcuts.conf/globalkeyshortcuts.conf' in hook
import runpy
keypatch = runpy.run_path(str(overlay/'usr/lib/velqora/patch-globalkeys.py'))
fixture = '[Super_L.1]\nEnabled=true\n[Meta%2BD.2]\nEnabled=true\n[Alt%2BF1.3]\nEnabled=true\n[Meta%2BL.4]\nEnabled=true\n[Alt%2BF2.5]\nEnabled=true\n[Alt%2BControl%2BT.7]\nEnabled=true\n[XF86MonBrightnessUp.6]\nEnabled=true\n'
filtered = keypatch['transform'](fixture)
k = configparser.ConfigParser(interpolation=None); k.read_string(filtered)
assert set(k.sections()) == {'XF86MonBrightnessUp.6','Print.8','Control%2BAlt%2BT.1','Alt%2BF1.90','Control%2BAlt%2BL.91','Meta%2BR.92','Alt%2BF2.93'}
assert k['Control%2BAlt%2BT.1']['Exec'] == 'qterminal'
assert k['Alt%2BF1.90']['path'] == '/panel/fancymenu/show_hide'
assert k['Control%2BAlt%2BL.91']['Exec'] == 'slock'
assert k['Meta%2BR.92']['path'] == '/runner/show_hide_dialog'
assert k['Print.8']['Exec'] == 'screengrab, -f'
assert keypatch['transform'](filtered) == filtered
assert not (overlay/'etc/xdg/autostart/velqora-super-key.desktop').exists()
for entry in (overlay/'etc/xdg/autostart').glob('*.desktop'):
    assert not re.search(r'^Exec=.*\bxcape\b', entry.read_text(), re.M), entry
assert 'QUrl::fromLocalFile' in (root/'scripts/build-lxqt-panel.sh').read_text()
# Exercise actual installer transformation and its failure on mismatched inputs.
import runpy
import tempfile
installer = runpy.run_path(str(overlay/'usr/lib/velqora/patch-installer.py'))['transform']
sample = "def create_swapfile(root_mount_point, root_btrfs):\n    with open('example', 'wb') as f:\n        desired_size = 512 * 1024 * 1024  # 512MiB\n\ndef run():\n    if True:\n        create_swapfile(root_mount_point, root_btrfs)\n"
updated = installer(sample)
assert 'SC_PHYS_PAGES' in updated and 'configure-resume' in updated
try:
    installer('pass')
except ValueError:
    pass
else:
    raise AssertionError('Unknown Calamares module accepted')
openbox = runpy.run_path(str(overlay/'usr/lib/velqora/patch-openbox.py'))['transform']
with tempfile.TemporaryDirectory() as d:
    p = Path(d)/'rc.xml'
    p.write_text('<openbox_config xmlns="http://openbox.org/3.4/rc"><keyboard><!-- keep --><keybind key="Print"/><keybind key="C-A-t"/><keybind key="A-Print"/><keybind key="W-e"/><keybind key="W-d"><action name="Execute"/></keybind><keybind key="W-l"/><keybind key="A-F1"/></keyboard></openbox_config>')
    openbox(p)
    text = p.read_text()
    assert 'key="Print"' not in text and 'key="C-A-t"' not in text
    assert 'key="A-Print"' in text and '<!-- keep -->' in text
    assert 'key="A-F1"' not in text
    ns = {'o':'http://openbox.org/3.4/rc'}
    tree = ET.parse(p)
    for key, action in [('W-d','ToggleShowDesktop'),('W-l','Execute')]:
        binds = tree.findall(f'.//o:keybind[@key="{key}"]',ns)
        assert len(binds) == 1 and binds[0].find('o:action',ns).get('name') == action
    assert tree.find('.//o:keybind[@key="W-l"]/o:action/o:command',ns).text == '/usr/bin/slock'
    assert tree.find('.//o:keybind[@key="W-e"]/o:action/o:command',ns).text == 'pcmanfm-qt'
    assert tree.find('.//o:keybind[@key="W-Left"]/o:action[@name="MoveResizeTo"]/o:width',ns).text == '50%'
    assert tree.find('.//o:keybind[@key="W-Down"]/o:action/o:else/o:action',ns).get('name') == 'Iconify'
    openbox(p)
    assert p.read_text() == text

resume = (overlay/'usr/lib/velqora/configure-resume').read_text()
assert 'resume_offset=%s' in resume and 'RESUME=UUID=%s' in resume
assert 'filefrag -s -v -b' in resume
# Simulate the installer resume helper without accessing or writing real disks.
import os
with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    target = d/'target'
    (target/'etc/initramfs-tools/conf.d').mkdir(parents=True)
    (target/'swapfile').touch()
    bins = d/'bin'; bins.mkdir()
    mocks = {
        'findmnt': 'case "$*" in *FSTYPE*) echo ext4;; *UUID*) echo 12345678-1234-1234-1234-123456789abc;; esac',
        'stat': 'echo 999999999999999',
        'getconf': 'echo 4096',
        'filefrag': "printf ' 0:        0..   127:    45678..   45805:    128: last,eof\\n'",
    }
    for name, script in mocks.items():
        executable = bins/name
        executable.write_text('#!/bin/sh\n'+script+'\n')
        executable.chmod(0o755)
    env = dict(os.environ, PATH=str(bins)+':'+os.environ['PATH'])
    cmd = ['sh', str(overlay/'usr/lib/velqora/configure-resume'), str(target)]
    subprocess.run(cmd, env=env, check=True, capture_output=True)
    conf = target/'etc/initramfs-tools/conf.d/resume'
    grub = target/'etc/default/grub.d/60-velqora-resume.cfg'
    assert conf.read_text().strip() == 'RESUME=UUID=12345678-1234-1234-1234-123456789abc'
    assert 'resume_offset=45678' in grub.read_text()
    (bins/'stat').write_text('#!/bin/sh\necho 1\n')
    conf.unlink(); grub.unlink()
    subprocess.run(cmd, env=env, check=True, capture_output=True)
    assert not conf.exists() and not grub.exists()
# Exercise patch anchors against the upstream 2.1.1 code fragments. The Docker
# build verifies the complete downloaded source and compiles the Debian package.
monitor_patch = runpy.run_path(str(root/'scripts/patch-monitor.py'))['transform']
fixture = '''#include <QCoreApplication>
                ok = applySettings(configOp->config(), monitors);
                    for(const MonitorSavedSettings& o : std::as_const(monitorsSavedSettings)) {
                        ok = applySettings(configOp->config(), o.monitors);
                        if(ok) break;
                    }
                    if(!ok) {
                        // Saved configs can not be applied
                        KScreenUtils::extended(config);
                    }
                // output->setCurrentModeId could fail. KScreen sometimes changes mode Id.
                old mode selection
            }
        }
        if(!outputFound)
            return false;
    if (KScreen::Config::canBeApplied(config))
        KScreen::SetConfigOperation(config).exec();
    else
        return false;

    return true;
'''
patched = monitor_patch(fixture)
assert 'KScreenUtils::extended' not in patched
assert 'configOp->config()->clone()' in patched
assert 'monitorsSavedSettings.crbegin()' in patched
assert 'std::abs(mode->refreshRate() - monitor.currentModeRate)' in patched
assert 'if (!chosen)' in patched
assert 'return KScreen::SetConfigOperation(config).exec();' in patched
try:
    monitor_patch('unrecognized upstream source')
except ValueError:
    pass
else:
    raise AssertionError('Unknown monitor loader source accepted')
assert 'from=monitor-build' in (root/'Dockerfile').read_text()
assert '!scripts/patch-monitor.py' in (root/'.dockerignore').read_text()
print('PASS: package manifest, shell syntax, desktop entries, file-manager defaults, logo, Flatpak, panel, removed helpers, locker, shortcuts, mount options, keyboard layouts, monitor patch anchors and installer transformations.')

# Verify the device filter, holder/partition traversal and trace event setup
# against a synthetic sysfs/tracefs tree, without touching actual devices.
trace = runpy.run_path(str(overlay/'usr/lib/velqora/disk-trace'))
assert trace['dev_filter']({(8,16),(8,17)}) == 'dev == 8388624 || dev == 8388625'
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    disk = tmp/'sdb'; disk.mkdir(); (disk/'dev').write_text('8:16')
    part = disk/'sdb1'; part.mkdir(); (part/'partition').write_text('1'); (part/'dev').write_text('8:17')
    dm = tmp/'dm-0'; dm.mkdir(); (dm/'dev').write_text('253:0')
    (part/'holders').mkdir(); (part/'holders'/'dm-0').symlink_to(dm, target_is_directory=True)
    assert trace['numbers_for'](trace['descendants'](disk)) == {(8,16),(8,17),(253,0)}
    event = tmp/'events/block/block_rq_issue'; event.mkdir(parents=True)
    (event/'filter').touch(); (event/'enable').touch()
    assert trace['enable_event'](tmp,'block/block_rq_issue','dev == 8388624')
    assert (event/'filter').read_text().strip() == 'dev == 8388624'
    assert (event/'enable').read_text().strip() == '1'
    assert not trace['enable_event'](tmp,'missing/event','dev == 0')
assert (overlay/'usr/lib/velqora/disk-trace').stat().st_mode & 0o111
idle_report = overlay/'usr/lib/velqora/idle-report'
idle_changes = runpy.run_path(str(idle_report))['changes']
assert list(idle_changes({'disk': (2, 3), 'gone': (1, 1)},
                         {'disk': (6, 3), 'new': (5, 5)})) == [('disk', (4, 0))]
assert not list(idle_changes({'disk': (8, 9)}, {'disk': (1, 2)}))
assert subprocess.run(['python3', str(idle_report), '--seconds', '0'],
                      capture_output=True).returncode == 2
assert idle_report.stat().st_mode & 0o111
with tempfile.TemporaryDirectory() as directory:
    config = Path(directory) / 'PackageKit.conf'
    timeout_policy = hook.split('packagekit_config=/etc/PackageKit/PackageKit.conf\n', 1)[1].split('\n\n', 1)[0]
    command = ['sh', '-c', 'packagekit_config=$1\n' + timeout_policy, 'policy', str(config)]
    for previous, expected in (('#ShutdownTimeout=300', 'ShutdownTimeout=60'),
                               ('ShutdownTimeout=90', 'ShutdownTimeout=90')):
        config.write_text(f'[Daemon]\n#BackendShutdownTimeout=5\n{previous}\n')
        subprocess.run(command, check=True)
        assert config.read_text() == f'[Daemon]\n#BackendShutdownTimeout=5\n{expected}\n'
assert 'appstreamcli refresh-cache --force' in (root/'Dockerfile').read_text()
print('PASS: Discover icon dependencies and synthetic disk-trace tests.')

# Apply the new panel patch to representative exact upstream anchors. This
# validates patch syntax and scope, not compilation against Qt/KF6.
with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    menu = d/'plugin-fancymenu/lxqtfancymenu.cpp'
    menu.parent.mkdir()
    menu.write_text('\n'*26 + '''#include "lxqtfancymenu.h"
#include "lxqtfancymenuconfiguration.h"
#include "lxqtfancymenuwindow.h"
#include "../panel/lxqtpanel.h"
#include <QTimer>
#include <QMessageBox>
#include <QEvent>
''' + '\n'*62 + '''        });
        connect(mShortcut, &GlobalKeyShortcut::Action::activated, this, [this] {
            if (!mHideTimer.isActive())
                // Delay this a little -- if we don't do this, search field
                // won't be able to capture focus
                // See <https://github.com/lxqt/lxqt-panel/pull/131> and
                // <https://github.com/lxqt/lxqt-panel/pull/312>
                mDelayedPopup.start();
        });
    }
}
''')
    subprocess.run(['patch','--batch','--forward','--fuzz=0','-p1','-i',str(root/'config/patches/lxqt-fancymenu-fullscreen.patch')],cwd=d,check=True)
    text = menu.read_text()
    assert 'QGuiApplication::platformName() == QStringLiteral("xcb")' in text
    assert 'mWindow && !mWindow->isVisible()' in text
    assert 'backend->getWindowState(active) == LXQtTaskBarWindowState::FullScreen' in text
    assert text.index('backend->setWindowState(active, LXQtTaskBarWindowState::Minimized)') < text.index('mDelayedPopup.start()')
assert '/tmp/fancymenu.patch' in (root/'Dockerfile').read_text()
assert '"$menu_patch"' in (root/'scripts/build-lxqt-panel.sh').read_text()
print('PASS: fullscreen menu patch applies to upstream anchors; Docker wiring checked.')
