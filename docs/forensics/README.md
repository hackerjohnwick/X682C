# Recovery forensics, 2026-11-29

Saved MTK exception logs and findings from the encryption experiment and the
Android boot hang that followed.

## Raw data

- `expdb-2026-11-29-android-hang.bin` — 20 MiB MTK expdb (kernel console +
  LK logs from the last boots). sha256 in `SHA256SUMS.txt`.
- Source directory: `backup/bootlog-20261129-171637/`.

## What was changed

1. Flashed TWRP 3.5.2_10-Senpai (c067a7d8…) — booted, but zip installs
   aborted at `Failed unmounting System`. Replaced with 3.5.2_10-LayeardDevMod
   (64228ba3…) from the MSTR Prince kit; zip installs work.
2. Disabled Android's recovery-restore by deleting `/system/recovery-from-boot.p`
   and `/system/bin/install-recovery.sh` from the system partition.
3. Wrote a keymaster-enabled TWRP ramdisk (keymaster 4.0, gatekeeper,
   teei_daemon, Trustonic TAs). It booted; keymaster started manually, but TWRP
   never attempted FBE decryption.
4. Tried to disable encryption:
   - `vbmeta` flags=3 first, then back to flags=2.
   - patched `vendor/etc/fstab.mt6768`: `fileencryption=` -> `encryptable=`.
   - formatted `/data` as f2fs, unencrypted.
5. Wrote the patched vendor image into super **using the ROM image's layout**,
   which did not match the phone's on-device LP metadata. That overwrote parts
   of system and vendor.
6. Restored system and vendor using the phone's own extents
   (system 6739968/10748424/10748488, vendor 9717760/5785288). Bytes verified,
   filesystem valid, but Android still failed early:
   `Invalid ext4 superblock on /dev/block/dm-2`, `Failed to mount /vendor`.
7. Restored stock system from the ROM image, which reintroduced the
   recovery-restore files and let Android replace TWRP with stock recovery again.

## Key facts learned

- The ROM `super.img` LP layout differs from the phone's on-device metadata.
  Always read metadata from the phone (`dd` first 1 MiB of `mmcblk0p37`,
  `lpdump`), never assume the ROM layout.
- Senpai TWRP aborted every zip install before extracting the updater:
  installer calls `UnMount_By_Path("/system_root")` but its fstab has no such
  partition → `Failed unmounting System`. Current baseline has matching fstab.
- `fastboot boot` is broken on this LK (`lk_crash`) for every image.
- AVB must be disabled (vbmeta flags=2) for unsigned recovery or custom boot.
- Android restores stock recovery on every boot from
  `/system/recovery-from-boot.p` unless that file is removed from the system
  image itself.
- TWRP 3.5.2 cannot map dynamic partitions (`/dev/block/mapper` empty), so it
  cannot edit system/vendor from recovery.
- TWRP 3.5.2 lacks keymaster/TEE pieces; FBE decryption is not supported in
  this build even with the services added manually.

## Reset path used afterwards

1. Write the full stock `super.img` (raw) back to the super partition.
2. Write a system image patched offline (recovery-restore files removed).
3. Write vbmeta with flags=2.
4. Write the working TWRP 3.5.2 image.
5. Boot Android once, then confirm TWRP survives reboots.
