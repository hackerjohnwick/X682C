# Install TWRP — X682C

**Time:** 10 minutes. **Risk:** low, but a wrong recovery image can bootloop.
**Needs:** unlocked bootloader, working fastboot, `tools/x682c-twrp.img`.

## Which image

```text
tools/x682c-twrp.img
TWRP 3.5.2_10-LayeardDevMod
sha256 64228ba3bd0ae50e2775390b89f4ec0903fd9d99e274dd6b7880f2570d51aab1
```

This build is tested on the X682C: it boots, sideloads, installs zips, and can
mount the dynamic `system` partition. The older Senpai build is gone from this
kit because every zip install failed with `Failed unmounting System`.

## Flash

From Android with USB debugging on:

```sh
adb reboot bootloader
fastboot devices
fastboot flash recovery tools/x682c-twrp.img
fastboot reboot recovery
```

Or use the helper:

```sh
sh scripts/install-twrp.sh
```

**Never use `fastboot boot` on this phone.** This LK crashes with `lk_crash` on
every image, including stock.

Expect TWRP in ~30 seconds. Old TWRP versions may show the TWRP splash; the
LayeardDevMod build comes up straight to the UI.

## Make TWRP persistent

Android normally reinstalls the stock recovery on every boot using:

```text
/system/recovery-from-boot.p
/system/bin/install-recovery.sh
```

If both files exist, Android overwrites the recovery partition and your next
Power + Volume Up shows the stock **“No command”** screen. Remove both from
TWRP:

```sh
# with the phone in TWRP and adb working
adb shell '
mkdir -p /system_root
mount -t ext4 -o rw /dev/block/mapper/system /system_root
rm -f /system_root/system/recovery-from-boot.p
rm -f /system_root/system/bin/install-recovery.sh
sync
umount /system_root
'
```

Or run:

```sh
sh scripts/disable-recovery-restore.sh
```

Verify:

```sh
adb shell 'ls /system_root/system/recovery-from-boot.p 2>&1'
# No such file or directory
```

This survives Android reboots. It is also why a full stock restore brings the
problem back: the stock system image contains both files again.

## TWRP basics on this phone

- `/data` is FBE-encrypted. TWRP cannot read `/sdcard`.
- Install zips with **Advanced → ADB Sideload**, not from internal storage.
- `adb sideload file.zip` works; verified.
- Back up `boot`, `recovery`, `dtbo`, `misc` before experimenting.
- Do not wipe `nvram`, `nvdata`, `nvcfg`, `proinfo`, `persist`, or `protect*`.

## “No command” appears

That is **stock recovery**, not TWRP. Android replaced TWRP. Re-flash:

```sh
adb reboot bootloader
fastboot flash recovery tools/x682c-twrp.img
fastboot reboot recovery
```

Then repeat the persistence step. If TWRP itself will not start, use
[GUIDE-RECOVERY.md](GUIDE-RECOVERY.md).

## If TWRP will not flash

| Symptom | Fix |
|:---|:---|
| `fastboot: no devices` | fix USB/udev, use USB 2.0 |
| `FAILED (remote: not allowed)` | bootloader locked; see unlock guide |
| flash OK but stock recovery returns | remove the two restore files |
| TWRP boots but no touch | wrong image; reflash known-good image |
| TWRP bootloops | restore stock recovery, then re-check vbmeta |

## Next

[Root with Magisk →](GUIDE-ROOT-MAGISK.md)
