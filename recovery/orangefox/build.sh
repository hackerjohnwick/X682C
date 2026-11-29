#!/bin/bash
# Build OrangeFox R12.1 for Infinix HOT 10 X682C.
# Run from anywhere; requires the source tree already synced.
set -eo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
SOURCE="$ROOT/source"
DEVICE_TREE="$ROOT/device_infinix_X682C"
DEVICE_DEST="$SOURCE/device/infinix/X682C"
TOOLCHAIN="$ROOT/toolchain"
JOBS="${JOBS:-4}"

export JAVA_HOME="$TOOLCHAIN/sysroot/usr/lib/jvm/java-11-openjdk-amd64"
export PATH="$JAVA_HOME/bin:$TOOLCHAIN/bin:$TOOLCHAIN/sysroot/usr/bin:$PATH"
export LD_LIBRARY_PATH="$TOOLCHAIN/sysroot/usr/lib/x86_64-linux-gnu:$TOOLCHAIN/sysroot/lib/x86_64-linux-gnu:${LD_LIBRARY_PATH:-}"
export LC_ALL=C
export ALLOW_MISSING_DEPENDENCIES=true
# 32 MiB recovery partition: prune ramdisk extras
export FOX_DRASTIC_SIZE_REDUCTION=1
export FOX_EXTREME_SIZE_REDUCTION=1

[ -x "$JAVA_HOME/bin/javac" ] || { echo "missing JDK at $JAVA_HOME"; exit 1; }
[ -d "$SOURCE/build" ] || { echo "missing source at $SOURCE"; exit 1; }

mkdir -p "$(dirname "$DEVICE_DEST")"
rsync -a --delete --exclude '.git' "$DEVICE_TREE/" "$DEVICE_DEST/"

cd "$SOURCE"
# Stale recovery root breaks rsync: device tree etc/ is a real dir, system root etc is a symlink.
rm -rf out/target/product/X682C/recovery
rm -f out/target/product/X682C/obj/PACKAGING/recovery_intermediates/ramdisk_files-timestamp
# shellcheck disable=SC1091
source build/envsetup.sh || true
lunch fox_X682C-eng
mka -j"$JOBS" recoveryimage

IMG="$SOURCE/out/target/product/X682C/recovery.img"
echo
ls -lh "$IMG"
sha256sum "$IMG" | tee "$ROOT/recovery.img.sha256"
