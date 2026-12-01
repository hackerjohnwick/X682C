# AGENTS.md — X682C recovery kit

Operational playbook for a future agent. Read this, then the relevant guide.

## Phone

| | |
|:---|:---|
| Model | Infinix HOT 10 X682C |
| SoC | MediaTek MT6768 |
| Android | Stock 10, `X682C-H694CD-Q-GL-220729V366` |
| Partitioning | non-A/B, dynamic `super`, eMMC |
| Bootloader | unlocked |
| TWRP | `3.5.2_10-LayeardDevMod`, persistent |
| Root | Magisk 31.1, patched boot |
| Data | encrypted; TWRP cannot read `/sdcard` |

## Repo entry points

| Task | File |
|:---|:---|
| Quick start | `README.md` |
| Unlock | `docs/GUIDE-UNLOCK-BOOTLOADER.md` |
| TWRP | `docs/GUIDE-INSTALL-TWRP.md` |
| Root | `docs/GUIDE-ROOT-MAGISK.md` |
| Brick recovery | `docs/GUIDE-RECOVERY.md` |
| Learning | `docs/LEARN.md` |
| History | `docs/HISTORY-WHY-STOCK.md` |

## Images

| File | SHA256 |
|:---|:---|
| `tools/x682c-twrp.img` | `64228ba3bd0ae50e2775390b89f4ec0903fd9d99e274dd6b7880f2570d51aab1` |
| `tools/x682c-magisk-patched-boot.img` | `c9483a074c93805c6497eeed093f417f82328edb25f6f796bc3cf171b9dda5c2` |
| `tools/vbmeta-disabled.img` | `65f5493e01ede7e538a14df063013a921ecd122680c7d3b3598d46fc7a916517` |
| `tools/vbmeta-stock-flags3.img` | `e504524cd549e28aa577c2426740e10fa5440eb2c59cafcdb6cd43a883281590` |
| `tools/bcb-clear.img` | `ad7facb2586fc6e966c004d7d1d16b024f5805ff7cb47c7a85dabd8b48892ca7` |

## Verified

- Exact V366 ROM hash `ce62372d4e3f4cce49b9a929c0b6b5ead0eb18f910a0071918edb891d92c2603`
- 25-partition NVRAM/IMEI backup, hashes verified
- BROM bypass: `Protection disabled`, target config `0x0`
- DA write: read-back hash identical
- TWRP: boots, sideloads, installs zips, persists
- Magisk: installed 31.1, daemon running

## Rules

1. **Never Format All** — wipes NVRAM/IMEI.
2. **Never flash X682B firmware** — different model.
3. **Never flash a custom `logo.bin`** — caused bootloop + vibration here.
4. **Never use `fastboot boot`** — LK crashes; always `fastboot flash`.
5. Keep `backup/` private; it contains IMEI/serial.
6. Do not relock the bootloader with custom software.
7. BROM gives one client window; run only one script after bypass.
8. Force off: **Power + Volume Up** ~20 s.
9. Preloader: hold **Volume Up + Volume Down**, plug USB.

## Modes

```sh
adb devices                 # Android or recovery
fastboot devices            # bootloader/fastbootd
lsusb | grep 0e8d           # 2000 preloader, 0003 BROM
```

## Fast recovery

```sh
# fastboot path
fastboot flash boot   "firmware/V366/X682C-H694CD-Q-GL-220729V366(MobiFirmware.com)/boot.img"
fastboot flash recovery "firmware/V366/X682C-H694CD-Q-GL-220729V366(MobiFirmware.com)/recovery.img"
fastboot flash misc tools/bcb-clear.img

# BROM path: enter preloader, then
cd tools/bypass_utility && ../mtkclient/.venv/bin/python main.py
cd ../.. && tools/mtkclient/.venv/bin/python scripts/restore-stock.py
```

## TWRP persistence

After flashing TWRP, boot it and remove:

```text
/system/recovery-from-boot.p
/system/bin/install-recovery.sh
```

Use `scripts/disable-recovery-restore.sh`. Without this, Android overwrites TWRP
on the next boot and Power + Volume Up shows stock “No command”.

## Health check

```sh
sha256sum -c SHA256SUMS.txt
cd backup/mtk-bypass && sha256sum -c SHA256SUMS.txt
adb devices -l
adb shell getprop ro.build.display.id
```

## Scope

- No custom Android 14+ ROM: see `docs/HISTORY-WHY-STOCK.md`.
- No OrangeFox: Android 12 recovery on Android 10 vendor failed.
- No custom FBE TWRP: the TEE rejects the unwrap in recovery.
