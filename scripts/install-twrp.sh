#!/bin/sh
# Flash the known-good TWRP and boot directly into it.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
IMG="$ROOT/tools/x682c-twrp.img"
[ -f "$IMG" ] || { echo "missing $IMG"; exit 1; }
command -v adb >/dev/null || { echo "adb missing"; exit 1; }
command -v fastboot >/dev/null || { echo "fastboot missing"; exit 1; }

echo "Flashing $IMG"
adb reboot bootloader
i=0
while [ "$i" -lt 20 ]; do
  if fastboot devices 2>/dev/null | grep -q .; then break; fi
  i=$((i + 1)); sleep 3
done
fastboot devices 2>/dev/null | grep -q . || { echo "fastboot not found"; exit 1; }

fastboot flash recovery "$IMG"
fastboot reboot recovery
echo "TWRP should come up. Never use fastboot boot on this phone."
