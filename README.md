<div align="center">

# Infinix HOT 10 — X682C

**Minimal recovery kit: unlock, TWRP, Magisk, and full brick recovery**

`X682C-H694CD-Q-GL-220729V366` · MediaTek MT6768 · Android 10 · non-A/B

![Status](https://img.shields.io/badge/phone-working%20stock-brightgreen?style=flat-square)
![TWRP](https://img.shields.io/badge/TWRP-persistent-blue?style=flat-square)
![Magisk](https://img.shields.io/badge/Magisk-31.1-green?style=flat-square)
![Recovery](https://img.shields.io/badge/BROM%20recovery-verified-orange?style=flat-square)

</div>

## What this is

A small, tested kit for **one phone**: the Infinix HOT 10 X682C on the exact
V366 build. It covers four things:

1. Unlock the bootloader.
2. Install TWRP so it survives Android boots.
3. Root with Magisk.
4. Recover the phone from every software brick state that still enumerates as
   preloader or BROM.

It also contains a full teaching guide explaining how this phone boots, stores
data, breaks, and recovers.

This is **not** a custom-ROM project. The phone stays on stock Android 10.
Why is documented in [HISTORY-WHY-STOCK.md](docs/HISTORY-WHY-STOCK.md).

## Start here

| Goal | Read |
|:---|:---|
| Unlock the bootloader | [GUIDE-UNLOCK-BOOTLOADER.md](docs/GUIDE-UNLOCK-BOOTLOADER.md) |
| Install TWRP persistently | [GUIDE-INSTALL-TWRP.md](docs/GUIDE-INSTALL-TWRP.md) |
| Root with Magisk | [GUIDE-ROOT-MAGISK.md](docs/GUIDE-ROOT-MAGISK.md) |
| Fix a bootloop, soft brick, or dead recovery | [GUIDE-RECOVERY.md](docs/GUIDE-RECOVERY.md) |
| Learn every concept and flow | [LEARN.md](docs/LEARN.md) |
| Why Android 14+ / custom ROMs are not worth it here | [HISTORY-WHY-STOCK.md](docs/HISTORY-WHY-STOCK.md) |

## Current state

| Item | State |
|:---|:---|
| Android | Stock V366, boots in ~35 s |
| Bootloader | Unlocked, verified boot orange |
| TWRP | `3.5.2_10-LayeardDevMod`, persistent |
| Root | Magisk 31.1, boot-patched |
| Data | Encrypted; TWRP cannot read `/sdcard` |
| Bloat/Google | Optional; see [BLOATWARE-AUDIT.md](docs/BLOATWARE-AUDIT.md) |
| Custom ROM | Not installed; not worth the risk |

## Repository map

```text
.
├── README.md
├── AGENTS.md -> docs/AGENTS.md
├── SHA256SUMS.txt
├── docs/
│   ├── GUIDE-UNLOCK-BOOTLOADER.md
│   ├── GUIDE-INSTALL-TWRP.md
│   ├── GUIDE-ROOT-MAGISK.md
│   ├── GUIDE-RECOVERY.md
│   ├── HISTORY-WHY-STOCK.md
│   ├── LEARN.md
│   ├── AGENTS.md
│   ├── BACKUP-MANIFEST.md
│   └── BLOATWARE-AUDIT.md
├── scripts/
│   ├── unlock-bootloader.sh
│   ├── install-twrp.sh
│   ├── disable-recovery-restore.sh
│   ├── root-magisk.sh
│   ├── dump-nvram.py
│   ├── flash-partition.py
│   ├── verify-write.py
│   └── restore-stock.py
├── tools/
│   ├── x682c-twrp.img
│   ├── x682c-magisk-patched-boot.img
│   ├── vbmeta-disabled.img
│   ├── vbmeta-stock-flags3.img
│   ├── bcb-clear.img
│   ├── mtkclient/
│   ├── bypass_utility/
│   └── udev/
├── firmware/          local only, ignored
└── backup/            local only, private
```

`firmware/` and `backup/` are intentionally not committed: exact ROMs are
large and the NVRAM/IMEI backup is device-unique private data.

## Images and hashes

| File | Use | SHA256 |
|:---|:---|:---|
| `tools/x682c-twrp.img` | working TWRP | `64228ba3…d51aab1` |
| `tools/x682c-magisk-patched-boot.img` | exact V366 Magisk 31.1 boot | `c9483a07…dda5c2` |
| `tools/vbmeta-disabled.img` | unsigned recovery support | `65f5493e…a916517` |
| `tools/vbmeta-stock-flags3.img` | stock vbmeta, verity+verification off | `e504524c…281590` |
| `tools/bcb-clear.img` | clear stuck `boot-recovery` | `ad7facb2…92ca7` |

Full hashes: [`SHA256SUMS.txt`](SHA256SUMS.txt).

## Recovery matrix

```text
Phone does not boot
   |
   +-- adb works? ----------- backup data, inspect build, soft fix
   |
   +-- fastboot works? ------ flash boot / recovery / vbmeta
   |
   +-- preloader 0e8d:2000? - SPFT exact V366, or mtkclient
   |
   +-- BROM 0e8d:0003? ------ bypass + one mtkclient process
   |
   +-- no USB at all? ------- test point / ISP only
```

Full playbook: [GUIDE-RECOVERY.md](docs/GUIDE-RECOVERY.md).

## Rules that prevent bricks

1. **Never Format All** — wipes NVRAM/IMEI.
2. **Never flash X682B firmware** — different device.
3. **Never flash a custom `logo.bin`** — this phone bootlooped from one.
4. **Never use `fastboot boot`** — broken on this LK; flash instead.
5. **Keep `backup/` private** — it contains IMEI/NVRAM.
6. **Do not relock the bootloader** with custom software.
7. **One BROM client only** — run the dump/write immediately after bypass.
8. **Force off is Power + Volume Up** — Power alone may not work.

## Teaching guide

[docs/LEARN.md](docs/LEARN.md) is a complete course:

- hardware and software layers
- partitions, images, `super`, sparse files
- boot chain, AVB, dm-verity
- fastboot, ADB, preloader, BROM, DA
- firmware, OTA, NVRAM/IMEI
- recovery, root, bootloop and brick taxonomy
- six recovery playbooks
- MTK internals, troubleshooting, glossary, quiz

Read it once in order, then use it as a reference.

## Verified evidence

```text
V366 zip SHA256
ce62372d4e3f4cce49b9a929c0b6b5ead0eb18f910a0071918edb891d92c2603

25-partition NVRAM backup: hashes verified
mtkclient BROM bypass:      Protection disabled, target config 0x0
mtkclient DA read/write:    read-back hashes identical
TWRP:                       boots, sideloads, persists
Magisk:                     installed 31.1, daemon running
```

## Scope

- Software-recoverable: yes, if preloader/BROM still enumerates.
- Hardware-dead eMMC/SoC or no USB: no; test point/ISP or repair.
- Custom ROM at Android 14+: no practical port; see history doc.
- NVRAM/IMEI restore: only this phone's backup, one partition at a time.
