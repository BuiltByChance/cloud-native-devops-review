#!/usr/bin/env bash
set -euo pipefail
: "${KERNEL:?Point KERNEL at a readable x86-64 Linux bzImage}"
: "${BUSYBOX:=/bin/busybox}"
d="$(mktemp -d /tmp/qemu-book.XXXXXXXX)"
echo "Lab: $d"
mkdir -p "$d/root/"{bin,dev,proc,sys}
cp "$BUSYBOX" "$d/root/bin/busybox"
cp init "$d/root/init"
chmod +x "$d/root/init"
printf '%s\n' 'hello from the initramfs' >"$d/root/lesson.txt"
(cd "$d/root" && find . -print0 | cpio --null -o -H newc --quiet) >"$d/ram.cpio"
qemu-system-x86_64 -accel tcg -cpu max -m 384M -smp 1 \
  -kernel "$KERNEL" -initrd "$d/ram.cpio" \
  -append "console=ttyS0 rdinit=/init quiet panic=1" \
  -nographic -monitor none -nic none -no-reboot
