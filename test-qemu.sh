#!/usr/bin/env bash
# Boot the ISO in QEMU.   ./test-qemu.sh [--bios] [--disk] [file.iso]
#   --bios  legacy BIOS instead of UEFI
#   --disk  attach a 40 GB virtual disk for testing the installer
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
iso="" disk=0 bios=0
for a in "$@"; do
  case "$a" in --disk) disk=1 ;; --bios) bios=1 ;; *) iso="$a" ;; esac
done
[ -n "$iso" ] || iso=$(ls -t ./*.iso 2>/dev/null | head -n1 || true)
[ -f "$iso" ] || { echo "No ISO found. Run ./build.sh or pass a path." >&2; exit 1; }

# shellcheck disable=SC2054
args=(-m 4096 -smp 4 -device virtio-vga -display gtk
      -nic user,model=virtio-net-pci
      -audiodev pa,id=snd -device intel-hda -device hda-duplex,audiodev=snd
      -device qemu-xhci -device usb-tablet -cdrom "$iso")
if [ -w /dev/kvm ]; then args+=(-enable-kvm -cpu host); else echo "No KVM: this will be very slow."; fi
if [ "$bios" = 0 ]; then
  fw=/usr/share/ovmf/OVMF.fd
  [ -f "$fw" ] && args+=(-bios "$fw") || echo "OVMF not found, using BIOS."
fi
if [ "$disk" = 1 ]; then
  [ -f indieos-test.qcow2 ] || qemu-img create -f qcow2 indieos-test.qcow2 40G
  # shellcheck disable=SC2054
  args+=(-drive file=indieos-test.qcow2,if=virtio -boot d)
fi
exec qemu-system-x86_64 "${args[@]}"
