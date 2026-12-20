#!/usr/bin/env python3
"""產生「貼圖已改成繁中」的 CHK 本體，輸出到 work/patched_chk/<名稱>.body
build_full_nsp.py 會自動把 patched_chk/ 下的檔案併入 RES10.RDB。
用 tools/tex_venv 的 python 執行。"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rdblib
import translate_modeselect as M

OUT = os.path.join(HERE, "patched_chk")
os.makedirs(OUT, exist_ok=True)
r = rdblib.RdiIndex()
t0 = time.time()
_, body = r.read_chk("MODESELECT.CHK")
new, done = M.process(body, preview=False)
assert len(new) == len(body), "CHK 長度不可變"
open(os.path.join(OUT, "MODESELECT.CHK.body"), "wb").write(new)
print(f"MODESELECT.CHK: {len(done)} 張貼圖改為繁中 ({time.time()-t0:.0f}s)")
