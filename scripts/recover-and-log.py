#!/usr/bin/env python3
"""Dump MTK crash logs, then restore stock recovery.

Reads `expdb` (MTK exception log) and `misc` (bootloader control block) to
`backup/crash-<timestamp>/`, then writes the exact V366 stock recovery image
and verifies it by reading back.

Run after `bypass_utility` printed `Protection disabled`, as the first
mtkclient process.
"""
import hashlib
import logging
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools", "mtkclient"))

from mtkclient.config.mtk_config import MtkConfig  # noqa: E402
from mtkclient.Library.mtk_class import Mtk  # noqa: E402
from mtkclient.Library.DA.mtk_da_handler import DaHandler  # noqa: E402
from mtkclient.Library.Partitions.gpt import GptSettings  # noqa: E402

PKG = os.path.join(ROOT, "firmware", "V366",
                   "X682C-H694CD-Q-GL-220729V366(MobiFirmware.com)")
PRELOADER = os.path.join(PKG, "preloader_x682c_h694.bin")
STOCK_RECOVERY = os.path.join(PKG, "recovery.img")

DUMP_PARTS = ("expdb", "misc", "recovery")

config = MtkConfig(loglevel=logging.INFO, gui=None, guiprogress=None)
config.gpt_settings = GptSettings(0, 0, 0)
mtk = Mtk(config=config, loglevel=logging.INFO)

connected = False
for attempt in range(1, 11):
    print(f"connect attempt {attempt}")
    if mtk.preloader.init():
        connected = True
        break
    try:
        mtk.port.close()
    except Exception:
        pass
    time.sleep(3)
    mtk = Mtk(config=config, loglevel=logging.INFO)
if not connected:
    sys.exit("Could not connect to BROM")

mtk.preloader.get_target_config()
with open(PRELOADER, "rb") as fh:
    config.preloader = fh.read()
mtk.daloader.patch = True

handler = DaHandler(mtk, logging.INFO)
mtk = handler.configure_da(mtk)
if mtk is None:
    sys.exit("DA configuration failed")

data, gpt = mtk.daloader.get_gpt(parttype="user")
parts = {p.name: p for p in gpt.partentries}

stamp = time.strftime("%Y%m%d-%H%M%S")
outdir = os.path.join(ROOT, "backup", f"crash-{stamp}")
os.makedirs(outdir, exist_ok=True)

for name in DUMP_PARTS:
    part = parts.get(name)
    if part is None:
        print(f"skip missing partition {name}")
        continue
    addr = part.sector * 0x200
    size = part.sectors * 0x200
    print(f"reading {name}: {size} bytes")
    blob = mtk.daloader.readflash(addr, size, "", parttype="user", display=False)
    path = os.path.join(outdir, f"{name}.bin")
    with open(path, "wb") as fh:
        fh.write(blob)
    print(f"wrote {path} ({len(blob)} bytes)")

part = parts.get("recovery")
if part is None:
    sys.exit("recovery partition not found")
with open(STOCK_RECOVERY, "rb") as fh:
    image = fh.read()
image_hash = hashlib.sha256(image).hexdigest()
addr = part.sector * 0x200
length = part.sectors * 0x200

print(f"restoring stock recovery: {len(image)} bytes")
if not mtk.daloader.writeflash(addr, len(image), STOCK_RECOVERY, parttype="user"):
    sys.exit("writeflash failed")

after = mtk.daloader.readflash(addr, length, "", parttype="user", display=False)
after_hash = hashlib.sha256(after[:len(image)]).hexdigest()
print("image sha256:", image_hash)
print("read  sha256:", after_hash)
if after_hash != image_hash:
    sys.exit("MISMATCH")

print("OK: stock recovery restored, crash logs in", outdir)
