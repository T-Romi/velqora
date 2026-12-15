#!/usr/bin/env bash
# Boot the ISO with QEMU using an empty VM. Close the window to finish.
set -euo pipefail

usage() {
    printf 'Usage: %s {bios|uefi} ISO\n' "${0##*/}"
    printf 'Requires qemu-system-x86 and, for UEFI, ovmf. No VM disks are attached.\n'
}

if [[ ${1:-} == --help || ${1:-} == -h ]]; then
    usage
    exit 0
fi
if [[ $# -ne 2 || ! -f $2 || ! -r $2 ]]; then
    usage >&2
    exit 2
fi
if ! command -v qemu-system-x86_64 >/dev/null; then
    printf 'Install qemu-system-x86 and qemu-system-gui to run this check.\n' >&2
    exit 1
fi

firmware=()
case $1 in
    bios) ;;
    uefi)
        ovmf=${OVMF_CODE:-/usr/share/OVMF/OVMF_CODE_4M.fd}
        ovmf_vars=${OVMF_VARS:-/usr/share/OVMF/OVMF_VARS_4M.fd}
        if [[ ! -r $ovmf || ! -r $ovmf_vars ]]; then
            printf 'Install ovmf or set OVMF_CODE and OVMF_VARS to matching firmware files.\n' >&2
            exit 1
        fi
        firmware=(-drive "if=pflash,unit=0,format=raw,readonly=on,file=$ovmf"
                  -drive "if=pflash,unit=1,format=raw,snapshot=on,file=$ovmf_vars")
        ;;
    *) usage >&2; exit 2 ;;
esac

acceleration=tcg
if [[ -r /dev/kvm && -w /dev/kvm ]]; then
    acceleration=kvm
fi
iso=$(realpath -- "$2")
exec qemu-system-x86_64 -machine "q35,accel=$acceleration" -m 3072 -smp 2 \
    -boot order=d -cdrom "$iso" -snapshot -nic none -no-reboot "${firmware[@]}"
