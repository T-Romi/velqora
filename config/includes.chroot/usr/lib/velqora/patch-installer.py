#!/usr/bin/env python3
"""Adapt Calamares 3.3.14's swapfile allocation, retaining its normal encryption layout."""
from pathlib import Path
import sys


def transform(source):
    marker = '        desired_size = 512 * 1024 * 1024  # 512MiB'
    call = '        create_swapfile(root_mount_point, root_btrfs)'
    if source.count(marker) != 1 or source.count(call) != 1:
        raise ValueError('Unsupported Calamares fstab module; review swapfile integration')
    replacement = '''        # Velqora: leave space for the installed desktop and user files.
        mib = 1024 * 1024
        ram = os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE")
        target_size = ((ram + mib - 1) // mib + 1024) * mib
        fs = os.statvfs(root_mount_point)
        available = fs.f_bavail * fs.f_frsize
        desired_size = target_size if not root_btrfs and available >= target_size + 4096 * mib else 512 * mib
        if desired_size < target_size:
            libcalamares.utils.warning("Insufficient free disk space for hibernation-sized swapfile")'''
    source = source.replace(marker, replacement)
    # Reduce progress-update overhead when writing multi-GiB swap files.
    source = source.replace('zeroes = bytes(16384)', 'zeroes = bytes(1024 * 1024)')
    source = source.replace(call, call + '''
        if not root_btrfs:
            import subprocess
            result = subprocess.run(["/usr/lib/velqora/configure-resume", root_mount_point], check=False)
            if result.returncode:
                libcalamares.utils.warning("Velqora could not configure hibernation resume; installation continues")''')
    compile(source, '<calamares-fstab>', 'exec')
    return source

if __name__ == '__main__':
    p = Path(sys.argv[1])
    p.write_text(transform(p.read_text()))
