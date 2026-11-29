# Recovery flash notes

Device: Infinix HOT 10 X682C, MT6768, exact build
`X682C-H694CD-Q-GL-220729V366`.

## Partitions

| Partition | Size | Notes |
|:---|:---|:---|
| boot | 32 MiB (`0x2000000`) | stock kernel + ramdisk |
| recovery | 32 MiB (`0x2000000`) | custom recovery target |
| vbmeta | 4 KiB file, 8 MiB partition | AVB verification control |
| misc | 8 KiB BCB at offset 0 | `boot-recovery` flag lives here |
| super | 5,855,248,384 bytes | system/vendor/product logical |

## Artifacts and hashes

- TWRP 3.5.2_10-LayeardDevMod — latest working, release v1.2.0 and current phone image (`x682c-twrp.img`, 27,762,688 bytes)
  `64228ba3bd0ae50e2775390b89f4ec0903fd9d99e274dd6b7880f2570d51aab1`
- TWRP 3.5.2_10-Senpai, rollback only (`x682c-twrp-senpai.img`,
  26,505,216 bytes) `c067a7d874fa491fa074185cf692f6220078cda69c0c887a8f781d81415ab6ea`
- vbmeta, verification disabled, flags=2 (`vbmeta-disabled.img`, 4,096 bytes)
  `65f5493e01ede7e538a14df063013a921ecd122680c7d3b3598d46fc7a916517`
- BCB clear (`bcb-clear.img`, 4,096 zero bytes)
  `ad7facb2586fc6e966c004d7d1d16b024f5805ff7cb47c7a85dabd8b48892ca7`
- Stock recovery
  `445b0b302022e1f8948ddbbd60ebf802e91db21366a430ecf8f72dca6e39de58`

## Flash commands

From Android (fastboot):

```sh
adb reboot bootloader
fastboot flash vbmeta vbmeta-disabled.img
fastboot flash recovery x682c-twrp.img
fastboot reboot recovery
```

From BROM (battery disconnected, Volume Up + Volume Down, plug USB):

```sh
cd tools/bypass_utility && ../mtkclient/.venv/bin/python main.py
# wait for: Protection disabled
cd ../..
tools/mtkclient/.venv/bin/python scripts/flash-partition.py \
  vbmeta recovery/orangefox/output/vbmeta-disabled.img \
  recovery x682c-twrp.img
```

Clear a stuck `boot-recovery` loop (BROM):

```sh
tools/mtkclient/.venv/bin/python scripts/flash-partition.py misc backup/bcb-clear.img
```

## Warning

`fastboot boot` is broken on this LK for every image. Never use it to test;
always `fastboot flash`.
