# What failed, why, and why stock is the right end state

This phone was pushed through custom recovery, FBE decryption, Android 16 GSI,
and LineageOS source research. The useful result is simple:

> **Stock Android 10 + persistent TWRP + Magisk is the reliable setup.
> Android 11 is the realistic custom-ROM ceiling. Android 14+ is not worth it.**

## Timeline

| Attempt | Result |
|:---|:---|
| Stock V366 + TWRP | Working |
| OrangeFox R12.1 | Failed: Android 12 init vs Android 10 vendor |
| Custom TWRP with stock FBE stack | Boots; TEE refuses the data key |
| Android 16 GSI | Stuck at Orange State; Android 16 vendor gates |
| LineageOS 18.1 source research | Only realistic full-ROM base |
| Android 14/16 source port | No kernel source; not worth it |

## OrangeFox R12.1

OrangeFox 12.1 is an Android 12.1 recovery. This phone has an Android 10 vendor.
The recovery `init` crashed in the `vendor_init` security context:

```text
avc: denied { execmem }
SIGSEGV loop
```

It reached the splash but never the UI. Uncompressed init, permissive cmdline,
and execmem policy changes did not fix the generation mismatch. Abandoned.

A working TWRP from the same Android 10 generation is stable.

## Custom TWRP FBE decryption

Goal: keep encryption and decrypt `/data` in recovery.

The stock Android 10 FBE stack was injected into TWRP:

- `vold`, `vdc`
- keymaster 4.0 `beanpod`
- gatekeeper 1.0
- `teei_daemon` plus the MicroTrust TAs
- VNDK-29 `libpuresoftkeymasterdevice.so`

All services started. TWRP detected FBE and read the real key files:

```text
/data/unencrypted/key/encrypted_key
/data/unencrypted/key/keymaster_key_blob
/data/unencrypted/key/secdiscardable
stretching = nopassword
```

The unwrap request reached the secure world. The TEE rejected it:

```text
km4 AES_decrypt_ctr: decrypt keyblob compare hash failed
km4 DeserializeAuthEncryptedBlob failed
```

The key blob was wrapped by the full Android boot's keymaster. The unwrap
derivation includes boot/root-of-trust state that differs in recovery with AVB
disabled. That is a TEE trust decision, not a missing library. A ramdisk repack
cannot cross it.

**Conclusion:** recovery-side FBE decryption is not fixable here. Use sideload
or external SD.

## Android 16 GSI

The GSI was the correct variant:

```text
LineageOS 23.0 arm64-ab
Android 16 QPR0
kernel 4.14
A-only, system-as-root
```

Root and `vbmeta_system` verification were disabled. The phone still stayed on
Orange State and never enumerated ADB.

The likely wall is Android 16's userspace contract on an Android 10 vendor:

- `keystore.module_hash.sent` waits for a KeyMint 4 module-info path; the vendor
  only exposes HIDL keymaster 4.0.
- Compressed APEX activation and the 4.14 kernel are fragile.
- init blocks before zygote, so there is no boot animation and no `adbd`.

That matches the symptom: Orange State means the bootloader warning is the last
thing drawn; Android never takes over.

Even if the userspace gate were bypassed, the vendor HAL generation gap remains.

## LineageOS source research

Finding | Result
:---|:---
Public full device tree | `Infinix-Devices-Series/android_device_infinix_hot10`
Target | LOS 18.1 / Android 11, board `CY-X682C-H694-C`
Kernel source | **None** for X682C
Kernel in tree | Prebuilt 4.14, older than V366
Vendor blobs | Public tree has only a few; most must be extracted from V366
Android 14+ | Needs a new tree, HAL shims, and kernel work

There is no Infinix kernel source release for this phone, and GPL requests for
other Infinix models went unanswered. Without kernel source you cannot fix
vendor/kernel walls, only work around them in userspace.

## Why Android 14+ is not worth it

1. The vendor is Android 10: VNDK 29, HIDL keymaster 4.0, old audio/camera/RIL.
2. Android 14+ expects newer KeyMint/APEX behavior.
3. The 4.14 kernel is at the edge of the eBPF requirement.
4. No X682C kernel source means no proper kernel fixes.
5. No maintained device tree beyond Android 11.
6. Each failed experiment costs hours and risks the only phone.

Android 11 (LOS 18.1) is the realistic custom-ROM ceiling. Even that needs blob
cleanup and hardware testing. The gain over stock Android 10 is small for this
device; the risk is not.

## Why TWRP disappeared once

After a full stock `super` restore, Android's recovery-restore service returned:

```text
/system/recovery-from-boot.p
/system/bin/install-recovery.sh
```

On the next boot Android overwrote TWRP with stock recovery. Power + Volume Up
then showed the stock **“No command”** screen.

Fix: flash TWRP, boot it, and delete both files from the mounted system
partition. See [GUIDE-INSTALL-TWRP.md](GUIDE-INSTALL-TWRP.md#make-twrp-persistent).

## Final recommendation

- Stay on exact V366 stock.
- Keep TWRP persistent.
- Root with the prepared Magisk boot image.
- Keep the NVRAM/IMEI backup private and verified.
- Use the phone; do not chase Android 14+ on an abandoned vendor.
