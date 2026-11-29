# LineageOS port sources — Infinix HOT 10 X682C

Compiled 2026-11-30 from GitHub, Telegram archives, XDA, Hovatek, AOSP, and the
local V366 firmware. This is a source inventory, not a build result.

## Verdict

There is **no official LineageOS device tree or kernel source** for X682C.
A public community tree for `hot10` exists and matches this board
(`CY-X682C-H694-C`, `TARGET_OTA_ASSERT_DEVICE := X682B,X682C`). It was used for
an unofficial `lineage-18.1-20240331-UNOFFICIAL-hot10.zip` build announced by
@xoo2001 / LayeardDevMod in 2024. That is the only proven ROM branch for this
phone family.

LOS 17.1 (Android 10) is the closest possible match to the stock V366 vendor
(VNDK 29, keymaster 4.0 HIDL, kernel 4.14). LOS 18.1 has the best existing
tree. LOS 21+ is weeks-to-months of work with no guarantee.

## Source repos

| Role | Repo | Branch | Verdict |
|:--|:--|:--|:--|
| Device tree (best) | https://github.com/Infinix-Devices-Series/android_device_infinix_hot10 | `nad-11` (2024-05-06) or `A11` (2024-03-21) | Usable. Full ROM tree, board matches. `BoardConfig.mk`, `device.mk`, `lineage_hot10.mk`, `proprietary-files.txt`, prebuilt kernel, `rootdir/etc/fstab.mt6768`. |
| Device tree (A10) | same repo | `lineage-17.1` / `nad-10` (2021) | Usable fallback; vendor version matches stock exactly. Sparse blobs. |
| Device tree (A11 fallback) | https://github.com/xoo2001/device_infinix_X682C | `lineage-18.1` (2021) | Partial. Independent older tree, 8 blob entries. |
| Device tree (A10 fallback) | https://github.com/xoo2001/hot10_a10 | `lineage-17.1` (2022) | Partial. 48 blob entries; looks like a copy of IDS tree. |
| Vendor tree | https://github.com/Infinix-Devices-Series/android_vendor_infinix_hot10 | `lineage-18.1` | Partial. Only 6 blobs on 18.1; `lineage-17.1` has ~40. |
| Manifest | https://github.com/Infinix-Devices-Series/local_manifest | `11` | Usable with remotes fixed — see `upstream-local_manifest-11.xml`. |
| IMS | https://github.com/Infinix-Devices-Series/vendor_mediatek_ims | `eleven` | Usable. |
| MTK interfaces | https://github.com/Infinix-Devices-Series/vendor_mediatek_interfaces | `lineage-18.1` | Usable. |
| MTK opensource | https://github.com/Infinix-Devices-Series/vendor_mediatek_opensource | `lineage-18.1` | Usable. |

Recovery-only trees (TWRP/OFRP/PBRP/SHRP) are **not** ROM bases:
`dev-msm8916/device_infinix_x682c`, `Johx22/android_device_Infinix-X682C`,
`Infinix-G70/android_device_twrp_infinix_x682c`,
`Jayy-Dev/android_device_infinix_x682c-OFRP`, and the `twrpdtgen` generated
trees. The PixelExperience MTK interface repos in the upstream manifest were
DMCA'd in 2023 — use the Infinix-Devices-Series forks in
`local_manifest-x682c.xml`.

## Kernel

No public exact X682C kernel source. Infinix's official source portal has no
MT6768 / X682C Android 10 tree; open GPL requests for other Infinix models went
unanswered. Prebuilt kernels inside the public trees are older than V366:

- `hot10@A11` kernel: `2148e4ce9c8a03e19ec3c55033bb3ad3dc378ae9a262d356f991021d06f6b29c`, built 2020-11-09.
- `hot10@lineage-17.1`, `xoo2001/device_infinix_X682C@lineage-18.1`, `xoo2001/hot10_a10`: `cc9d0cb8bcf4c5e0212688d1d5d2926049c62430067892130f74dba86cdae6fe`, built 2021-03-13.
- Exact V366 kernel extracted from `backup/mtk-bypass/boot.bin`: `057cec822e3f60d6dd1c17c0da4446c905383d5dd8c6dce358ada51f80f7dc47`, Linux `4.14.141+`, `mediatek/x682c_h694`, saved here as `stock-v366-Image.gz`.

Nearest public MT6768 4.14 sources (none verified to boot X682C, no X682C
defconfig/DTS): `R0rt1z2/android_kernel_huawei_franklin` (4.14.141),
`modking0091-netizen/android_kernel_infinix_x6812` (4.14.186),
`LineageOS/android_kernel_xiaomi_mt6768` (4.14.320, Xiaomi).
`mt6768-mainline` 6.6 is a mainline experiment, not a LOS bring-up base.

## Vendor blobs

Sources, in priority order:

1. Exact V366 ROM already in this repo: `firmware/V366/.../super.img`.
   Unpack with `simg2img` + `lpunpack`, then feed `vendor`, `product`,
   `system_ext`, and `system` images into the tree's `extract-files.sh`.
   Hovatek's rule: for super devices, copy each partition's contents into the
   matching directory in the extraction root, then run
   `./extract-files.sh ../../../system`.
2. Phone dump: `backup/mtk-bypass/` (25 partitions) and `super.raw` at
   `/tmp/opencode/super.raw` when still available.
3. Upstream lists are thin: A11 has 10 entries, 17.1 has 53. Saved verbatim as
   `upstream-proprietary-files-A11.txt` and
   `upstream-proprietary-files-17.1.txt`.

Full stock vendor inventory in this directory:

- `vendor-files.txt` — 1,922 files with modes and full paths.
- `vendor-blob-candidates.txt` — 1,835 files under `/lib`, `/lib64`, `/bin`,
  `/etc`, `/firmware`, `/thh`.

Must include: RIL/telephony, camera HAL, Wi-Fi, audio, IMS, keymaster 4.0
beanpod service and rc, gatekeeper/TEE (`teei_daemon`, `mcDriverDaemon`,
`vendor/thh/ta/*.ta`), `vendor/etc/vintf/manifest.xml`, and matching firmware.
Missing blobs cause broken radio/camera/Wi-Fi, not build errors. Do not mix
firmware builds. NVRAM/IMEI dumps are device identity, never ROM blobs.

## Build path (high level, no device writes)

1. Workstation: Ubuntu 22.04, `repo`, JDK 11 for LOS 18.1, `ccache`, 16 GB RAM
   minimum (64 GB recommended for 23+), 300 GB+ free disk.
2. `repo init -u https://github.com/LineageOS/android.git -b lineage-18.1 --git-lfs`
   then copy `local_manifest-x682c.xml` into `.repo/local_manifests/` and
   `repo sync`.
3. Extract V366 vendor blobs into `vendor/infinix/hot10/proprietary/`.
4. Replace tree's prebuilt kernel with `stock-v366-Image.gz` if matching the
   exact V366 firmware; keep stock `dtb.img`/`dtbo.img` from the same boot.
5. `breakfast hot10` / `mka` targeted to `lineage_hot10`.
6. Validate first on emulator/Cuttlefish for framework-only changes. Vendor,
   RIL, camera, TEE, and boot behavior still need a spare physical X682C.

## Effort and risk

- LOS 18.1 rebuild with existing tree: days if manifest syncs and blobs extract.
- LOS 17.1: similar or lower effort, best vendor match.
- LOS 21+: weeks to months. VNDK 29 APEX, HIDL keymaster via `km_compat`,
  A14 QPR2 HAL removals, and kernel 4.14 floor all bite.
- No exact kernel source means kernel fixes are limited to prebuilt binaries or
  unrelated MT6768 4.14 sources.
- AVB in the tree uses test keys and flags=3; stock ROM without a signed
  vendor/system will still hit the Orange State/dm-verity wall.

## Saved files

- `local_manifest-x682c.xml` — corrected manifest
- `upstream-local_manifest-11.xml`, `upstream-eleven.xml` — upstream manifests
- `upstream-proprietary-files-A11.txt`, `upstream-proprietary-files-17.1.txt`
- `upstream-vendor-hot10.mk` — upstream vendor make file
- `vendor-files.txt`, `vendor-blob-candidates.txt` — stock vendor inventory
- `stock-v366-Image.gz` — exact V366 prebuilt kernel

Skipped: no source sync or build was attempted; no device writes. Risk: the
2024 `hot10` build cannot be proven to come from these exact GitHub branches,
and the public vendor tree contains only a fraction of needed blobs.
