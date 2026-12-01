# X682C notes

Everything that is not a step-by-step guide: operational rules, the private
backup manifest, and the history of failed experiments.

## Operational rules

1. **Never Format All** — wipes NVRAM/IMEI.
2. **Never flash X682B firmware** — different model.
3. **Never flash a custom `logo.bin`** — caused bootloop and vibration here.
4. **Never use `fastboot boot`** — this LK crashes; always flash.
5. Keep `backup/` private; it contains IMEI/serial.
6. Do not relock the bootloader with custom software.
7. One BROM client only: run the dump/write immediately after bypass.
8. Force off: **Power + Volume Up ~20 s**.
9. Preloader: hold **Volume Up + Volume Down**, plug USB.

## Modes

```sh
adb devices                 # Android or recovery
fastboot devices            # bootloader/fastbootd
lsusb | grep 0e8d           # 2000 preloader, 0003 BROM
```

## Phone state

| | |
|:---|:---|
| Android | stock V366 |
| Bootloader | unlocked, verified boot orange |
| TWRP | `3.5.2_10-LayeardDevMod`, persistent |
| Root | Magisk 31.1, patched boot |
| Data | FBE-encrypted; TWRP cannot read `/sdcard` |

## Backup manifest

Private backup from 2026-11-24. Source: connected X682C, exact V366.
Method: bypass (`Protection disabled`), then `scripts/dump-nvram.py`.
25 partitions, 872 MB.

Verify:

```sh
cd backup/mtk-bypass
sha256sum -c SHA256SUMS.txt
```

| File | Size | Why it matters |
|:---|:---|:---|
| `nvram.bin` | 64 MB | IMEI / radio NVRAM (`NVD_IMEI`) |
| `nvdata.bin` | 64 MB | modem data / IMEI store |
| `nvcfg.bin` | 32 MB | NV config |
| `persist.bin` | 48 MB | sensors, Wi-Fi/BT calibration, DRM |
| `proinfo.bin` | 3 MB | product info and serial |
| `protect1.bin`, `protect2.bin` | 8 MB each | protected calibration |
| `seccfg.bin` | 8 MB | secure config / lock state |
| `frp.bin` | 1 MB | FRP state |
| `boot.bin`, `recovery.bin` | 32 MB each | exact current images |
| `dtbo.img`, `lk.bin`, `lk2.bin`, `logo.bin` | — | boot chain / splash |
| `md1img.bin`, `md_udc.bin` | 128 MB / 23 MB | modem firmware |
| `misc.bin`, `boot_para.bin`, `expdb.bin`, `metadata.bin`, `para.bin`, `flashinfo.bin`, `tkv.bin`, `tranfs.bin` | — | misc / logs / transfer |

Verified hashes:

- `boot.bin` = exact V366 `boot.img`
  `ff563d7084f0fbe099056fd805cc9c4826f23eee3d72e872104992bb55c5addd`
- `recovery.bin` = exact V366 `recovery.img`
  `445b0b302022e1f8948ddbbd60ebf802e91db21366a430ecf8f72dca6e39de58`
- `nvram.bin` / `nvdata.bin` contain `NVD_IMEI`
- `proinfo.bin` contains the phone serial

Do not upload this set. Keep a second copy on another disk.

## What failed

| Attempt | Result |
|:---|:---|
| Stock V366 + TWRP | working |
| OrangeFox R12.1 | Android 12 init vs Android 10 vendor; `vendor_init` crash/SIGSEGV |
| Custom FBE TWRP | services ran; TEE rejected the unwrap |
| Android 16 GSI | stuck at Orange State; Android 16 vendor gates |
| LineageOS 18.1 source | only realistic full-ROM base |
| Android 14/16 source port | no kernel source; not worth it |

### OrangeFox

An Android 12.1 recovery on an Android 10 vendor. `init` crashed in
`vendor_init`:

```text
avc: denied { execmem }
SIGSEGV loop
```

It reached the splash, never the UI. Generation mismatch; abandoned.

### Custom FBE TWRP

Injected stock `vold`, `vdc`, keymaster 4.0, gatekeeper, `teei_daemon`, TAs, and
VNDK-29 keymaster libs. All ran. TWRP read the real key files and sent the
unwrap request to the secure world. The TEE answered:

```text
km4 AES_decrypt_ctr: decrypt keyblob compare hash failed
km4 DeserializeAuthEncryptedBlob failed
```

The blob was wrapped by the full Android boot; recovery + AVB-disabled derives
a different root-of-trust. Not fixable by repacking the ramdisk. Use sideload.

### Android 16 GSI

Correct variant (`arm64-ab`, QPR0), verification disabled, factory reset. Still
stuck at Orange State with no ADB.

Android 16 init waits on `keystore.module_hash.sent` and APEX activation before
zygote. The vendor has only HIDL keymaster 4.0 (no KeyMint 4 module-info), and
the 4.14 kernel is at the eBPF edge. Userspace never starts, so no boot
animation and no `adbd`. A ramdisk repack cannot fix that.

### Why custom ROM is not worth it

- Android 10 vendor: VNDK 29, HIDL keymaster 4.0, old audio/camera/RIL.
- Android 14+ expects newer KeyMint/APEX contracts.
- Kernel 4.14 is at the eBPF requirement edge.
- **No X682C kernel source**; only prebuilt kernels.
- The public full tree is LOS 18.1 / Android 11 only.
- The public vendor tree is incomplete; most blobs must come from V366.
- Each failed experiment risks the only phone.

**Decision:** stock Android 10 + persistent TWRP + Magisk. Android 11 is the
realistic custom-ROM ceiling.

## Why TWRP disappeared once

A full stock `super` restore brought back:

```text
/system/recovery-from-boot.p
/system/bin/install-recovery.sh
```

Android overwrote TWRP on the next boot. Power + Volume Up then showed stock
“No command”. Fix: flash TWRP, boot it, delete both files. See
[GUIDE-INSTALL-TWRP.md](GUIDE-INSTALL-TWRP.md#make-twrp-persistent).
