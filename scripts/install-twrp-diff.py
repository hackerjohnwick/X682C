#!/usr/bin/env python3
"""Install TWRP persistently without rewriting all of system.

1. Write stock system image (known-good base).
2. Write only the 4 KiB blocks that differ in the offline-patched system
   (removes /system/recovery-from-boot.p and install-recovery.sh).
3. Write vbmeta with verification disabled.
4. Write working TWRP 3.5.2 to recovery.
"""
import hashlib
import logging
import os
import sys
import tempfile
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

STOCK_SYSTEM = os.environ.get("STOCK_SYSTEM", "/tmp/opencode/lpout/system.img")
PATCHED_SYSTEM = os.environ.get("PATCHED_SYSTEM", "/tmp/opencode/lpout/system-patched.img")
VBMETA_IMG = os.path.join(ROOT, "recovery", "orangefox", "output", "vbmeta-disabled.img")
TWRP_IMG = "/tmp/opencode/twrp-original-padded.img"
SYSTEM_SECTOR_IN_SUPER = 5785600

BLK = 4096
ranges = []
with open(STOCK_SYSTEM, "rb") as a, open(PATCHED_SYSTEM, "rb") as b:
    cur = None
    i = 0
    while True:
        x = a.read(BLK)
        y = b.read(BLK)
        if not x and not y:
            break
        if x != y:
            if cur and cur[1] == i:
                cur[1] = i + 1
            else:
                if cur:
                    ranges.append(tuple(cur))
                cur = [i, i + 1]
        i += 1
    if cur:
        ranges.append(tuple(cur))
print(f"changed ranges: {len(ranges)}, blocks: {sum(r[1]-r[0] for r in ranges)}")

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
superpart = parts["super"]

sys_addr = (superpart.sector + SYSTEM_SECTOR_IN_SUPER) * 0x200
sys_len = os.path.getsize(STOCK_SYSTEM)
print(f"system: write {sys_len} bytes at {sys_addr}")
if not mtk.daloader.writeflash(sys_addr, sys_len, STOCK_SYSTEM, parttype="user"):
    sys.exit("stock system write failed")

tmp = tempfile.NamedTemporaryFile(prefix="sysblk_", delete=False)
tmp.close()
with open(PATCHED_SYSTEM, "rb") as src:
    for start, end in ranges:
        src.seek(start * BLK)
        blob = src.read((end - start) * BLK)
        with open(tmp.name, "wb") as out:
            out.write(blob)
        addr = sys_addr + start * BLK
        if not mtk.daloader.writeflash(addr, len(blob), tmp.name, parttype="user"):
            sys.exit(f"block write failed at {start}")
os.unlink(tmp.name)
print("system diff blocks written")

def simple_write(part_name, image, verify=True):
    part = parts[part_name]
    addr = part.sector * 0x200
    length = os.path.getsize(image)
    print(f"{part_name}: write {length} bytes")
    if not mtk.daloader.writeflash(addr, length, image, parttype="user"):
        sys.exit("write failed: " + part_name)
    if verify:
        probe = min(length, 1 << 20)
        with open(image, "rb") as fh:
            expect = hashlib.sha256(fh.read(probe)).hexdigest()
        got = mtk.daloader.readflash(addr, probe, "", parttype="user", display=False)
        if hashlib.sha256(got).hexdigest() != expect:
            sys.exit("verify failed: " + part_name)
        print(f"{part_name}: verify OK")

simple_write("vbmeta", VBMETA_IMG, verify=False)
simple_write("recovery", TWRP_IMG, verify=True)
print("OK: normal TWRP + patched system installed")
