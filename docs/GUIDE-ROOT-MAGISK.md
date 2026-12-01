# Root with Magisk — X682C

**Time:** 10 minutes. **Risk:** medium; a bad boot image bootloops.
**Needs:** unlocked bootloader, TWRP installed, exact V366 build.

## Use the prepared image (fastest)

This kit includes a Magisk 31.1 patched boot for the exact build:

```text
tools/x682c-magisk-patched-boot.img
sha256 c9483a074c93805c6497eeed093f417f82328edb25f6f796bc3cf171b9dda5c2
built from X682C-H694CD-Q-GL-220729V366 boot.img
```

Flash it with the stock vbmeta and verification disabled:

```sh
adb reboot bootloader
fastboot --disable-verity --disable-verification flash vbmeta tools/vbmeta-stock-flags3.img
fastboot flash boot tools/x682c-magisk-patched-boot.img
fastboot reboot
```

Or run:

```sh
sh scripts/root-magisk.sh
```

Boot takes ~30–40 seconds. Open the Magisk app; it should show:

```text
Installed: 31.1 (31100)
Ramdisk:   Yes
```

## Why not Direct Install

Magisk’s **Direct Install** fails on this phone:

```text
blockdev: /dev/block/by-name/boot: Permission denied
! /dev/block/by-name/boot is read only
! Installation failed
```

The app is sandboxed and cannot write the raw boot partition. The patched-boot
method above is the correct path.

If the app still offers **Reinstall**, ignore it. The installed version is
already active.

## Patch your own boot image

Use this if your build differs from V366 or you want to rebuild the patch.

1. Install the Magisk APK.
2. Push the exact stock boot image:

```sh
adb push "firmware/V366/X682C-H694CD-Q-GL-220729V366(MobiFirmware.com)/boot.img" /sdcard/Download/boot.img
```

3. Magisk → **Install → Patch firmware / image → Select from storage**.
4. Choose `boot.img`.
5. Pull the output:

```sh
adb pull /sdcard/Download/magisk_patched-31100_*.img ./magisk_patched.img
```

6. Flash it:

```sh
adb reboot bootloader
fastboot --disable-verity --disable-verification flash vbmeta tools/vbmeta-stock-flags3.img
fastboot flash boot ./magisk_patched.img
fastboot reboot
```

## Verify root

Open Magisk. It should show the installed version. Install any root checker; it
should ask for Superuser permission and pass.

`adb shell su` may return:

```text
Permission denied
```

That is **not** a broken root. Magisk defaults to “Only owner has root access”,
so ADB shell is denied. To allow ADB root:

```text
Magisk → Settings → Superuser → Multiuser mode → All users
```

## Unroot

Restore the exact stock boot image:

```sh
adb reboot bootloader
fastboot flash boot "firmware/V366/X682C-H694CD-Q-GL-220729V366(MobiFirmware.com)/boot.img"
fastboot reboot
```

Or flash the stock vbmeta state if you also changed it. Magisk modules and
`/data/adb` remain until you remove them; a factory reset clears them.

## Troubleshooting

| Symptom | Cause | Fix |
|:---|:---|:---|
| bootloop after flash | wrong boot image / AVB | flash stock `boot.img`, then re-check vbmeta |
| Magisk says “Reinstall” | normal button | ignore it; check Installed version |
| Direct Install fails | app cannot write `/boot` | use patched image method |
| root apps get no prompt | Multiuser mode or policy | Magisk → Superuser |
| TWRP disappears | stock recovery restore | see [TWRP persistence](GUIDE-INSTALL-TWRP.md#make-twrp-persistent) |

## Next

- Keep TWRP persistent: [GUIDE-INSTALL-TWRP.md](GUIDE-INSTALL-TWRP.md)
- If it bootloops: [GUIDE-RECOVERY.md](GUIDE-RECOVERY.md)
