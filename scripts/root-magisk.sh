#!/bin/sh
# Flash the prepared Magisk-patched boot image for exact V366.
# The patched image is tied to this exact build; do not use on another build.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
BOOT="$ROOT/tools/x682c-magisk-patched-boot.img"
VBMETA="$ROOT/tools/vbmeta-stock-flags3.img"
[ -f "$BOOT" ] || { echo "missing $BOOT"; exit 1; }
[ -f "$VBMETA" ] || { echo "missing $VBMETA"; exit 1; }

adb reboot bootloader
i=0
while [ "$i" -lt 20 ]; do
  if fastboot devices 2>/dev/null | grep -q .; then break; fi
  i=$((i + 1)); sleep 3
done
fastboot devices 2>/dev/null | grep -q . || { echo "fastboot not found"; exit 1; }

fastboot --disable-verity --disable-verification flash vbmeta "$VBMETA"
fastboot flash boot "$BOOT"
fastboot reboot
