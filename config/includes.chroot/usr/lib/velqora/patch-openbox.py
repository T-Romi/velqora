#!/usr/bin/env python3
"""Install deterministic, Windows-style Openbox shortcuts; retain other defaults."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

NS = 'http://openbox.org/3.4/rc'
ET.register_namespace('', NS)

def tag(name):
    return f'{{{NS}}}{name}'

def canonical(key):
    parts = key.lower().split('-')
    return (tuple(sorted(parts[:-1])), parts[-1])

# Reserve LXQt shortcuts and remove standalone modifier bindings.
LXQT = ('Print', 'C-A-t', 'A-F1', 'C-A-l', 'W-r', 'A-F2', 'Super_L', 'Super_R', 'Super', 'Meta', 'Meta_L', 'Meta_R')

# Each action is (name, child options). Nested actions are represented by tuples.
BINDINGS = {
    'W-d': [('ToggleShowDesktop', {})],
    'W-l': [('Execute', {'command': '/usr/bin/slock'})],
    'W-e': [('Execute', {'command': 'pcmanfm-qt'})],
    'W-i': [('Execute', {'command': 'lxqt-config'})],
    'W-p': [('Execute', {'command': 'lxqt-config-monitor'})],
    'C-S-Escape': [('Execute', {'command': 'qps'})],
    'W-Up': [('Maximize', {})],
    'W-Down': [('If', {'maximized': 'yes', 'then': [('Unmaximize', {})], 'else': [('Iconify', {})]})],
    'W-Left': [('Unmaximize', {}), ('MoveResizeTo', {'x':'0','y':'0','width':'50%','height':'100%'})],
    'W-Right': [('Unmaximize', {}), ('MoveResizeTo', {'x':'-0','y':'0','width':'50%','height':'100%'})],
    'W-A-Up': [('Unmaximize', {}), ('MoveResizeTo', {'x':'0','y':'0','width':'100%','height':'50%'})],
    'W-A-Down': [('Unmaximize', {}), ('MoveResizeTo', {'x':'0','y':'-0','width':'100%','height':'50%'})],
    'W-S-Left': [('MoveResizeTo', {'monitor':'prev'})],
    'W-S-Right': [('MoveResizeTo', {'monitor':'next'})],
    'W-C-Left': [('GoToDesktop', {'to':'previous','wrap':'no'})],
    'W-C-Right': [('GoToDesktop', {'to':'next','wrap':'no'})],
    'W-C-d': [('AddDesktop', {'where':'last'})],
    'W-C-F4': [('RemoveDesktop', {'where':'current'})],
    'W-Tab': [('NextWindow', {'allDesktops':'yes'})],
    'W-S-s': [('Execute', {'command':'screengrab --region'})],
    'A-Print': [('Execute', {'command':'screengrab --active'})],
    'A-F4': [('Close', {})],
    'A-Tab': [('NextWindow', {})],
    'A-S-Tab': [('PreviousWindow', {})],
    'A-space': [('ShowMenu', {'menu':'client-menu'})],
}
# Keep Openbox's default Ctrl+Alt+arrow bindings, among others.

def add_actions(parent, actions):
    for name, options in actions:
        action = ET.SubElement(parent, tag('action'), {'name':name})
        for k, v in options.items():
            child = ET.SubElement(action, tag(k))
            if isinstance(v, list):
                add_actions(child, v)
            else:
                child.text = v

def transform(path):
    parser = ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))
    tree = ET.parse(path, parser=parser)
    keyboard = tree.getroot().find(tag('keyboard'))
    if keyboard is None:
        raise ValueError(f'No Openbox keyboard section in {path}')
    owned = {canonical(k) for k in (*LXQT, *BINDINGS)}
    for binding in keyboard.findall(tag('keybind')):
        # Openbox accepts multiple space-separated alternatives on a binding.
        keys = binding.get('key', '').split()
        remaining = [k for k in keys if canonical(k) not in owned]
        if not remaining:
            keyboard.remove(binding)
        elif remaining != keys:
            binding.set('key', ' '.join(remaining))
    for key, actions in BINDINGS.items():
        binding = ET.SubElement(keyboard, tag('keybind'), {'key':key})
        add_actions(binding, actions)
    tree.write(path, encoding='utf-8', xml_declaration=True)

if __name__ == '__main__':
    transform(Path(sys.argv[1]))
