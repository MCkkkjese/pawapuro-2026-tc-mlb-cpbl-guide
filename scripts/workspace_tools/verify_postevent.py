#!/usr/bin/env python3
"""
verify_postevent.py — 靜音隱形測試 (S2A_AUDIO_VOLUME=0) 下，透過 mem.py hook:
  1) Wwise PostEvent (0x2e6d730): 記錄 (event_id, game_obj_id, caller_va)
  2) Row 12 開場曲取 col 後 (0x2ab8bf8): 記錄 (col, marker=0xC0120000)
  3) 路由器入口 (0x2e68c28): 記錄 (team_id, marker=0x7E4D0000)
並支援唯讀區段 (0x2e84000..0x5051000) 0 寫入檢查！
"""
import argparse
import os
import struct
import sys
import numpy as np

sys.path.insert(0, "/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b")
sys.path.insert(0, "/Volumes/威中Mac/實況野球2026/工作區")

BUF_META_FILE = "/Volumes/威中Mac/實況野球2026/工作區/mlb_audio_stage/.hook_buf.txt"
POST_EVENT_VA = 0x2E6D730
TRAMP_PE = 0x2E83F00
TRAMP_R12 = 0x2E83F60
TRAMP_RTR = 0x2E83FA0

KNOWN_EVENTS = {
    0x72000001: "MLB Row3  安打上壘A (wid=900000006 06_hit_charge)",
    0x72000006: "MLB Row4  打席攻勢 (wid=900000003/4/5)",
    0x7200001b: "MLB Row5  得點圈攻勢 (wid=900000003/4/5)",
    0x7200002d: "MLB Row6  嗆司攻勢 (wid=900000003/4/5)",
    0x72000039: "MLB Row7  安打上壘B (wid=900000006 06_hit_charge)",
    0x7200003e: "MLB Row8  三振/出局 (wid=900000008 08_strikeout_whistle)",
    0x72000043: "MLB Row9  全壘打 (wid=900000007 07_homerun_horn)",
    0x72000048: "MLB Row12 開場/賽前 (wid=900000001 01_opening_charge)",
    0x7200004d: "MLB Row13 一/七局間 (wid=900000002 02_inning_stretch)",
    0x72000052: "MLB Row14 局間伸展 (wid=900000002 02_inning_stretch)",
    0x7200006b: "MLB Row15 得分 (wid=900000007 07_homerun_horn)",
    0x72000070: "MLB Row16 勝利 (wid=900000009 09_victory_organ)",
    0x70000001: "CPBL Col17 中信兄弟開場 (勝利卡農)",
    0x70000006: "CPBL Col18 樂天桃猿開場 (桃猿男兒)",
    0x7000000b: "CPBL Col19 富邦悍將開場 (Go Stronger)",
    0x70000010: "CPBL Col20 統一獅開場 (獅王點將錄)",
    0x70000015: "CPBL Col21 味全龍開場 (開場曲)",
    0x7000001a: "CPBL Col22 台鋼雄鷹開場 (蓋世鷹雄)",
    0x7000001f: "CT   Col23 中華隊開場 (041 中職元年主題曲) [不應在MLB出現!]",
    0x04a26702: "ORIG Row12 Col16 原廠通用開場曲",
}

def _load_mlb30_events():
    import json
    p = "/Volumes/威中Mac/實況野球2026/工作區/mlb_audio_stage/mlb30_events.json"
    if not os.path.exists(p):
        return
    d = json.load(open(p, "r", encoding="utf-8"))
    row_key = {3:"rally",4:"rally",5:"rally",6:"rally",7:"rally",8:"strikeout",9:"hr",12:"opening",13:"stretch",14:"stretch",15:"hr",16:"victory"}
    for col_s, t in d["teams"].items():
        abbr, zh, wids = t["abbr"], t["zh"], t["wem_ids"]
        for r_s, eid in t["events"].items():
            r = int(r_s)
            k = row_key.get(r, "?")
            wid = wids.get(k, 900000002 if k == "stretch" else 0)
            if eid not in KNOWN_EVENTS:
                KNOWN_EVENTS[eid] = f"MLB30 {abbr}({zh},Col{col_s}) Row{r:02d} {k} (wid={wid})"

_load_mlb30_events()


def install_hook():
    import mem
    from asm import asm

    b = mem.b()
    buf = mem.alloc(16384)
    mem.wr(buf, bytes(16384))

    # 1. PostEvent hook @ 0x2e6d730
    c_pe = asm(
        TRAMP_PE,
        f"""
        ldr x9, L_buf
        ldr w10, [x9]
        and w11, w10, #0x1ff
        add w10, w10, #1
        str w10, [x9]
        add x9, x9, #0x10
        add x9, x9, x11, lsl #4
        str w0, [x9]
        str w2, [x9, #4]
        ldr x12, L_base
        sub x12, x30, x12
        str x12, [x9, #8]
        sub sp, sp, #0x110
        b {POST_EVENT_VA + 4:#x}
        L_buf:  .quad {buf}
        L_base: .quad {b}
        """,
    )
    assert len(c_pe) <= 0x60

    # 2. Row 12 col hook @ 0x2ab8bf8 (orig: mov w19, w0)
    c_r12 = asm(
        TRAMP_R12,
        f"""
        ldr x9, L_b2
        ldr w10, [x9]
        and w11, w10, #0x1ff
        add w10, w10, #1
        str w10, [x9]
        add x9, x9, #0x10
        add x9, x9, x11, lsl #4
        str w0, [x9]
        mov w10, #0xc012
        str w10, [x9, #4]
        str xzr, [x9, #8]
        mov w19, w0
        b 0x2ab8bfc
        L_b2: .quad {buf}
        """,
    )
    assert len(c_r12) <= 0x40

    # 3. Router entry hook @ 0x2e68c28 (orig: mov w8, #0x10)
    c_rtr = asm(
        TRAMP_RTR,
        f"""
        ldr x9, L_b3
        ldr w10, [x9]
        and w11, w10, #0x1ff
        add w10, w10, #1
        str w10, [x9]
        add x9, x9, #0x10
        add x9, x9, x11, lsl #4
        str w0, [x9]
        mov w10, #0x7e4d
        str w10, [x9, #4]
        str xzr, [x9, #8]
        mov w8, #0x10
        b 0x2e68c2c
        L_b3: .quad {buf}
        """,
    )
    assert len(c_rtr) <= 0x40

    mem.code(b + TRAMP_PE, c_pe)
    mem.code(b + TRAMP_R12, c_r12)
    mem.code(b + TRAMP_RTR, c_rtr)
    mem.code(b + POST_EVENT_VA, asm(POST_EVENT_VA, f"b {TRAMP_PE:#x}"))
    mem.code(b + 0x2AB8BF8, asm(0x2AB8BF8, f"b {TRAMP_R12:#x}"))
    mem.code(b + 0x2E68C28, asm(0x2E68C28, f"b {TRAMP_RTR:#x}"))
    open(BUF_META_FILE, "w").write(f"{buf} {b}\n")
    print(f"Installed hooks (PostEvent + Row12_col + Router_tid), ring_buf={buf:#x}")


def clear_buf():
    import mem
    buf, _ = map(int, open(BUF_META_FILE).read().split())
    mem.wr(buf, bytes(16))
    print("Cleared ring buffer counter.")


def dump_events(label=""):
    import mem
    buf, _ = map(int, open(BUF_META_FILE).read().split())
    cnt = mem.u32(buf)
    n = min(cnt, 512)
    raw = mem.rd(buf + 0x10, n * 16)
    print(f"=== [{label}] Audio Trace (total={cnt}, showing {n}) ===")
    mlb_hits, cpbl_hits, r12_cols, rtr_tids = [], [], [], []
    for i in range(n):
        eid, gobj, caller = struct.unpack_from("<IIQ", raw, i * 16)
        if gobj == 0xC012:
            r12_cols.append(eid)
            print(f"  [{i:3d}] [ROW12_COL] col={eid} (0x{eid:x})")
        elif gobj == 0x7E4D:
            rtr_tids.append(eid)
            print(f"  [{i:3d}] [ROUTER_TID] team_id={eid} (0x{eid:x})")
        else:
            tag = KNOWN_EVENTS.get(eid, "")
            if tag or gobj in (300, 310):
                print(f"  [{i:3d}] [POSTEVENT] event={eid:#010x} gobj={gobj:4d} caller={caller:#010x}  {tag}")
            if (eid >> 24) in (0x72, 0x73):
                mlb_hits.append((eid, tag))
            if (eid >> 24) == 0x70:
                cpbl_hits.append((eid, tag))
    print(f"Summary [{label}]: Row12_cols={r12_cols} | Router_tids={[hex(x) for x in rtr_tids]} | MLB_events={len(mlb_hits)} | CPBL/CT_events={len(cpbl_hits)}")


def ro_check():
    import mem
    b = mem.b()
    a, e = 0x2E84000, 0x5051000
    f = np.fromfile("/Volumes/威中Mac/實況野球2026/模式測試/mac/main.patched.bin", "u1", e - a, offset=a)
    bad = []
    for o in range(a, e, 0x100000):
        n = min(0x100000, e - o)
        r = np.frombuffer(mem.rd(b + o, n), "u1")
        x = np.nonzero(r != f[o - a : o - a + n])[0]
        bad += [hex(o + int(k)) for k in x[:20]]
    print(f"RO check (0x2e84000..0x5051000): modified bytes = {len(bad)}", bad[:20])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--install", action="store_true")
    ap.add_argument("--clear", action="store_true")
    ap.add_argument("--dump", default=None)
    ap.add_argument("--ro", action="store_true")
    args = ap.parse_args()
    if args.install:
        install_hook()
    if args.clear:
        clear_buf()
    if args.dump is not None:
        dump_events(args.dump)
    if args.ro:
        ro_check()
