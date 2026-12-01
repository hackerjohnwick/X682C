# Recover the phone — X682C

**Goal:** get from any software brick state back to stock V366, then optionally
reinstall TWRP and Magisk.

Software recovery works while the phone still shows a USB device. If the eMMC or
SoC is dead, or no USB device appears in any mode, the fix is hardware: test
point, ISP, or repair.

## 1. Identify the state

| State | How to check | What works |
|:---|:---|:---|
| Android | `adb devices` shows `device` | adb commands |
| Recovery | `adb devices` shows `recovery` | TWRP or stock recovery |
| Fastboot | `fastboot devices` shows a serial | flash boot/recovery/vbmeta |
| Preloader | `lsusb` shows `0e8d:2000` | SP Flash Tool, mtkclient |
| BROM | `lsusb` shows `0e8d:0003` | bypass, then one DA client |
| No USB | nothing with `0e8d` | test point / ISP |

```mermaid
flowchart TD
  A[Phone will not boot] --> B{adb works?}
  B -- yes --> C[Back up data, inspect, soft fix]
  B -- no --> D{fastboot works?}
  D -- yes --> E[Flash boot/recovery/vbmeta]
  D -- no --> F{preloader 0e8d:2000?}
  F -- yes --> G[SPFT exact V366 or mtkclient]
  F -- no --> H{BROM 0e8d:0003?}
  H -- yes --> I[Bypass + one DA client]
  H -- no --> J[Test point / ISP]
```

## 2. Force off and enter modes

**Force off:** hold **Power + Volume Up** for ~20 seconds until the screen goes
dark. Power alone may not work.

**Preloader:** phone off, hold **Volume Up + Volume Down**, plug USB. Expect
`0e8d:2000`.

**BROM:** from preloader, let the bypass crash it; expect `0e8d:0003`. If
needed, disconnect the battery, hold **Volume Up + Volume Down**, plug USB.

**Fastboot:** while Android works, `adb reboot bootloader`; or power off and
hold **Volume Down + Power**. Expect `fastboot devices`.

**Recovery:** Power + Volume Up.

## 3. Fastboot repair

Use this when `fastboot devices` works.

### Restore stock boot

```sh
fastboot flash boot "firmware/V366/X682C-H694CD-Q-GL-220729V366(MobiFirmware.com)/boot.img"
fastboot flash dtbo "firmware/V366/X682C-H694CD-Q-GL-220729V366(MobiFirmware.com)/dtbo.img"
fastboot reboot
```

### Restore stock recovery

```sh
fastboot flash recovery "firmware/V366/X682C-H694CD-Q-GL-220729V366(MobiFirmware.com)/recovery.img"
```

Stock recovery boots to **“No command”**; that is normal.

### Disable verification

```sh
fastboot --disable-verity --disable-verification flash vbmeta tools/vbmeta-stock-flags3.img
```

### Clear a stuck recovery flag

```sh
fastboot flash misc tools/bcb-clear.img
```

`misc` holds the bootloader control block. A leftover `boot-recovery` command
makes the phone boot recovery instead of Android on every start.

### Flash TWRP

```sh
fastboot flash recovery tools/x682c-twrp.img
fastboot reboot recovery
```

Never use `fastboot boot` on this phone.

## 4. Preloader / BROM repair

Use this when fastboot is gone but the phone still enumerates on USB.

### Install udev rules once

```sh
sudo cp tools/udev/*.rules /etc/udev/rules.d/
sudo udevadm control --reload-rules
sudo udevadm trigger
```

### Enter preloader

Phone off:

1. Hold **Volume Up + Volume Down**.
2. Plug USB.
3. Keep holding until `0e8d:2000` appears.

```sh
lsusb | grep 0e8d
```

### SP Flash Tool (primary)

Tool:

```text
tools/SP_Flash_Tool_v5.2228_Linux/SP_Flash_Tool_v5.2228_Linux/flash_tool.sh
```

1. Open **Download → Scatter-loading**.
2. Select:

```text
firmware/V366/X682C-H694CD-Q-GL-220729V366(MobiFirmware.com)/MT6768_Android_scatter.txt
```

3. Choose **Download Only**.
4. Untick **preloader** first.
5. Press **Download**, then connect the powered-off phone.
6. Green circle means success.

If it still bootloops, repeat with **Firmware Upgrade**.

**Never choose Format All.** It erases NVRAM/IMEI. **Never flash X682B
firmware.**

### mtkclient / BROM (verified path)

The bypass disables protection for the current USB session only. After it
prints `Protection disabled`, run **one** mtkclient client immediately.

```sh
cd tools/bypass_utility
../mtkclient/.venv/bin/python main.py
```

Wait for:

```text
Protection disabled
```

Then, in the same window:

```sh
cd ../..
tools/mtkclient/.venv/bin/python scripts/restore-stock.py
```

That script writes and verifies the full stock `super`, stock `vbmeta_system`,
the known-good TWRP `vbmeta`, and clears `misc`. It needs
`/tmp/opencode/super.raw`; if that file is absent, use SPFT with the exact V366
scatter.

Other useful scripts:

| Script | Purpose |
|:---|:---|
| `scripts/dump-nvram.py` | dump 25 device-unique partitions |
| `scripts/flash-partition.py` | write one partition with hash read-back |
| `scripts/verify-write.py` | test DA write with the stock logo |
| `scripts/restore-stock.py` | full stock super + vbmeta restore |

Run only one of them after bypass:

```sh
PART=recovery IMAGE=tools/x682c-twrp.img \
  tools/mtkclient/.venv/bin/python scripts/flash-partition.py
```

### If the BROM connection fails

```text
Sync error / Handshake failed
```

Disconnect USB, remove the battery, wait 5 seconds, reconnect the battery, hold
**Volume Up + Volume Down**, plug USB again. The port must show `0e8d:2000`
before bypass.

## 5. NVRAM / IMEI

Only restore **this phone's** backup. Never write another phone's NVRAM.

From `backup/mtk-bypass/`, after bypass, one partition at a time:

| File | Partition |
|:---|:---|
| `nvram.bin` | `nvram` |
| `nvdata.bin` | `nvdata` |
| `nvcfg.bin` | `nvcfg` |
| `persist.bin` | `persist` |
| `proinfo.bin` | `proinfo` |
| `protect1.bin` | `protect1` |
| `protect2.bin` | `protect2` |

Write one, read it back, compare SHA256, then continue. Do not casually write
`seccfg.bin` or `frp.bin`.

## 6. After Android boots

```sh
adb shell getprop ro.build.display.id
# X682C-H694CD-Q-GL-220729V366
adb shell getprop ro.boot.verifiedbootstate
# orange (unlocked)
```

Reinstall TWRP if wanted:

```sh
fastboot flash recovery tools/x682c-twrp.img
fastboot reboot recovery
sh scripts/disable-recovery-restore.sh
```

## 7. No USB

The phone is not software-recoverable from here.

1. Battery disconnected, hold **Volume Up + Volume Down**, plug USB.
2. Try another cable and a USB 2.0 port.
3. If still nothing: test point or eMMC ISP (Medusa, Easy JTAG, UFI Box).
4. Dead eMMC/SoC: hardware repair.

The exact NVRAM backup can still be written by an ISP shop; the exact ROM alone
cannot rebuild IMEI.

## 8. Recovery rules

| Rule | Reason |
|:---|:---|
| No Format All | kills NVRAM/IMEI |
| No X682B firmware | different model |
| No custom `logo.bin` | caused bootloop + vibration here |
| No `fastboot boot` | LK crashes |
| One BROM client | protection window closes |
| Keep backups private | IMEI/serial |
| Do not relock | custom software + locked bootloader = brick risk |

## Quick command card

```sh
# status
adb devices
fastboot devices
lsusb | grep 0e8d

# force off
# hold Power + Volume Up ~20 s

# preloader
# hold Volume Up + Volume Down, plug USB

# bypass then one client
cd tools/bypass_utility && ../mtkclient/.venv/bin/python main.py

# restore stock
cd ../.. && tools/mtkclient/.venv/bin/python scripts/restore-stock.py

# stock boot / recovery
fastboot flash boot   "firmware/V366/X682C-H694CD-Q-GL-220729V366(MobiFirmware.com)/boot.img"
fastboot flash recovery "firmware/V366/X682C-H694CD-Q-GL-220729V366(MobiFirmware.com)/recovery.img"

# clear BCB
fastboot flash misc tools/bcb-clear.img
```
