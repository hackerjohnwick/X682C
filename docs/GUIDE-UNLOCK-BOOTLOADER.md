# Unlock the bootloader — X682C

**Time:** 10 minutes. **Risk:** wipes all user data. **Needs:** USB cable, PC.

## What this does

The bootloader is the first program that runs after the MediaTek preloader. An
unlocked bootloader lets you flash unsigned images:

- TWRP recovery
- Magisk-patched boot
- a different vbmeta

Unlocking also triggers Android's data wipe and shows the orange warning.

## Before you start

1. Charge above 50%.
2. Back up photos and files. Unlock erases `/data`.
3. Confirm the phone is exactly:

```sh
adb shell getprop ro.build.display.id
# X682C-H694CD-Q-GL-220729V366
```

4. On the phone: **Settings → About phone → Build number** (tap 7 times).
5. **Developer options → USB debugging** ON.
6. **Developer options → OEM unlocking** ON.
7. Connect USB; accept the RSA fingerprint prompt.

> Keep the NVRAM/IMEI backup private. Unlocking does not erase NVRAM, but a bad
> firmware flash can.

## Unlock

```sh
adb devices
adb reboot bootloader
fastboot devices
fastboot flashing unlock
```

The phone shows a warning. Press **Volume Up** (or the on-screen confirm) to
unlock. If `flashing unlock` is rejected:

```sh
fastboot oem unlock
```

After it finishes:

```sh
fastboot getvar unlocked
# unlocked: yes
fastboot reboot
```

First boot is slow and may show **Orange State**. That warning is normal on an
unlocked phone; it is not a brick.

## Verify

```sh
adb shell getprop ro.boot.verifiedbootstate
# orange
adb shell getprop ro.boot.flash.locked
# 0
```

## If it fails

| Symptom | Cause | Fix |
|:---|:---|:---|
| `fastboot` sees nothing | driver/udev/USB | install `tools/udev/*.rules`, use USB 2.0, replug |
| `flashing unlock` rejected | OEM unlocking off | enable it, reboot, retry |
| Phone shows Orange State forever | boot/AVB problem | see [GUIDE-RECOVERY.md](GUIDE-RECOVERY.md) |
| No fastboot at all | LK/preloader issue | use preloader/BROM path |

## What changed

- Bootloader state: unlocked.
- User data: wiped.
- Verified boot: orange.
- Recovery/ROM: unchanged.

## Next

[Install TWRP →](GUIDE-INSTALL-TWRP.md)
