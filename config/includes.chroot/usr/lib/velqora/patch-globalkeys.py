#!/usr/bin/env python3
"""Preserve Debian's unrelated shortcuts, replacing overlapping key sequences."""
import re
import sys
from pathlib import Path
from urllib.parse import unquote
import runpy

ob = runpy.run_path(str(Path(__file__).with_name('patch-openbox.py')))
ALIASES = {'w':'meta','super':'meta','win':'meta','c':'control','ctrl':'control','a':'alt','s':'shift'}

def canonical(key, separator):
    parts = key.lower().split(separator)
    return tuple(sorted(ALIASES.get(p,p) for p in parts[:-1])), parts[-1]

DEFAULTS = '''[Print.8]
Comment=Screenshot
Enabled=true
Exec=screengrab, -f

[Control%2BAlt%2BT.1]
Comment=QTerminal
Enabled=true
Exec=qterminal

[Alt%2BF1.90]
Comment=Show/hide main menu
Enabled=true
path=/panel/fancymenu/show_hide

[Control%2BAlt%2BL.91]
Comment=Lock screen
Enabled=true
Exec=slock

[Meta%2BR.92]
Comment=Run command
Enabled=true
path=/runner/show_hide_dialog

[Alt%2BF2.93]
Comment=Run command
Enabled=true
path=/runner/show_hide_dialog
'''

def transform(text):
    owned = {canonical(k, '-') for k in (*ob['BINDINGS'], *ob['LXQT'])}
    # Qt calls a standalone modifier Meta, or records a left/right keysym.
    for key in ('Super_L','Super_R','Meta_L','Meta_R','Super','Meta'):
        owned.add(canonical(key,'+'))
    output = []
    skip = False
    for line in text.splitlines():
        if line.startswith('[') and line.endswith(']'):
            section = line[1:-1]
            key = re.sub(r'\.\d+$','',section)
            skip = canonical(unquote(key), '+') in owned
        if not skip:
            output.append(line)
    return '\n'.join(output).rstrip() + '\n\n' + DEFAULTS if any(x.strip() for x in output) else DEFAULTS

if __name__ == '__main__':
    Path(sys.argv[2]).write_text(transform(Path(sys.argv[1]).read_text()))
