# OrangeFox temporary boot test

No flashing. `fastboot boot` loads the image into RAM for one boot only.

## Preconditions

- Bootloader unlocked (`fastboot getvar unlocked` -> `yes`).
- Phone booted, USB debugging enabled.
- Built image at `source/out/target/product/X682C/recovery.img`.
- Keep the stock recovery image handy:
  `firmware/V366/X682C-H694CD-Q-GL-220729V366(MobiFirmware.com)/recovery.img`

## Boot temporarily

```sh
cd "$HOME/Infinix/recovery/orangefox"
adb reboot bootloader
fastboot devices
fastboot boot source/out/target/product/X682C/recovery.img
```

If `fastboot boot` is rejected by the bootloader, stop. Do not flash.

## Checks

Record pass/fail for each:

- [ ] OrangeFox splash appears
- [ ] Touch responds
- [ ] Hardware keys respond
- [ ] `adb devices` shows recovery
- [ ] `adb shell` works
- [ ] `/data` decrypts or mounts (PIN/pattern if set)
- [ ] `system`, `vendor`, `product` mount from `super`
- [ ] Backup to internal storage works
- [ ] MTP visible on PC
- [ ] USB OTG visible
- [ ] `fastbootd` starts from recovery menu
- [ ] Time/date correct
- [ ] Battery/charging status correct
- [ ] Reboot to Android works

## Collect logs

```sh
adb shell cat /tmp/recovery.log > recovery.log
adb shell dmesg > dmesg.log
```

## Failure

- Hold **Power + Volume Up** to force off.
- Reboot Android normally.
- Do not flash the recovery image.
- Send the recovery log and a photo/screenshot of the failure.
