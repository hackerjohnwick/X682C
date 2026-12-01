#!/usr/bin/env python3
"""Restore stock V366 super + known-good vbmeta state via BROM/DA.

Must be the FIRST mtkclient process after bypass_utility prints
"Protection disabled". Writes and verifies:

  super         <- /tmp/opencode/super.raw  (phone's own stock full super dump)
  vbmeta_system <- exact V366 vbmeta_system.img
  vbmeta        <- vbmeta-disabled.img      (bare, flags=2, used by working TWRP)
  misc          <- 4 KiB zeros              (clear BCB)

All hashes are streamed from disk, so a 5.5 GB image does not load into RAM.

Usage (from $HOME/Infinix, after bypass):
  tools/mtkclient/.venv/bin/python scripts/restore-stock.py
"""
import hashlib
import logging
import os
import sys
import time
from pathlib import Path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools", "mtkclient"))

from mtkclient.config.mtk_config import MtkConfig  # noqa: E402
from mtkclient.Library.mtk_class import Mtk  # noqa: E402
from mtkclient.Library.DA.mtk_da_handler import DaHandler  # noqa: E402
from mtkclient.Library.Partitions.gpt import GptSettings  # noqa: E402

PKG = os.path.join(ROOT, "firmware", "V366",
                   "X682C-H694CD-Q-GL-220729V366(MobiFirmware.com)")
PRELOADER = os.path.join(PKG, "preloader_x682c_h694.bin")
IMAGES = [
    ("super", "/tmp/opencode/super.raw"),
    ("vbmeta_system", os.path.join(PKG, "vbmeta_system.img")),
    ("vbmeta", os.path.join(ROOT, "tools", "vbmeta-disabled.img")),
    ("misc", os.path.join(ROOT, "tools", "bcb-clear.img")),
]
VERIFY = Path("/tmp/opencode/restore-verify")
VERIFY.mkdir(parents=True, exist_ok=True)


def file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


config = MtkConfig(loglevel=logging.INFO, gui=None, guiprogress=None)
config.gpt_settings = GptSettings(0, 0, 0)
mtk = Mtk(config=config, loglevel=logging.INFO)

connected = False
for attempt in range(1, 11):
    print(f"connect attempt {attempt}", flush=True)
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
if gpt is None:
    sys.exit("Could not read GPT")
parts = {p.name: p for p in gpt.partentries}

for name, image in IMAGES:
    part = parts.get(name)
    if part is None:
        sys.exit("partition not found: " + name)
    size = os.path.getsize(image)
    part_size = part.sectors * 0x200
    if size > part_size:
        sys.exit(f"image too large: {name} {size} > {part_size}")
    addr = part.sector * 0x200
    expected = file_sha256(image)
    print(f"writing {name}: {size} bytes, sha256 {expected}", flush=True)
    if not mtk.daloader.writeflash(addr, size, image, parttype="user"):
        sys.exit("writeflash failed: " + name)
    back = str(VERIFY / (name + ".bin"))
    print(f"reading {name} back", flush=True)
    mtk.daloader.readflash(addr, size, back, parttype="user", display=False)
    got = file_sha256(back)
    print(f"read  sha256: {got}", flush=True)
    if got != expected:
        sys.exit("MISMATCH: " + name)
    print("OK:", name, flush=True)

print("OK: stock super + vbmeta state restored", flush=True)
