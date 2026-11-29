#!/usr/bin/env python3
"""Write partitions from image files with the MTK DA, then read them back.

Usage:
  tools/mtkclient/.venv/bin/python scripts/flash-partition.py \
      PART FILE [PART FILE ...]

  PART=recovery IMAGE=/path/recovery.img \
    tools/mtkclient/.venv/bin/python scripts/flash-partition.py

Run after `bypass_utility` printed `Protection disabled`, as the first
mtkclient process. Same connection rules as dump-nvram.py.

Each image must not be larger than its partition. Only the named partitions
are written. Every read-back is compared against the image SHA256.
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

args = sys.argv[1:]
if args:
    if len(args) % 2:
        sys.exit("usage: flash-partition.py PART FILE [PART FILE ...]")
    pairs = [(args[i], args[i + 1]) for i in range(0, len(args), 2)]
else:
    part = os.environ.get("PART")
    image = os.environ.get("IMAGE")
    if not part or not image:
        sys.exit("set PART and IMAGE, or pass PART FILE pairs")
    pairs = [(part, image)]
pairs = [(p, os.path.abspath(f)) for p, f in pairs]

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

for part_name, image_path in pairs:
    part = parts.get(part_name)
    if part is None:
        sys.exit("partition not found: " + part_name)
    with open(image_path, "rb") as fh:
        image = fh.read()
    if len(image) > part.sectors * 0x200:
        sys.exit(f"image too large: {len(image)} > {part.sectors * 0x200}")

    image_hash = hashlib.sha256(image).hexdigest()
    addr = part.sector * 0x200
    length = part.sectors * 0x200

    print(f"writing {part_name}: {len(image)} bytes from {image_path}")
    if not mtk.daloader.writeflash(addr, len(image), image_path, parttype="user"):
        sys.exit("writeflash failed")

    print("reading back")
    after = mtk.daloader.readflash(addr, length, "", parttype="user", display=False)
    after_hash = hashlib.sha256(after[:len(image)]).hexdigest()
    print("image sha256:", image_hash)
    print("read  sha256:", after_hash)
    if after_hash != image_hash:
        sys.exit("MISMATCH: " + part_name)
    print("OK:", part_name)
