# Recovery status

Updated: 2026-11-29.

## Current state — working

- **Android boots normally** on exact V366, stock system restored. `/data`
  is plain f2fs after a reverted encryption test; Android re-encrypts it on
  the next successful boot.
- **TWRP 3.5.2_10-LayeardDevMod is installed and persists across Android
  boots.** GUI `adb sideload` verified: test zip installed, updater RC=0.
  - Image: `x682c-twrp.img`, sha256
    `64228ba3bd0ae50e2775390b89f4ec0903fd9d99e274dd6b7880f2570d51aab1`
  - Latest release: [v1.2.0](https://github.com/hackerjohnwick/X682C/releases/tag/v1.2.0).
    Phone, repo, and release asset all hash identical. Not Senpai.
  - Enter from Android: `adb reboot recovery`, or power on with
    **Volume Up + Power**.
- `vbmeta` contains the verification-disabled image (flags=2), required for
  the unsigned TWRP image.
- The Android recovery-restore service is defeated: the shipped
  `/system/recovery-from-boot.p` and `/system/bin/install-recovery.sh` were
  removed from the system image via a 42-block diff write
  (`scripts/install-twrp-diff.py`), so Android no longer rewrites the recovery
  partition with the stock image on every boot.

## Why this combination works

TWRP 3.5.2_10-LayeardDevMod is an Android 10 generation recovery, from the
MSTR Prince flashing kit. Its fstab and root-path handling match, so the zip
installer's unmount step succeeds and the updater binary runs. The kernel is
the March 2021 prebuilt; image is 27,762,688 bytes and fits the recovery
partition.

## What failed

- **TWRP 3.5.2_10-Senpai zip installs**: aborted before extracting the
  updater binary with `Failed unmounting System` — its installer tried to
  unmount `/system_root`, absent from its fstab. Replaced; Senpai image kept
  at `tools/x682c-twrp-senpai.img` for rollback.
- **OrangeFox R12.0 (Android 12.1 build)**: Android 12.1 system-as-root `init`
  crashed in the `vendor_init` subcontext on this Android 10 vendor
  (`avc: denied { execmem }`, SIGSEGV loop). Fixes (uncompressed init,
  execmem policy allows, permissive cmdline) got it to boot the splash, but it
  never reached the UI. Generation mismatch; abandoned.
- **`fastboot boot`**: broken on this LK for every image, including stock
  (`ro.boot.bootreason=lk_crash`). Only `fastboot flash` works.
- **Disabling FBE encryption** to give TWRP `/data` access:
  patched `vendor/etc/fstab.mt6768` and formatted data, but the first vendor
  write used the ROM `super.img` layout instead of the phone's on-device LP
  metadata and damaged system/vendor. After repair, Android still refused to
  boot with the patched vendor, so the change was reverted. Encryption stays
  enabled.
- **Adding keymaster to TWRP for FBE decryption**: keymaster 4.0, gatekeeper,
  teei_daemon and Trustonic TAs were added to the ramdisk; services started
  manually, but this TWRP build never attempts FBE decryption. Not pursued
  further on main; experimental branch carries the work.

## Known limitations

- `/data` is currently plain f2fs: an encryption-disable test formatted it
  and was reverted. Android re-encrypts it on the next successful boot.
- `/data` is FBE-encrypted and TWRP 3.5.2 cannot decrypt it. `/sdcard` shows
  encrypted names; do not flash zips from internal storage in TWRP.
  Use `adb sideload` or an external SD card.
- TWRP cannot map dynamic partitions (`/dev/block/mapper` stays empty), so it
  cannot mount or edit system/vendor from recovery.

## Restoring stock recovery

```sh
fastboot flash recovery "firmware/V366/X682C-H694CD-Q-GL-220729V366(MobiFirmware.com)/recovery.img"
```

Then boot Android once; the restore files are already gone, so re-flash stock
recovery manually whenever wanted. To re-enable the restore service, restore
the stock system image.

## References

- Flash procedure and hashes: [RECOVERY-FLASH-NOTES.md](RECOVERY-FLASH-NOTES.md)
- Test checklist: [RECOVERY-TESTING.md](RECOVERY-TESTING.md)
- Forensic log evidence: [forensics/README.md](forensics/README.md)

## Final state (2026-11-29)

Custom FBE TWRP build flashed and kept: boots in 25s, UI working,
`adb sideload` confirmed working by the user. The extra TEE services
(keymaster, gatekeeper, teei_daemon) run but the MicroTrust TEE refuses
the data-key unwrap in recovery context — documented, accepted.
Encryption stays enabled; the phone is a single-user development device.
