#!/usr/bin/env bash
# Build a keymaster-enabled variant of the working TWRP 3.5.2 for X682C.
#
# Unpacks the stock "Senpai" image, injects the TEE stack (keymaster 4.0,
# gatekeeper, teei_daemon, Trustonic TAs, vndk-29 puresoft keymaster lib)
# plus the autostart init rc, then repacks and pads to the 32 MiB partition.
#
# Requirements on this machine:
#   - cpio, gzip, mkbootimg, unpack_bootimg.py
#   - MKBOOTIMG_DIR must contain mkbootimg and unpack_bootimg.py, e.g.
#     recovery/orangefox/source/out/host/linux-x86/bin and
#     recovery/orangefox/source/system/tools/mkbootimg
#
# Usage:
#   ./build-custom-twrp.sh [input.img] [output.img]
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
SRC="${1:-$ROOT/tools/x682c-twrp.img}"
OUT="${2:-$ROOT/recovery/twrp-custom/twrp-custom-fbe.img}"
MK="$ROOT/recovery/orangefox/source/system/tools/mkbootimg/mkbootimg.py"
UNPACK="$ROOT/recovery/orangefox/source/system/tools/mkbootimg/unpack_bootimg.py"

[ -f "$SRC" ] || { echo "missing input image: $SRC"; exit 1; }
[ -f "$MK" ]   || { echo "missing mkbootimg.py: $MK"; exit 1; }
[ -f "$UNPACK" ] || { echo "missing unpack_bootimg.py: $UNPACK"; exit 1; }

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

echo "== unpack $SRC =="
python3 "$UNPACK" --boot_img "$SRC" --out "$WORK/unp" >/dev/null
mkdir -p "$WORK/root"
( cd "$WORK/root" && gzip -dc "$WORK/unp/ramdisk" | cpio -idm --quiet )

echo "== inject TEE files =="
cp -a "$ROOT/recovery/twrp-custom/files/." "$WORK/root/"
chmod 755 "$WORK/root/vendor/bin/teei_daemon" "$WORK/root/vendor/bin/hw/"*
chmod 644 "$WORK/root/system/lib64/libpuresoftkeymasterdevice.so" "$WORK/root/vendor/lib64/"*.so "$WORK/root/vendor/lib64/hw/"*.so "$WORK/root/vendor/thh/ta/"*
rm -f "$WORK/root/r.cpio"

echo "== patch twrp.fstab for FBE =="
# data is f2fs (stock ROM formats userdata as f2fs), and TWRP needs the
# keydirectory flag to know where FBE keys live (A10 MTK stores them in
# /metadata/vold on the md_udc partition).
sed -i 's|^/data[[:space:]]*ext4[[:space:]]*/dev/block/platform/bootdevice/by-name/userdata[[:space:]]*flags=fileencryption=aes-256-xts$|/data             f2fs     /dev/block/platform/bootdevice/by-name/userdata     flags=fileencryption=aes-256-xts;keydirectory=/metadata/vold|' "$WORK/root/system/etc/twrp.fstab"
grep -n '^/data' "$WORK/root/system/etc/twrp.fstab"

echo "== repack ramdisk =="
( cd "$WORK/root" && find . | cpio -o -H newc --owner=0:0 2>/dev/null | gzip -9 > "$WORK/ramdisk.gz" )

echo "== mkbootimg =="
python3 "$MK" --kernel "$WORK/unp/kernel" \
      --ramdisk "$WORK/ramdisk.gz" \
      --cmdline "bootopt=64S3,32N2,64N2 buildvariant=user buildvariant=eng" \
      --base 0x40078000 --pagesize 2048 --header_version 2 \
      --second_offset 0x00f00000 \
      --dtb "$WORK/unp/dtb" --recovery_dtbo "$WORK/unp/recovery_dtbo" \
      --ramdisk_offset 0x07c08000 --tags_offset 0x0bc08000 \
      --os_version 16.1.0 --os_patch_level 2099-12 \
      --output "$OUT"

# stock Senpai header keeps second_addr=0x40f78000 even with no second
# image; the python mkbootimg zeroes it. Patch it back for byte parity
# (functionally identical: second_size stays 0).
python3 - "$OUT" <<'PYEOF'
import sys, struct
p = sys.argv[1]
d = bytearray(open(p, 'rb').read())
struct.pack_into('<I', d, 28, 0x40F78000)
open(p, 'wb').write(d)
PYEOF

truncate -s 33554432 "$OUT"
echo "== done =="
ls -l "$OUT"
sha256sum "$OUT"
