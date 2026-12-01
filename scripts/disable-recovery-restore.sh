#!/bin/sh
# Run inside TWRP, with the phone connected. Deletes Android's stock
# recovery-restore files so TWRP survives the next Android boot.
set -eu
command -v adb >/dev/null || { echo "adb missing"; exit 1; }

adb shell '
mkdir -p /system_root
mount -t ext4 -o rw /dev/block/mapper/system /system_root 2>/dev/null || true
rm -f /system_root/system/recovery-from-boot.p
rm -f /system_root/system/bin/install-recovery.sh
sync
ls -l /system_root/system/recovery-from-boot.p 2>&1 || true
ls -l /system_root/system/bin/install-recovery.sh 2>&1 || true
umount /system_root 2>/dev/null || true
'
