#!/usr/bin/env python3
"""Full normal-state restore: stock super, patched system, vbmeta, TWRP.

Order:
  1. write raw stock super.img to the super partition
  2. write offline-patched system (no recovery-restore files) at the ROM layout
  3. write vbmeta with verification disabled (flags=2)
  4. write the working TWRP 3.5.2 image to recovery

All writes are followed by a sample read-back check (full for small parts).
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

SUPER_IMG = "/tmp/opencode/super.raw"
SYSTEM_IMG = "/tmp/opencode/lpout/system-patched.img"
VBMETA_IMG = os.path.join(ROOT, "recovery", "orangefox", "output", "vbmeta-disabled.img")
TWRP_IMG = "/tmp/opencode/twrp-original-padded.img"
SYSTEM_SECTOR_IN_SUPER = 5785600  # ROM layout, from lpdump of super.img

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

def size_of(path):
    return os.path.getsize(path)

def write_verify(part_name, image, offset_bytes=0, sample=True):
    part = parts.get(part_name)
    if part is None:
        sys.exit("partition not found: " + part_name)
    length = size_of(image)
    addr = part.sector * 0x200 + offset_bytes
    if addr + length > (part.sector + part.sectors) * 0x200:
        sys.exit(f"{part_name}: image does not fit")
    print(f"{part_name}: write {length} bytes at {addr}")
    if not mtk.daloader.writeflash(addr, length, image, parttype="user"):
        sys.exit(f"writeflash failed: {part_name}")
    probe = (1 << 20) if sample else length
    probe = min(probe, length)
    with open(image, "rb") as fh:
        fh.seek(offset_bytes)
        expect = hashlib.sha256(fh.read(probe)).hexdigest()
    got = mtk.daloader.readflash(addr, probe, "", parttype="user", display=False)
    if hashlib.sha256(got).hexdigest() != expect:
        sys.exit(f"verify failed: {part_name}")
    print(f"{part_name}: verify OK")

write_verify("super", SUPER_IMG, 0, sample=True)
write_verify("super", SYSTEM_IMG, SYSTEM_SECTOR_IN_SUPER * 0x200, sample=True)
write_verify("vbmeta", VBMETA_IMG, 0, sample=False)
write_verify("recovery", TWRP_IMG, 0, sample=True)

print("OK: normal state restored")
