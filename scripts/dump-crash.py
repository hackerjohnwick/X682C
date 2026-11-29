#!/usr/bin/env python3
"""Read-only dump of MTK expdb and misc partitions.

Writes nothing to the device. Run after `bypass_utility` printed
`Protection disabled`, as the first mtkclient process.
"""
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

DUMP_PARTS = ("expdb", "misc")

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
outdir = os.path.join(ROOT, "backup", f"bootlog-{stamp}")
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

print("done, nothing written to device")
