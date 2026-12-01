#!/bin/sh
# Unlock the X682C bootloader. WIPES USER DATA. Run from the repo root.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)

command -v adb >/dev/null || { echo "adb missing"; exit 1; }
command -v fastboot >/dev/null || { echo "fastboot missing"; exit 1; }

echo "This erases all user data on the phone."
printf 'Type UNLOCK to continue: '
read answer
[ "$answer" = "UNLOCK" ] || { echo "aborted"; exit 1; }

adb reboot bootloader
i=0
while [ "$i" -lt 20 ]; do
  if fastboot devices 2>/dev/null | grep -q .; then break; fi
  i=$((i + 1)); sleep 3
done
fastboot devices 2>/dev/null | grep -q . || { echo "fastboot not found"; exit 1; }

fastboot flashing unlock || fastboot oem unlock || {
  echo "unlock command rejected; stop here"; exit 1;
}

echo "Confirm the unlock on the phone screen."
fastboot getvar unlocked 2>&1 | tail -1
fastboot reboot
