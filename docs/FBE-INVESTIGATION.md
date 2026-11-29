# FBE decryption investigation (historical)

The experimental `custom-fbe-twrp` branch was removed after the conclusion below.
Its custom image inherited the broken Senpai zip-install path; use the
current `tools/x682c-twrp.img` baseline instead.

---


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

What the phone audit found next: the Senpai ramdisk is **missing the entire
vold layer** — no `/system/bin/vold`, no `/system/bin/vdc`, and no
`init.recovery.vold_decrypt.rc` even though its own `init.rc` imports that
file. TWRP's FBE decryption talks to a `sys_vold` service through the
`cryptd` socket using `vdc`; without it, no keymaster stack can ever be
reached. This build now injects:

- stock Android 10 `vold` and `vdc` from the exact V366 system image
- their full lib closure (6 libs, NEEDED-verified, zero missing)
- `init.recovery.vold_decrypt.rc` with the upstream `sys_vold` service
  (TeamWin android-10 device trees; Qualcomm-only imports omitted)

Audited: header byte-parity with stock, additions-only ramdisk delta,
no duplicate service definitions in parsed rc files, full ELF closure,
correct modes (755 binaries, 644 libs/TAs), import of microtrust rc intact.

## On-device result (2026-11-29, flashed and tested)

The build boots cleanly and the full stack runs from `system/etc/init/fox_decrypt.rc`
(root-level `init.recovery.*.rc` imports proved unreliable in this TWRP build;
backslash continuations in service lines also break this init parser — use
single-line service commands):

- teei_daemon: running, in `tz_vfs_read`
- keymaster-4-0: running, binder active
- gatekeeper-1-0: running
- TWRP reads the real FBE key blobs from `/data/unencrypted/key/`
  (encrypted_key, keymaster_key_blob, secdiscardable, stretching=`nopassword`)
- TWRP's fscrypt path engages and the unwrap request reaches the secure
  world. MTK TZ log:
  `km4 AES_decrypt_ctr: decrypt keyblob compare hash failed`

**Conclusion:** the recovery-side stack is complete and correct. The wall is
inside the TEE: the MicroTrust keymaster refuses to unwrap the data key in
the recovery boot state (hash mismatch on the wrapped blob). The blob was
wrapped by the full Android boot's keymaster; its unwrap-key derivation
includes boot/root-of-trust state that differs when running from recovery
with AVB disabled. That is not fixable by repacking the ramdisk.

Remaining options, in order of practicality:
1. Accept the limitation — `adb sideload` and external SD work fine.
2. Disable forced encryption (patch vendor fstab + format data) — done
   carefully this time, with the LP extents from the phone itself.
3. Build TWRP from the full Android 10 source with the stock vold, so the
   unwrap path matches the ROM's byte-for-byte. Heaviest option.
;

## Keep the stock image as fallback

The working, known-good recovery remains `x682c-twrp.img` from the v1.1.0
release. If the custom build misbehaves, reflash it:

```sh
fastboot flash recovery x682c-twrp.img
```

## Build output

- `twrp-custom-fbe.img` (32 MiB)
- sha256 `0a25c19db493974c03f6577125929992c95654829d646738ef267dca626a950f`
