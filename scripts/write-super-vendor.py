#!/usr/bin/env python3
"""Write a logical partition image into the super partition via the MTK DA.

The logical offset comes from `lpdump` and is in 512-byte sectors relative to
the start of the super partition. Only that byte range is written; the rest of
super is untouched. Read-back is compared by SHA256.

Usage:
  VENDOR_IMG=/path/vendor.img VENDOR_SECTOR=8763392 \
    tools/mtkclient/.venv/bin/python scripts/write-super-vendor.py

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

IMAGE = os.path.abspath(os.environ.get("VENDOR_IMG", "/tmp/opencode/lpout/vendor.img"))
SECTOR = int(os.environ.get("VENDOR_SECTOR", "8763392"))
SUPER_NAME = os.environ.get("SUPER_NAME", "super")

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
part = parts.get(SUPER_NAME)
if part is None:
    sys.exit("partition not found: " + SUPER_NAME)

with open(IMAGE, "rb") as fh:
    image = fh.read()

addr = (part.sector + SECTOR) * 0x200
end = addr + len(image)
if end > (part.sector + part.sectors) * 0x200:
    sys.exit("image extends past super partition")

image_hash = hashlib.sha256(image).hexdigest()
print(f"super start={part.sector} size={part.sectors}")
print(f"write offset={addr} length={len(image)}")

if not mtk.daloader.writeflash(addr, len(image), IMAGE, parttype="user"):
    sys.exit("writeflash failed")

print("reading back")
after = mtk.daloader.readflash(addr, len(image), "", parttype="user", display=False)
after_hash = hashlib.sha256(after).hexdigest()
print("image sha256:", image_hash)
print("read  sha256:", after_hash)
if after_hash != image_hash:
    sys.exit("MISMATCH")

print("OK: vendor written and verified")
