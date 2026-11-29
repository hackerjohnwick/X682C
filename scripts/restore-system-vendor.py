#!/usr/bin/env python3
"""Restore system and vendor logical partitions into super from images.

Uses the phone's own LP extents (from its on-device metadata), not the ROM
image layout. Each extent is written at super_start + extent sector and
sample-verified by read-back.

Extents (logical sector in image, sector in super, sector count):
  system: (0,6739968,2976768) (2976768,10748424,24) (2977736,10748488,968)
  vendor: (0,9717760,1028928) (1028928,5785288,8)
"""
import hashlib
import logging
import os
import shutil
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

SYSTEM = os.environ.get("SYSTEM_IMG", "/tmp/opencode/lpout/system.img")
VENDOR = os.environ.get("VENDOR_IMG", "/tmp/opencode/lpout/vendor.img")
JOBS = [
    ("system", SYSTEM, [(0, 6739968, 2976768), (2976768, 10748488, 968), (2977736, 10748424, 24)]),
    ("vendor", VENDOR, [(0, 9717760, 1028928), (1028928, 5785288, 8)]),
]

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
superpart = parts.get("super")
if superpart is None:
    sys.exit("super partition not found")

tmp = tempfile.NamedTemporaryFile(prefix="lp_", delete=False)
tmp.close()

def sample_verify(addr, length, expect_sha):
    probe = min(length, 1 << 20)
    got = mtk.daloader.readflash(addr, probe, "", parttype="user", display=False)
    return hashlib.sha256(got).hexdigest() == expect_sha

for name, image_path, extents in JOBS:
    with open(image_path, "rb") as src:
        for img_sector, super_sector, nsectors in extents:
            length = nsectors * 512
            src.seek(img_sector * 512)
            with open(tmp.name, "wb") as out:
                left = length
                while left:
                    chunk = src.read(min(left, 8 << 20))
                    if not chunk:
                        sys.exit("short read from " + image_path)
                    out.write(chunk)
                    left -= len(chunk)
            addr = (superpart.sector + super_sector) * 0x200
            print(f"{name}: write {length} bytes at super sector {super_sector}")
            if not mtk.daloader.writeflash(addr, length, tmp.name, parttype="user"):
                sys.exit("writeflash failed")
            with open(tmp.name, "rb") as fh:
                expect = hashlib.sha256(fh.read(1 << 20)).hexdigest()
            if not sample_verify(addr, length, expect):
                sys.exit(f"verify failed for {name} at {super_sector}")
            print(f"{name}: sample verify OK at {super_sector}")

os.unlink(tmp.name)
print("OK: system and vendor restored")
