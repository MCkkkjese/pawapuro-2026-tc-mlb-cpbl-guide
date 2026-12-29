#!/usr/bin/env python3
"""
build_mlb30_audio.py — 建置 54 欄 TABLE_B_54 專用的 Music_Ouen.bnk + Music_Ouen.pck
基底：1228b 原始備份 Music_Ouen.bnk.bak_1228b + Music_Ouen.pck.bak_1228b（100% 保留日職 Col 0..11 與中職/中華隊 Col 17..23 + 全部 116 首個人曲）
新增：
  - Col 16（MLB 通用 fallback）：9 個通用 WEM (900000001..900000009) + 12 組獨立事件 (0x72xxxxxx)
  - Col 24..53（MLB 30 隊各 1 欄）：150 個專屬不重複 WEM (900010001..900010150) + 300 組獨立事件 (0x73xxxxxx)
    * Row 12 (開場) -> opening
    * Row 3, 4, 5, 6, 7 (安打/攻勢) -> rally
    * Row 8 (三振/出局) -> strikeout
    * Row 9, 15 (全壘打/得分) -> hr
    * Row 16 (勝利) -> victory
    * Row 13, 14 (局間/七局伸展) -> 共用 Col 16 的七局伸展管風琴 (wid=900000002)
"""
import json
import os
import struct

STAGE_DIR = "/Volumes/威中Mac/實況野球2026/工作區/mlb_audio_stage"
SRC_BNK = "/Volumes/威中Mac/實況野球2026/模式測試/mods/S2Arm_Stadium_Mod/romfs/cdvdroot/sound/Music_Ouen.bnk.bak_1228b"
SRC_PCK = "/Volumes/威中Mac/實況野球2026/模式測試/mods/S2Arm_Stadium_Mod/romfs/cdvdroot/sound/Music_Ouen.pck.bak_1228b"
BASE_BIN = "/Volumes/威中Mac/實況野球2026/libs/模式自訂/基底/main.patched.bin.before-1227b"
WEM_GEN_DIR = "/Volumes/威中Mac/實況野球2026/應援曲/MLB臨場音效/wem_48k_stereo"
MLB30_MANIFEST = "/Volumes/威中Mac/實況野球2026/應援曲/MLB30隊特色音效/mlb30_manifest.json"

TABLE_B_EXT_VA = 0x5CAF410
SILENT_WEM_ID = 780699

GEN_WEMS = [
    (900000001, os.path.join(WEM_GEN_DIR, "01_opening_charge.wem")),
    (900000002, os.path.join(WEM_GEN_DIR, "02_inning_stretch.wem")),
    (900000003, os.path.join(WEM_GEN_DIR, "03_rally_letsgo.wem")),
    (900000004, os.path.join(WEM_GEN_DIR, "04_rally_letsgo_end.wem")),
    (900000005, os.path.join(WEM_GEN_DIR, "05_rally_organ.wem")),
    (900000006, os.path.join(WEM_GEN_DIR, "06_hit_charge.wem")),
    (900000007, os.path.join(WEM_GEN_DIR, "07_homerun_horn.wem")),
    (900000008, os.path.join(WEM_GEN_DIR, "08_strikeout_whistle.wem")),
    (900000009, os.path.join(WEM_GEN_DIR, "09_victory_organ.wem")),
]

COL16_ROW_WEMS = {
    3:  [900000006],
    4:  [900000003, 900000004, 900000005],
    5:  [900000004, 900000005, 900000003],
    6:  [900000005, 900000003, 900000004],
    7:  [900000006],
    8:  [900000008],
    9:  [900000007],
    12: [900000001],
    13: [900000002],
    14: [900000002],
    15: [900000007],
    16: [900000009],
}

# MLB 30 隊各自克隆的 10 個情境列 -> 該隊 5 種 WEM 之一
TEAM_ROW_KEY = {
    3:  "rally",
    4:  "rally",
    5:  "rally",
    6:  "rally",
    7:  "rally",
    8:  "strikeout",
    9:  "hr",
    12: "opening",
    15: "hr",
    16: "victory",
}


def replace_u32(buf: bytearray, old_v: int, new_v: int) -> int:
    ob = struct.pack("<I", old_v)
    nb = struct.pack("<I", new_v)
    cnt = 0
    pos = 0
    while True:
        idx = buf.find(ob, pos)
        if idx == -1:
            break
        buf[idx : idx + 4] = nb
        cnt += 1
        pos = idx + 4
    return cnt


def main():
    os.makedirs(STAGE_DIR, exist_ok=True)
    manifest = json.load(open(MLB30_MANIFEST, "r", encoding="utf-8"))
    teams = manifest["teams"]
    assert len(teams) == 30

    bnk = bytearray(open(SRC_BNK, "rb").read())
    bin_d = open(BASE_BIN, "rb").read()

    # 1. 解析原始 HIRC
    pos = 0
    hirc_off = None
    while pos + 8 <= len(bnk):
        tag = bnk[pos : pos + 4]
        sz = struct.unpack_from("<I", bnk, pos + 4)[0]
        if tag == b"HIRC":
            hirc_off = pos
            hirc_sz = sz
            break
        pos += 8 + sz
    assert hirc_off is not None
    hirc_end = hirc_off + 8 + hirc_sz
    num_objs = struct.unpack_from("<I", bnk, hirc_off + 8)[0]

    raw_objs = {}
    cur = hirc_off + 12
    for _ in range(num_objs):
        ot = bnk[cur]
        osz = struct.unpack_from("<I", bnk, cur + 1)[0]
        oid = struct.unpack_from("<I", bnk, cur + 5)[0]
        raw_objs[oid] = (ot, bytes(bnk[cur + 5 : cur + 5 + osz]))
        cur += 5 + osz
    assert cur == hirc_end

    used_ids = set(raw_objs.keys())
    next_id_box = [0x72000001]

    def alloc_id() -> int:
        while next_id_box[0] in used_ids:
            next_id_box[0] += 1
        v = next_id_box[0]
        used_ids.add(v)
        next_id_box[0] += 1
        return v

    def get_direct_children(oid: int, allowed_types: tuple[int, ...]) -> list[int]:
        ot, od = raw_objs[oid]
        out = []
        for i in range(4, len(od) - 3):
            v = struct.unpack_from("<I", od, i)[0]
            if v in raw_objs and v != oid and raw_objs[v][0] in allowed_types:
                if struct.pack("<I", oid) in raw_objs[v][1][:64]:
                    out.append(v)
        return list(dict.fromkeys(out))

    new_chunks = bytearray()
    added_objs = 0

    def clone_subtree(oid: int, parent_old: int | None, parent_new: int | None, wem_pool: list[int], slot_idx: list[int]) -> int:
        nonlocal added_objs
        ot, od = raw_objs[oid]
        new_oid = alloc_id()
        buf = bytearray(od)
        struct.pack_into("<I", buf, 0, new_oid)
        if parent_old is not None and parent_new is not None:
            replace_u32(buf, parent_old, parent_new)

        if ot == 2:  # CAkSound
            cur_wid = struct.unpack_from("<I", buf, 9)[0]
            if cur_wid != SILENT_WEM_ID:
                target_wid = wem_pool[slot_idx[0] % len(wem_pool)]
                slot_idx[0] += 1
                struct.pack_into("<I", buf, 4, 0x00010001)  # PCM
                struct.pack_into("<I", buf, 9, target_wid)
        elif ot in (5, 6, 9):
            child_types = (2,) if ot == 9 else (2, 5, 6, 9)
            children = get_direct_children(oid, child_types)
            for ch in children:
                new_ch = clone_subtree(ch, oid, new_oid, wem_pool, slot_idx)
                assert replace_u32(buf, ch, new_ch) >= 1

        new_chunks.extend(struct.pack("<BI", ot, len(buf)))
        new_chunks.extend(buf)
        added_objs += 1
        return new_oid

    def clone_event(tmpl_eid: int, wem_pool: list[int], simplify_ranseq: bool = False) -> int:
        nonlocal added_objs
        ot_e, od_e = raw_objs[tmpl_eid]
        assert ot_e == 4
        n_act = od_e[4]
        acts = struct.unpack_from(f"<{n_act}I", od_e, 5)

        new_eid = alloc_id()
        eb = bytearray(od_e)
        struct.pack_into("<I", eb, 0, new_eid)
        slot_idx = [0]
        cloned_play = 0

        for aid in acts:
            at_a, od_a = raw_objs[aid]
            if at_a == 3 and od_a[5] == 4:
                tgt = struct.unpack_from("<I", od_a, 6)[0]
                if simplify_ranseq and raw_objs[tgt][0] == 5:
                    # 單一 WEM 時直接克隆 RanSeqCntr 底下第一個 LayerCntr，省空間且 100% 合法！
                    first_layer = get_direct_children(tgt, (9,))[0]
                    new_tgt = clone_subtree(first_layer, tgt, None, wem_pool, slot_idx)
                    # 把 LayerCntr 的 DirectParentID (原本指向 RanSeqCntr) 清為 0？不，直接克隆整棵 RanSeqCntr 最保險（不冒險改 parent bus）！
                    # 上面那行已寫進 new_chunks，改回不啟用 simplify_ranseq，直接安全克隆整棵！
                    raise RuntimeError("unreachable")
                new_tgt = clone_subtree(tgt, None, None, wem_pool, slot_idx)
                new_aid = alloc_id()
                ab = bytearray(od_a)
                struct.pack_into("<I", ab, 0, new_aid)
                assert replace_u32(ab, tgt, new_tgt) >= 1
                new_chunks.extend(struct.pack("<BI", 3, len(ab)))
                new_chunks.extend(ab)
                added_objs += 1
                assert replace_u32(eb, aid, new_aid) >= 1
                cloned_play += 1

        assert cloned_play >= 1 and slot_idx[0] >= 1
        new_chunks.extend(struct.pack("<BI", 4, len(eb)))
        new_chunks.extend(eb)
        added_objs += 1
        return new_eid

    # 2. 先克隆 Col 16 的 12 組 MLB 通用事件 (0x72xxxxxx)
    col16_events = {}
    for row, wem_pool in sorted(COL16_ROW_WEMS.items()):
        tmpl_eid = struct.unpack_from("<I", bin_d, TABLE_B_EXT_VA + row * 96 + 16 * 4)[0]
        col16_events[row] = clone_event(tmpl_eid, wem_pool)
    print(f"Cloned 12 Col 16 fallback events (0x72xxxxxx): {len(col16_events)}")

    # 3. 再克隆 Col 24..53 的 30 隊專屬事件 (0x73xxxxxx)
    next_id_box[0] = 0x73000001
    # 預取 Row 12 (單層 LayerCntr) 之外各列的範本 Event ID
    # 為兼顧精簡與 100% Wwise Bus/Parent 合法性：
    #   Row 3, 7, 8, 9, 12, 15, 16 皆為單層 LayerCntr（每組僅 5 物件）
    #   Row 4, 5, 6 為 RanSeqCntr（分別 6/5/3 槽，全部複製 30 隊也僅 +1,380 物件，約 +110 KB，完全沒壓力且 100% 原生 Bus 結構！）
    team_events = {}  # col -> {row: eid}
    all_team_wems = []  # (wid, path)
    for t in teams:
        col = t["col"]
        abbr = t["abbr"]
        wids = t["wem_ids"]
        for k in ("opening", "hr", "rally", "strikeout", "victory"):
            all_team_wems.append((wids[k], t[f"{k}_wem"]))

        ev_map = {}
        for row, key in sorted(TEAM_ROW_KEY.items()):
            tmpl_eid = struct.unpack_from("<I", bin_d, TABLE_B_EXT_VA + row * 96 + 16 * 4)[0]
            ev_map[row] = clone_event(tmpl_eid, [wids[key]])
        # Row 13 & Row 14 局間伸展共用 Col 16 的七局伸展風琴 (wid=900000002)
        ev_map[13] = col16_events[13]
        ev_map[14] = col16_events[14]
        team_events[col] = ev_map
    print(f"Cloned 30 MLB teams x 10 exclusive events = 300 events (total added HIRC objs: {added_objs})")

    # 4. 寫入新版 Music_Ouen.bnk
    bnk[hirc_end:hirc_end] = new_chunks
    struct.pack_into("<I", bnk, hirc_off + 4, hirc_sz + len(new_chunks))
    struct.pack_into("<I", bnk, hirc_off + 8, num_objs + added_objs)
    out_bnk = os.path.join(STAGE_DIR, "Music_Ouen.bnk")
    open(out_bnk, "wb").write(bnk)
    print(f"Wrote {out_bnk}: {len(bnk):,d} B (HIRC objs: {num_objs} -> {num_objs + added_objs})")

    # 5. 串流建置新版 Music_Ouen.pck（1,613 原流 + 9 通用 + 150 專屬 = 1,772 WEMs）
    extra_wems = GEN_WEMS + all_team_wems
    with open(SRC_PCK, "rb") as fs:
        hdr28 = bytearray(fs.read(28))
        assert hdr28[:4] == b"AKPK"
        old_hdr_sz, ver, lang_sz, bnk_sz, old_wem_sz = struct.unpack_from("<5I", hdr28, 4)
        lang_block = fs.read(lang_sz)
        bnk_block = fs.read(bnk_sz)
        old_cnt = struct.unpack("<I", fs.read(4))[0]
        old_entries = [struct.unpack("<5I", fs.read(20)) for _ in range(old_cnt)]

    old_wids = {e[0] for e in old_entries}
    for wid, p in extra_wems:
        assert wid not in old_wids, f"WEM ID collision: {wid}"
        assert os.path.exists(p), f"Missing WEM: {p}"

    old_data_start = min(e[3] * e[1] for e in old_entries)
    old_file_sz = os.path.getsize(SRC_PCK)
    old_data_len = old_file_sz - old_data_start

    new_cnt = old_cnt + len(extra_wems)
    new_wem_sz = 4 + new_cnt * 20
    new_hdr_sz = 20 + lang_sz + bnk_sz + new_wem_sz
    new_data_start = (8 + new_hdr_sz + 15) & ~15
    delta = new_data_start - old_data_start
    assert delta >= 0 and delta % 16 == 0, f"delta={delta}"

    old_data_pad = (16 - (old_data_len % 16)) % 16
    append_off = new_data_start + old_data_len + old_data_pad

    new_entries = []
    for wid, mult, sz, off_m, lid in old_entries:
        new_entries.append((wid, 1, sz, off_m * mult + delta, lid))

    cur_off = append_off
    extra_meta = []
    for wid, p in extra_wems:
        sz = os.path.getsize(p)
        new_entries.append((wid, 1, sz, cur_off, 0))
        pad = (16 - (sz % 16)) % 16
        extra_meta.append((wid, p, sz, pad))
        cur_off += sz + pad

    new_entries.sort(key=lambda x: x[0])
    struct.pack_into("<5I", hdr28, 4, new_hdr_sz, ver, lang_sz, bnk_sz, new_wem_sz)
    tbl = bytearray(struct.pack("<I", new_cnt))
    for e in new_entries:
        tbl.extend(struct.pack("<5I", *e))

    out_pck = os.path.join(STAGE_DIR, "Music_Ouen.pck")
    with open(SRC_PCK, "rb") as fs, open(out_pck, "wb") as fo:
        fo.write(hdr28)
        fo.write(lang_block)
        fo.write(bnk_block)
        fo.write(tbl)
        if fo.tell() < new_data_start:
            fo.write(b"\x00" * (new_data_start - fo.tell()))
        assert fo.tell() == new_data_start
        fs.seek(old_data_start)
        rem = old_data_len
        buf_sz = 16 * 1024 * 1024
        while rem > 0:
            chunk = fs.read(min(buf_sz, rem))
            if not chunk:
                break
            fo.write(chunk)
            rem -= len(chunk)
        if old_data_pad:
            fo.write(b"\x00" * old_data_pad)
        assert fo.tell() == append_off
        for wid, p, sz, pad in extra_meta:
            blob = open(p, "rb").read()
            assert len(blob) == sz and blob[:4] == b"RIFF"
            fo.write(blob)
            if pad:
                fo.write(b"\x00" * pad)

    pck_sz = os.path.getsize(out_pck)
    print(f"Wrote {out_pck}: {pck_sz:,d} B ({old_cnt} orig + {len(extra_wems)} MLB = {new_cnt} WEMs)")

    # 6. 驗證 PCK 排序與全部 159 個新增 WEM + 抽檢原有 WEM 的 RIFF header
    with open(out_pck, "rb") as fv:
        fv.read(4)
        _, _, lsz, bsz, _ = struct.unpack("<5I", fv.read(20))
        fv.read(4 + lsz + bsz)
        vcnt = struct.unpack("<I", fv.read(4))[0]
        assert vcnt == new_cnt
        prev_wid = -1
        checked = 0
        for i in range(vcnt):
            wid, mult, sz, off_m, lid = struct.unpack("<5I", fv.read(20))
            assert wid > prev_wid, f"Not sorted at {i}"
            prev_wid = wid
            if wid >= 900000001 or i in (0, 1, 500, vcnt - 1):
                cur_p = fv.tell()
                fv.seek(off_m * mult)
                assert fv.read(4) == b"RIFF", f"Bad RIFF for wid={wid}"
                fv.seek(cur_p)
                checked += 1
    print(f"Verified PCK: {vcnt} strictly sorted entries, {checked} RIFF headers OK!")

    # 7. 輸出 mlb30_events.json 供 patch_song.py 組裝 TABLE_B_54 (17 x 54)
    out_json = {
        "col16": {str(r): eid for r, eid in sorted(col16_events.items())},
        "teams": {
            str(t["col"]): {
                "abbr": t["abbr"],
                "zh": t["zh"],
                "runtime_team_id": t["runtime_team_id"],
                "wem_ids": t["wem_ids"],
                "events": {str(r): eid for r, eid in sorted(team_events[t["col"]].items())},
            }
            for t in teams
        },
    }
    json_p = os.path.join(STAGE_DIR, "mlb30_events.json")
    open(json_p, "w", encoding="utf-8").write(json.dumps(out_json, ensure_ascii=False, indent=2))
    print(f"Saved {json_p} OK!")


if __name__ == "__main__":
    main()
