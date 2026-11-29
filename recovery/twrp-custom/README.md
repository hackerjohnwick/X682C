# Custom TWRP build with working FBE decryption — experimental

Branch: `custom-fbe-twrp`. Goal: keep FBE encryption on the phone, and give
TWRP the keymaster/TEE stack it needs to decrypt `/data` like a normal,
supported device would.

## What this changes vs the stock working image

`build-custom-twrp.sh` repacks the working TWRP 3.5.2_10-Senpai image
(`c067a7d8…`) and adds:

- `/vendor/bin/hw/android.hardware.keymaster@4.0-service.beanpod`
- `/vendor/bin/hw/android.hardware.gatekeeper@1.0-service`
- `/vendor/bin/teei_daemon` (Microtrust TEE loader, with its TA list)
- `/vendor/thh/ta/*.ta` — the 7 Trustonic TAs from the stock vendor partition
- `/vendor/lib64/hw/{gatekeeper,android.hardware.gatekeeper@1.0}-impl.so`
- `/vendor/lib64/libkeymaster4.so`, `libTEECommon.so`, `libimsg_log.so`
- `/system/lib64/libpuresoftkeymasterdevice.so` — the **Android 10 VNDK-29**
  copy from the stock system image; the Android 12 one from the OrangeFox
  build pulls `libsoft_attestation_cert.so` and friends and does not link
- `init.recovery.mt6768.rc` — defines and **directly starts** the services on
  `fs`/`boot`, no property-trigger race
- `init.recovery.microtrust.rc` — teei_daemon service definition

The base image's ramdisk has `init.recovery.mt6878.rc` (wrong SoC name), so
its device rc is never imported; this build ships a correctly named rc.

## Build

Uses the pure-Python `mkbootimg.py` and `unpack_bootimg.py` shipped in
`recovery/orangefox/source/system/tools/mkbootimg/` — no host build needed:

```sh
cd recovery/twrp-custom
./build-custom-twrp.sh
# -> twrp-custom-fbe.img (32 MiB, padded)
```

## Flash

Same as the normal image; vbmeta must be the verification-disabled one:

```sh
fastboot flash recovery twrp-custom-fbe.img
fastboot reboot recovery
```

## Status — NOT yet verified working

The pieces are individually proven on this phone:

- keymaster 4.0 service links and runs when the A10 puresoft lib is present,
- gatekeeper and teei_daemon run,
- TWRP boots with the injected ramdisk.

What is not yet proven: TWRP actually attempting FBE decryption with those
services up. On the earlier build, keymaster started **after** TWRP had already
given up on decryption, so `/sdcard` stayed showing encrypted names. This
build starts the services earlier (`on fs`), which is the fix being tested.

If decryption still does not trigger, the remaining suspect is that this
TWRP 3.5.2 build's crypto code does not call keymaster 4.0 at all; in that
case the next step is building TWRP from the Android 10 device tree with
`TW_INCLUDE_CRYPTO` / `TW_INCLUDE_FBE` flags instead of repacking.

## Keep the stock image as fallback

The working, known-good recovery remains `x682c-twrp.img` from the v1.1.0
release. If the custom build misbehaves, reflash it:

```sh
fastboot flash recovery x682c-twrp.img
```

## Build output

- `twrp-custom-fbe.img` (32 MiB)
- sha256 `a3beb3f72fdd03632fc4de58b62e50eff160c15b93365d9c3123bc730cb4c0a6`
