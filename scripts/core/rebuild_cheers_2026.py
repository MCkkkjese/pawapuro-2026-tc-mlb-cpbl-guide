#!/usr/bin/env python3
"""
rebuild_cheers_2026.py — 從頭重建 100% 同步 2026 最新名單的應援曲系統：
  1. 直接讀取目前遊戲內活體 SEN_SCS.CHK，依球員真實姓名精準配對個人官方 MP3
     （含轉隊跨資料夾搜尋，讓曾頌恩、王威晨、高宇杰、陳俊秀、岳東華、江坤宇、詹子賢、岳政華、宋晟睿等全數找回個人曲！）
  2. 15 位 WBC 中華隊 + 全部有個人 MP3 的中職打者（總計 < 94 人）全數直接放入 Konami 原生 94 格 orig_ta[0..93]，
     完全不使用易出錯的 0x71XXXXXX 複製 E1 事件！無個人 MP3 的新人則在 TABLE_A_EXT 指向該隊專屬嗆司曲。
  3. 徹底修正「對手（紅襪／MLB）上壘／出局／得分亂播中職應援曲」Bug：
     - col 0..16（日職 12 隊 + MLB 30 隊）：100% 還原 Konami 原廠音效，絕不套用中職／兄弟情境曲！
     - col 17..23（中職 6 隊 + 中華隊）：各自獨立使用 expand_table_b.TEAM_SITUATIONAL_SONGS 克隆事件！
  4. 直接輸出至 S2Arm_Stadium_Mod/romfs/cdvdroot/sound/ (Music_Ouen.bnk + Music_Ouen.pck)
     並同步寫入 main.patched.bin 的 TABLE_A_EXT (0x5313020) 與 TABLE_B_EXT (0x5CAF410)。
"""
import concurrent.futures
import glob
import os
import struct
import sys
import time
import zlib

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, WORK_DIR)

import expand_table_b
import build_cheers
import build_cheers_mod_ct
import build_cheers_v2
import rdblib

MAIN_PATH = "/Volumes/威中Mac/本地switch/games/2026-2027/image/mac/main.patched.bin"
ORIG_MAIN = "/Volumes/威中Mac/實況野球2026/拆包遊戲/pawapuro2026/exefs/main"
MOD_CDVD = "/Volumes/威中Mac/實況野球2026/模式測試/mods/S2Arm_Stadium_Mod/romfs/cdvdroot"
OUT_SND = os.path.join(MOD_CDVD, "sound")

CPBL_RANGES = [
    ("樂天桃猿",       539, 568),
    ("富邦悍將",       568, 597),
    ("統一7-ELEVEn獅", 597, 626),
    ("中信兄弟",       626, 655),
    ("味全龍",         655, 684),
    ("台鋼雄鷹",       684, 718),
]

# 經反組譯 main.patched.bin 實證：
#   - Row 3/7 (上壘安打)、Row 8 (出局/三振)、Row 9 (全壘打)、Row 13 (局間/換場)、Row 15 (得分)
#     全部呼叫 vtable+0xc8 (0x2ABAC08)，在對手進攻時會誤取我方欄位。
#   - Row 16 (勝利曲, 0x2AB9DE8/0x2AB9FE4) 的 w1 (col) 與 w0 (勝方) 相反：
#     w24 >= w23 時傳入 w1=1 (敗方!)、w0=0 (勝方)，導致紅襪贏球時誤播中華隊勝利曲！
# 因此 col 17..23 在 Row 3/7/8/9/13/15/16 一律還原原廠乾淨音效；僅保留 Row 12 (開場)！
RESTORED_ORIGINAL_ROWS = frozenset((3, 7, 8, 9, 13, 15, 16))
ACTIVE_SITUATIONAL_ROWS = {
    r: k for r, k in expand_table_b.SITUATIONAL_ROWS.items() if r not in RESTORED_ORIGINAL_ROWS
}


def norm_name(s: str) -> str:
    return s.replace("・", "").replace("·", "").replace("．", "").replace(".", "").replace(" ", "").strip()


def read_live_scs() -> bytes:
    dec = rdblib.crypt_bytes(open(os.path.join(MOD_CDVD, "RES00.RDI"), "rb").read(), rdblib.RDI_KEY)
    flag3, fcnt = struct.unpack_from("<II", dec, 12)
    t2cnt = struct.unpack_from("<I", dec, 36)[0]
    off = 48 + (16 if flag3 == 2 else 8)
    name_offs = struct.unpack_from(f"<{fcnt}I", dec, off)
    entries_off = off + fcnt * 4
    names_base = entries_off + fcnt * 9 + t2cnt * 8
    n2i = {dec[names_base + no : dec.index(b"\x00", names_base + no)].decode("ascii", "ignore"): i for i, no in enumerate(name_offs)}
    gsec, dec_sz, _ = struct.unpack_from("<IIB", dec, entries_off + n2i["SEN_SCS.CHK"] * 9)
    with open(os.path.join(MOD_CDVD, "RES10.RDB"), "rb") as f:
        f.seek((gsec - rdblib.RES10_SECTOR_BASE) * 0x200)
        raw = rdblib.crypt_bytes(f.read(dec_sz + 0x800), rdblib.RDI_KEY ^ rdblib.generate_key("SEN_SCS.CHK"))
    return zlib.decompress(raw[0x20 : 0x20 + struct.unpack_from("<I", raw, 0x18)[0]])


def build_mp3_lookup():
    """建立跨隊 MP3 查找表：(team_dir, norm_name) -> best mp3, 以及全域 norm_name -> best mp3。"""
    team_map = {}
    global_map = {}
    for d in sorted(os.listdir(build_cheers.MP3_ROOT)):
        dp = os.path.join(build_cheers.MP3_ROOT, d)
        if not os.path.isdir(dp) or d == "中華隊用曲":
            continue
        files = set(os.listdir(dp))
        # Collect unique player prefixes
        prefixes = set()
        for fn in files:
            if fn.endswith(".mp3") and "_" in fn:
                prefixes.add(fn.rsplit("_", 1)[0])
        for pref in prefixes:
            # Prefer _0 (official), then _2 for 陳傑憲 in 統一, then _1, _2, _3
            order = ("0", "2", "1", "3") if ("統一" in d and pref == "陳傑憲") else ("0", "1", "2", "3")
            cand = next((f"{pref}_{k}.mp3" for k in order if f"{pref}_{k}.mp3" in files), None)
            if cand:
                full = os.path.join(dp, cand)
                nn = norm_name(pref)
                team_map[(d, nn)] = full
                global_map.setdefault(nn, full)
                if len(nn) >= 4:
                    global_map.setdefault(nn[:4], full)
    return team_map, global_map


def find_player_mp3(tname: str, nm: str, team_map: dict, global_map: dict):
    nn = norm_name(nm)
    # 1. Shared CT official MP3 (e.g. 江坤宇, 宋晟睿, 陳傑憲, 張育成, 吳念庭, 陳晨威, 林安可, 吉力吉撈)
    for k_nm, k_mp in build_cheers_mod_ct.SHARED_CT_MP3.items():
        if norm_name(k_nm) == nn or (len(nn) >= 4 and norm_name(k_nm) == nn[:4]):
            best = build_cheers_v2.prefer_official_mp3(k_mp)
            if os.path.exists(best):
                return best
    # 2. Player's own team folder
    for (d, k_nn), full in team_map.items():
        if d.startswith(tname[:2]) and (k_nn == nn or (len(nn) >= 4 and k_nn == nn[:4])):
            return full
    # 3. Cross-team fallback (for 2026 traded players like 姚冠瑋 / 林書逸 / 拿莫)
    if nn in global_map:
        return global_map[nn]
    if len(nn) >= 4 and nn[:4] in global_map:
        return global_map[nn[:4]]
    return None


def main():
    t0 = time.time()
    print("=== [1/4] 讀取活體 2026 SEN_SCS.CHK 並精準配對所有個人應援曲 MP3 ===")
    scs = read_live_scs()
    team_map, global_map = build_mp3_lookup()

    ct_entries = [
        {"team": "中華台北(WBC)", "name": nm, "role": role, "pid": pid, "mp3": build_cheers_v2.prefer_official_mp3(mp3)}
        for pid, nm, role, mp3 in build_cheers_mod_ct.WBC_CT_PLAYERS
        if os.path.exists(build_cheers_v2.prefer_official_mp3(mp3))
    ]
    ct_pids = {e["pid"] for e in ct_entries}

    cpbl_with_mp3 = []
    cpbl_fallback = []
    for tnm, s0, s1 in CPBL_RANGES:
        for s in range(s0, s1):
            r = scs[0x20 + s * 524 : 0x20 + (s + 1) * 524]
            pc = (int.from_bytes(r[0x12E:0x137], "little") >> 44) & 0xF
            if pc == 1:
                continue  # batters only
            nm = r[:0x54].split(b"\x00")[0].decode("utf-8", "replace").strip()
            pid = struct.unpack_from("<H", r, 0x10C)[0]
            if pid in ct_pids:
                continue
            mp3 = find_player_mp3(tnm, nm, team_map, global_map)
            if mp3:
                cpbl_with_mp3.append({"team": tnm, "name": nm, "pid": pid, "mp3": mp3})
                if tnm == "中信兄弟":
                    print(f"  [中信兄弟] {nm:6s} pid={pid} -> {os.path.basename(mp3)}")
            else:
                cpbl_fallback.append({"team": tnm, "name": nm, "pid": pid})
                if tnm == "中信兄弟":
                    print(f"  [中信兄弟] {nm:6s} pid={pid} -> (無個人MP3，改播兄弟嗆司曲)")

    # 每隊先放一人，確保各隊都有人在原生 94 槽（額外槽要借用該隊的 e2/e3 得點圈曲）
    lead = {}
    for e in cpbl_with_mp3:
        lead.setdefault(e["team"], e)
    cpbl_with_mp3 = list(lead.values()) + [e for e in cpbl_with_mp3 if e is not lead[e["team"]]]
    native_selected = ct_entries + cpbl_with_mp3
    assert len(native_selected) <= expand_table_b.TABLE_A_EXT_CNT, (
        f"Too many personal songs ({len(native_selected)}) for 120 TABLE_A_EXT slots!"
    )
    base_slots = min(len(native_selected), build_cheers.TABLE_A_CNT)
    extra_cnt = len(native_selected) - base_slots
    print(f"  個人應援曲總數: WBC={len(ct_entries)} + CPBL={len(cpbl_with_mp3)} = {len(native_selected)} 人（原生 94 槽={base_slots} + 獨立複製 E1={extra_cnt}）")
    print(f"  其餘無個人 MP3 打者 (改播該隊專屬嗆司曲): {len(cpbl_fallback)} 人")

    # 準備各隊嗆司曲池
    ct_chances_resolved = [
        build_cheers_v2.prefer_official_mp3(p)
        for p in build_cheers_mod_ct.CT_CHANCES
        if os.path.exists(build_cheers_v2.prefer_official_mp3(p))
    ]
    team_chances = {"中華台北(WBC)": [("CT", p) for p in ct_chances_resolved]}
    all_chance_mp3s = list(ct_chances_resolved)
    SKIP_CHANCE_TITLES = {
        "勝利卡農", "我的兄弟", "兄弟戰歌",
        "獅王點將錄", "王者之獅",
        "桃猿男兒", "做伙勝利",
        "Go Stronger",
        "蓋世鷹雄",
    }
    for tn, specs in build_cheers.TEAM_CHANCE_SPECS.items():
        lst = []
        for title, num in specs:
            if title in SKIP_CHANCE_TITLES:
                continue
            p = build_cheers.find_chance_mp3(tn, title, num)
            if p:
                lst.append((title, p))
                all_chance_mp3s.append(p)
        team_chances[tn] = lst

    ext_sit_mp3s = list(dict.fromkeys(
        expand_table_b.TEAM_SITUATIONAL_SONGS[col][k]
        for col in range(17, expand_table_b.NEW_COLS)
        for k in ACTIVE_SITUATIONAL_ROWS.values()
    ))
    uniq_mp3s = list(dict.fromkeys([p["mp3"] for p in native_selected] + all_chance_mp3s + ext_sit_mp3s))
    print(f"  唯一 MP3 總數: {len(uniq_mp3s)} 首")

    print("\n=== [2/4] 轉檔 48kHz 16-bit STEREO PCM (利用快取加速) ===")
    wem_by_mp3 = {}
    workers = max(2, min(6, (os.cpu_count() or 4) - 1))
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
        for i, (mp, wem) in enumerate(ex.map(build_cheers_v2.convert_mp3_stereo, uniq_mp3s), 1):
            wem_by_mp3[mp] = wem
    print(f"  MP3 轉檔完成 ({time.time()-t0:.1f}s)")

    silent_wem = build_cheers_v2.make_stereo_pcm_wem(b"\x00" * (48000 // 20 * 4), sr=48000)

    print("\n=== [3/4] 組裝乾淨 Music_Ouen.bnk + Music_Ouen.pck（col 0..16 全原廠，col 17..23 獨立中職/中華隊） ===")
    with open(os.path.join(build_cheers.SRC_SND, "Music_Ouen.bnk"), "rb") as f:
        bnk = bytearray(f.read())
    events, actions, objs, sound_offs = build_cheers.parse_bnk_hirc(bnk)

    sound_orig_wid = {}
    for soid, so in sound_offs.items():
        sound_orig_wid[soid] = struct.unpack_from("<I", bnk, so + 9)[0]
        if struct.unpack_from("<I", bnk, so + 4)[0] == 0x00040001:
            struct.pack_into("<I", bnk, so + 4, 0x00010001)

    with open(ORIG_MAIN, "rb") as f:
        orig_main = f.read()
    orig_ta = [struct.unpack_from("<4I", orig_main, build_cheers.TABLE_A_FO + i * 16) for i in range(build_cheers.TABLE_A_CNT)]
    orig_tb = [struct.unpack_from("<I", orig_main, build_cheers.TABLE_B_FO + i * 4)[0] for i in range(build_cheers.TABLE_B_CNT)]

    tb_all_wids = set()
    for eid in orig_tb:
        p, m = build_cheers.get_event_layer_sounds(eid, events, actions, objs)
        for s in p + m:
            tb_all_wids.add(sound_orig_wid[s])

    ta_all_wids = set()
    for slot_i in range(build_cheers.TABLE_A_CNT):
        _, e1, e2, e3 = orig_ta[slot_i]
        for eid in (e1, e2, e3):
            p, m = build_cheers.get_event_layer_sounds(eid, events, actions, objs)
            for s in p + m:
                ta_all_wids.add(sound_orig_wid[s])

    ta_pool = sorted(ta_all_wids - tb_all_wids)
    SILENT_WID = ta_pool[0]
    wid_to_mp3 = {SILENT_WID: "SILENT"}

    # 歸零交錯淡入淡出時間，杜絕雙軌重疊回音
    for oid, (ot, ob, bnk_off) in objs.items():
        if ot == 5 and len(ob) >= 82:
            ft = struct.unpack_from("<f", bnk, bnk_off + 78)[0]
            if 100.0 <= ft <= 10000.0:
                struct.pack_into("<f", bnk, bnk_off + 78, 0.0)

    all_chance_uniq = list(dict.fromkeys([mp for lst in team_chances.values() for _, mp in lst]))
    pool_cursor = 1
    bat_wids = {}
    for slot_i, pl in enumerate(native_selected):
        bat_wids[slot_i] = ta_pool[pool_cursor]
        wid_to_mp3[ta_pool[pool_cursor]] = pl["mp3"]
        pool_cursor += 1
    chance_mp3_to_wid = {}
    for mp in all_chance_uniq:
        chance_mp3_to_wid[mp] = ta_pool[pool_cursor]
        wid_to_mp3[ta_pool[pool_cursor]] = mp
        pool_cursor += 1
    ext_sit_mp3_to_wid = {}
    for mp in ext_sit_mp3s:
        ext_sit_mp3_to_wid[mp] = ta_pool[pool_cursor]
        wid_to_mp3[ta_pool[pool_cursor]] = mp
        pool_cursor += 1
    assert pool_cursor <= len(ta_pool), f"ta_pool overflow: {pool_cursor} > {len(ta_pool)}"

    # 指派原生 TABLE_A 槽位 (0..base_slots-1)
    team_e2_e3 = {}
    for slot_i in range(base_slots):
        pl = native_selected[slot_i]
        bat_wid = bat_wids[slot_i]
        c_list = [mp for _, mp in team_chances.get(pl["team"], [])] or [pl["mp3"]]
        _, e1, e2, e3 = orig_ta[slot_i]
        team_e2_e3.setdefault(pl["team"], (e2, e3))
        prims, mutes = build_cheers.get_event_layer_sounds(e1, events, actions, objs)
        for soid in prims:
            struct.pack_into("<I", bnk, sound_offs[soid] + 9, bat_wid)
        for soid in mutes:
            struct.pack_into("<I", bnk, sound_offs[soid] + 9, SILENT_WID)
        for base_off, eid in ((0, e3), (4, e2)):
            prims, mutes = build_cheers.get_event_layer_sounds(eid, events, actions, objs)
            for k, soid in enumerate(prims):
                c_mp = c_list[(slot_i + base_off + k) % len(c_list)]
                c_wid = chance_mp3_to_wid.get(c_mp, bat_wid)
                struct.pack_into("<I", bnk, sound_offs[soid] + 9, c_wid)
            for soid in mutes:
                struct.pack_into("<I", bnk, sound_offs[soid] + 9, SILENT_WID)

    # TABLE_B col 0..16：TB[0..50] 背景鼓聲靜音；其餘（含 col 12..16 MLB 30隊！）100% 還原 Konami 原廠音效！
    bg_drum_wids = {99490150, 934926788, 1064795635, 477272665, 876786335}
    orig_tb_wids_needed = set()
    for tb_i, eid in enumerate(orig_tb):
        prims, mutes = build_cheers.get_event_layer_sounds(eid, events, actions, objs)
        if tb_i <= 50:
            for soid in prims + mutes:
                struct.pack_into("<I", bnk, sound_offs[soid] + 9, SILENT_WID)
        else:
            for soid in prims:
                w = sound_orig_wid[soid]
                if w in bg_drum_wids:
                    struct.pack_into("<I", bnk, sound_offs[soid] + 9, SILENT_WID)
                elif w not in wid_to_mp3:
                    wid_to_mp3[w] = f"ORIG_{w}"
                    orig_tb_wids_needed.add(w)
            for soid in mutes:
                struct.pack_into("<I", bnk, sound_offs[soid] + 9, SILENT_WID)

    ta_eids_set = {e for row in orig_ta for e in row[1:]}
    tb_eids_set = set(orig_tb)
    for eid in set(events.keys()) - ta_eids_set - tb_eids_set:
        prims, mutes = build_cheers.get_event_layer_sounds(eid, events, actions, objs)
        for soid in prims:
            w = sound_orig_wid[soid]
            if w not in bg_drum_wids and w not in wid_to_mp3:
                wid_to_mp3[w] = f"ORIG_{w}"
                orig_tb_wids_needed.add(w)
        for soid in mutes:
            struct.pack_into("<I", bnk, sound_offs[soid] + 9, SILENT_WID)

    # 只為 col 17..23（中職 6 隊 + 中華隊）複製無誤判問題的獨立情境事件 (Row 12 開場)！
    new_event_map = expand_table_b.clone_hirc_events_for_expanded_cols(
        bnk, orig_tb, events, actions, objs, sound_offs, ext_sit_mp3_to_wid, SILENT_WID,
        rows=ACTIVE_SITUATIONAL_ROWS,
    )
    extra_bat_wids = [bat_wids[i] for i in range(base_slots, len(native_selected))]
    extra_e1_ids = (
        expand_table_b.clone_hirc_e1_events_for_extra_players(bnk, orig_ta[0][1], extra_bat_wids, SILENT_WID)
        if extra_bat_wids else []
    )

    # 驗證 BNK HIRC 完整性
    v_events, v_actions, v_objs, _ = build_cheers.parse_bnk_hirc(bnk)
    for (r, c), new_eid in new_event_map.items():
        assert new_eid in v_events
        vp, _ = build_cheers.get_event_layer_sounds(new_eid, v_events, v_actions, v_objs)
        assert len(vp) >= 1
    for new_e1 in extra_e1_ids:
        assert new_e1 in v_events
        vp, _ = build_cheers.get_event_layer_sounds(new_e1, v_events, v_actions, v_objs)
        assert len(vp) >= 1

    os.makedirs(OUT_SND, exist_ok=True)
    out_bnk = os.path.join(OUT_SND, "Music_Ouen.bnk")
    with open(out_bnk, "wb") as f:
        f.write(bnk)

    # 重建 Music_Ouen.pck
    src_pck_path = os.path.join(build_cheers.SRC_SND, "Music_Ouen.pck")
    with open(src_pck_path, "rb") as f:
        raw_hdr = f.read(65536)
        hdr_sz, ver, lang_sz, bnk_sz, wem_sz = struct.unpack_from("<5I", raw_hdr, 4)
        wem_tbl_off = 28 + lang_sz + bnk_sz
        wem_cnt = struct.unpack_from("<I", raw_hdr, wem_tbl_off)[0]
        orig_raw_wems = []
        for i in range(wem_cnt):
            wid, mult, sz, off_m, lid = struct.unpack_from("<5I", raw_hdr, wem_tbl_off + 4 + i * 20)
            if wid in orig_tb_wids_needed:
                f.seek(off_m * mult)
                orig_raw_wems.append((wid, f.read(sz)))

    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
        for wid, wb in ex.map(build_cheers_v2.convert_orig_wem_stereo, orig_raw_wems):
            wem_by_mp3[f"ORIG_{wid}"] = wb

    header_end = 8 + hdr_sz
    data_start = (header_end + 15) & ~15
    out_hdr = bytearray(raw_hdr[:header_end])
    if len(out_hdr) < data_start:
        out_hdr.extend(b"\x00" * (data_start - len(out_hdr)))

    used_mp3s = list(dict.fromkeys([v for v in wid_to_mp3.values() if v != "SILENT"]))
    mp3_loc = {"SILENT": (data_start, len(silent_wem))}
    data_blobs = [silent_wem]
    pad = (16 - (len(silent_wem) % 16)) % 16
    if pad:
        data_blobs.append(b"\x00" * pad)
    cur_off = data_start + len(silent_wem) + pad

    for mp in used_mp3s:
        wb = wem_by_mp3[mp]
        mp3_loc[mp] = (cur_off, len(wb))
        data_blobs.append(wb)
        pad = (16 - (len(wb) % 16)) % 16
        if pad:
            data_blobs.append(b"\x00" * pad)
        cur_off += len(wb) + pad

    for i in range(wem_cnt):
        ent_off = wem_tbl_off + 4 + i * 20
        wid, mult, sz, off_m, lid = struct.unpack_from("<5I", out_hdr, ent_off)
        target = wid_to_mp3.get(wid, "SILENT")
        t_off, t_sz = mp3_loc[target]
        struct.pack_into("<5I", out_hdr, ent_off, wid, 1, t_sz, t_off, lid)

    out_pck = os.path.join(OUT_SND, "Music_Ouen.pck")
    with open(out_pck, "wb") as f:
        f.write(out_hdr)
        for b in data_blobs:
            f.write(b)

    # 驗證全部 1,613 WEM 格式
    with open(out_pck, "rb") as f:
        for i in range(wem_cnt):
            ent_off = wem_tbl_off + 4 + i * 20
            wid, mult, sz, off_m, lid = struct.unpack_from("<5I", out_hdr, ent_off)
            f.seek(off_m * mult)
            wh = f.read(44)
            ft, ch, sr = struct.unpack_from("<HHI", wh, 20)
            ch_cfg = struct.unpack_from("<I", wh, 40)[0]
            assert (ft, ch, sr, ch_cfg) == (0xFFFE, 2, 48000, 0x00003102)
    print(f"  WROTE & VERIFIED {out_bnk} + {out_pck} ({os.path.getsize(out_pck)/1e6:.1f} MB, 1613/1613 PCM OK!)")

    print("\n=== [4/4] 更新 main.patched.bin 的 TABLE_A_EXT (120 格) 與 TABLE_B_EXT (24 欄) ===")
    data = bytearray(open(MAIN_PATH, "rb").read())

    # 組裝 TABLE_A_EXT：先放全部原生個人曲 + 額外獨立複製 E1 個人曲，再放無個人 MP3 打者（播該隊專屬嗆司曲 e3），依 pid 升冪排序
    ta_rows = []
    for slot_i in range(base_slots):
        pl = native_selected[slot_i]
        _, e1, e2, e3 = orig_ta[slot_i]
        ta_rows.append((pl["pid"], e1, e2, e3))
    for k, slot_i in enumerate(range(base_slots, len(native_selected))):
        pl = native_selected[slot_i]
        e2, e3 = team_e2_e3[pl["team"]]
        ta_rows.append((pl["pid"], extra_e1_ids[k], e2, e3))
    used_pids = {r[0] for r in ta_rows}
    for pl in cpbl_fallback:
        if pl["pid"] not in used_pids and len(ta_rows) < expand_table_b.TABLE_A_EXT_CNT:
            e2, e3 = team_e2_e3[pl["team"]]
            ta_rows.append((pl["pid"], e3, e2, e3))
            used_pids.add(pl["pid"])
    ta_rows.sort(key=lambda x: x[0])
    padded_ta = ta_rows + [(0, 0, 0, 0)] * (expand_table_b.TABLE_A_EXT_CNT - len(ta_rows))
    for i, (pid, e1, e2, e3) in enumerate(padded_ta):
        struct.pack_into("<4I", data, expand_table_b.TABLE_A_EXT_VA + i * 16, pid, e1, e2, e3)

    # 組裝 17 x 24 TABLE_B_EXT：col 0..16 全原廠；col 17..23 僅保留開場(12)獨立情境曲，
    # Row 3/7/8/9/13/15 (vtable+0xc8) 與 Row 16 (0x2AB9DE8/0x2AB9FE4 勝敗相反) 一律還原原廠乾淨音效！
    for row in range(17):
        for col in range(17):
            eid = orig_tb[row * 17 + col]
            struct.pack_into("<I", data, expand_table_b.TABLE_B_EXT_VA + (row * 24 + col) * 4, eid)
        for col in range(17, 24):
            if row in RESTORED_ORIGINAL_ROWS:
                eid = orig_tb[row * 17 + 16]
            else:
                eid = new_event_map.get((row, col), orig_tb[row * 17 + 16])
            struct.pack_into("<I", data, expand_table_b.TABLE_B_EXT_VA + (row * 24 + col) * 4, eid)

    tmp = MAIN_PATH + ".tmp"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, MAIN_PATH)
    print(f"  UPDATED {MAIN_PATH}: TABLE_A_EXT={len(ta_rows)} rows (personal={len(native_selected)}, team-chant={len(ta_rows)-len(native_selected)}), TABLE_B_EXT=17x24 clean!")
    print(f"ALL DONE in {time.time()-t0:.1f}s!")


if __name__ == "__main__":
    main()
