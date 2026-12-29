#!/usr/bin/env python3
"""
build_cheers_mod_ct.py — 建立輕量獨立外掛 Mod：CPBL_CT_Cheers_Mod
疊加在最終完整 NSP 上即可生效（完全不用重新打包 NSP！）：
  - 僅包含 3 個檔案：exefs/main、romfs/cdvdroot/sound/Music_Ouen.bnk、Music_Ouen.pck
  - TABLE_A (94 格) 同時寫死：
      * 內建 WBC 中華台北 15 人（14 位打者 + 陳威中 #27 播 Charge）
      * 中職六隊 79 位先發主力打者（平均分配 6 隊，每隊 13~14 人）
      * 重疊球員（陳傑憲、林安可、江坤宇、張育成、吉力吉撈、林子偉、吳念庭、陳晨威、張政禹、宋晟睿、蔣少宏）
        直接共用同一份 .wem 音檔，零空間浪費！
  - 得點圈 / 嗆司曲：中華台北播 Team Taiwan / Charge / 制霸天下 / 誰與爭鋒 / 登峰造極 / 猛象出擊 / 兄弟戰歌；
    中職六隊各自播該隊嗆司曲！
"""
import concurrent.futures
import json
import os
import struct
import sys
import time

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, WORK_DIR)

import build_cheers
import build_cpbl_mod
import cpbl_rosters

OUT_MOD = "/Volumes/威中Mac/實況野球2026/模式測試/mods/CPBL_CT_Cheers_Mod"
MP3_ROOT = build_cheers.MP3_ROOT
CT_DIR = os.path.join(MP3_ROOT, "中華隊用曲")

TRIM_DIR = os.path.join(CT_DIR, "已剪開頭")

# 內建 WBC 中華台北 (SEN_WBC.CHK tid=2082) 15 位真實 +0x109 球員編號（TABLE_A 真正查表欄位！）
WBC_CT_PLAYERS = [
    (5798,  "陳傑憲",   "OF", os.path.join(TRIM_DIR, "001 陳傑憲_2.mp3")),
    (9218,  "吉力吉撈", "C",  os.path.join(CT_DIR, "002 吉力吉撈_1.mp3")),
    (9572,  "林家正",   "C",  os.path.join(CT_DIR, "003 林家正_2.mp3")),
    (9573,  "蔣少宏",   "C",  os.path.join(CT_DIR, "004 蔣少宏_1.mp3")),
    (8505,  "鄭宗哲",   "2B", os.path.join(TRIM_DIR, "005 鄭宗哲_1.mp3")),
    (9576,  "林子偉",   "2B", os.path.join(CT_DIR, "006 林子偉_1.mp3")),
    (7138,  "張育成",   "3B", os.path.join(CT_DIR, "007 張育成_1.mp3")),
    (4631,  "吳念庭",   "1B", os.path.join(CT_DIR, "008 吳念庭_1.mp3")),
    (9659,  "江坤宇",   "SS", os.path.join(CT_DIR, "009 江坤宇_1.mp3")),
    (5799,  "林安可",   "OF", os.path.join(TRIM_DIR, "010 林安可_2.mp3")),
    (9219,  "陳晨威",   "OF", os.path.join(CT_DIR, "011 陳晨威_1.mp3")),
    (9578,  "張政禹",   "SS", os.path.join(CT_DIR, "012 張政禹_1.mp3")),
    (9722,  "宋晟睿",   "OF", os.path.join(CT_DIR, "013 宋晟睿_1.mp3")),
    (7051,  "費爾柴德", "OF", os.path.join(MP3_ROOT, "味全龍", "陳子豪_0.mp3")),
    (5702,  "陳威中",   "2W", os.path.join(CT_DIR, "036 蔣智賢_現場實錄_0.mp3")),
]

# 中華隊 9 首完整嗆司曲／得分機會輪播歌單（E3 一般得點圈 + E2 超級得點圈多槽位輪播！）
CT_CHANCES = [
    os.path.join(TRIM_DIR, "022 Team Taiwan_4.mp3"),
    os.path.join(CT_DIR, "014 台灣尚勇_0.mp3"),
    os.path.join(CT_DIR, "028 登峰造極_0.mp3"),
    os.path.join(CT_DIR, "016 Charge_0.mp3"),
    os.path.join(CT_DIR, "032 黃潮來襲_0.mp3"),
    os.path.join(CT_DIR, "026 制霸天下_0.mp3"),
    os.path.join(CT_DIR, "027 誰與爭鋒_0.mp3"),
    os.path.join(CT_DIR, "018 遍地開花_0.mp3"),
    os.path.join(TRIM_DIR, "022 Team Taiwan_4.mp3"),  # 1222：藍色風暴從中華隊移除，改成 Team Taiwan（富邦自己的不動）
]

# 中信兄弟＆中華隊 6 大情境功能曲（經反組譯 exefs/main 100% 實證對應真實列號）：
#   Row 12 賽前／開場 = 勝利卡農
#   Row 3, 7 上壘     = 我們兄弟（安打曲）
#   Row 8 出局／三振  = 兄弟三振出局曲
#   Row 15 得分       = 兄弟戰歌
#   Row 9 全壘打      = 兄弟戰歌
#   Row 16 勝利       = 勝利卡農（勝利曲）
#   Row 13 一/七局間  = 勝利卡農
CT_FUNC_SONGS = {
    "opening": os.path.join(CT_DIR, "034 勝利卡農_0.mp3"),
    "hit":     os.path.join(CT_DIR, "039 我們兄弟_安打曲_0.mp3"),
    "score":   os.path.join(TRIM_DIR, "035 兄弟戰歌_1.mp3"),
    "homerun": os.path.join(TRIM_DIR, "035 兄弟戰歌_1.mp3"),
    "out":     os.path.join(CT_DIR, "038 兄弟三振出局曲_0.mp3"),
    "victory": os.path.join(CT_DIR, "040 勝利卡農_勝利曲_0.mp3"),
    "inning":  os.path.join(CT_DIR, "034 勝利卡農_0.mp3"),
}

# 重疊球員正規化：中職六隊若跟中華隊同一人，直接共用中華隊精選版 MP3（同一個 WEM 零重複！）
SHARED_CT_MP3 = {
    "陳傑憲":         os.path.join(TRIM_DIR, "001 陳傑憲_2.mp3"),
    "吉力吉撈・鞏冠": os.path.join(CT_DIR, "002 吉力吉撈_1.mp3"),
    "蔣少宏":         os.path.join(CT_DIR, "004 蔣少宏_1.mp3"),
    "林子偉":         os.path.join(CT_DIR, "006 林子偉_1.mp3"),
    "張育成":         os.path.join(CT_DIR, "007 張育成_1.mp3"),
    "吳念庭":         os.path.join(CT_DIR, "008 吳念庭_1.mp3"),
    "江坤宇":         os.path.join(CT_DIR, "009 江坤宇_1.mp3"),
    "林安可":         os.path.join(CT_DIR, "010 林安可_2.mp3"),
    "陳晨威":         os.path.join(CT_DIR, "011 陳晨威_1.mp3"),
    "張政禹":         os.path.join(CT_DIR, "012 張政禹_1.mp3"),
    "宋晟睿":         os.path.join(CT_DIR, "013 宋晟睿_1.mp3"),
}


def get_cpbl_batters_balanced(max_count: int):
    """直接從乾淨 repack SEN_SCS.CHK (slots 539..717) 讀取中職六隊 pid，六隊平均輪流挑選主力野手"""
    clean_rdi = build_cpbl_mod.RepackRdiIndex()
    _, clean_scs = clean_rdi.read_chk("SEN_SCS.CHK")

    cpbl_ranges = [
        ("樂天桃猿",       539, 568),
        ("富邦悍將",       568, 597),
        ("統一7-ELEVEn獅", 597, 626),
        ("中信兄弟",       626, 655),
        ("味全龍",         655, 684),
        ("台鋼雄鷹",       684, 718),
    ]
    tm_by_name = {t["team_name"]: t for t in cpbl_rosters.TEAMS}
    per_team = {}

    for tname, s_start, s_end in cpbl_ranges:
        tm = tm_by_name[tname]
        p_list = [p for p in tm["players"] if p[4] in ("SP", "RP", "CP")]
        f_list = [p for p in tm["players"] if p[4] not in ("SP", "RP", "CP")]
        fold = os.path.join(MP3_ROOT, tname)
        if not os.path.isdir(fold):
            fold = next((os.path.join(MP3_ROOT, d) for d in os.listdir(MP3_ROOT) if d.startswith(tname[:2])), fold)
        files = set(os.listdir(fold)) if os.path.isdir(fold) else set()

        pi = fi = 0
        batters = []
        for s in range(s_start, s_end):
            rec = clean_scs[32 + s * 524 : 32 + (s + 1) * 524]
            pid = struct.unpack_from("<H", rec, 0x10C)[0]
            orig_vel = (int.from_bytes(rec[0x137:0x13B], "little") >> 7) & 0xFF
            is_p = orig_vel > 90
            if is_p and pi < len(p_list):
                pl = p_list[pi]; pi += 1
            elif (not is_p) and fi < len(f_list):
                pl = f_list[fi]; fi += 1
            elif pi < len(p_list):
                pl = p_list[pi]; pi += 1
            else:
                pl = f_list[fi % len(f_list)]; fi += 1

            if pl[4] in ("SP", "RP", "CP"):
                continue
            pnm = pl[0]
            if pnm in SHARED_CT_MP3 and os.path.exists(SHARED_CT_MP3[pnm]):
                mp3 = SHARED_CT_MP3[pnm]
            else:
                pref = "2" if ("統一" in tname and pnm == "陳傑憲") else "1"
                cand = f"{pnm}_{pref}.mp3"
                if cand not in files:
                    cand = next((f"{pnm}_{k}.mp3" for k in ("1", "2", "3") if f"{pnm}_{k}.mp3" in files), None)
                mp3 = os.path.join(fold, cand) if cand else None
            if mp3:
                batters.append({"team": tname, "name": pnm, "role": pl[4], "pid": pid, "mp3": mp3})
        per_team[tname] = batters

    # 六隊平均輪流挑選，確保每隊 13~14 位先發主力全數入列！
    picked = []
    idx = 0
    while len(picked) < max_count:
        added_any = False
        for tname, _, _ in cpbl_ranges:
            if idx < len(per_team[tname]) and len(picked) < max_count:
                picked.append(per_team[tname][idx])
                added_any = True
        if not added_any:
            break
        idx += 1
    return picked


def main():
    t0 = time.time()
    print("=== [1/4] 組合 15 位內建 WBC 中華台北 + 79 位中職六隊主力 (共用重疊 MP3) ===")
    ct_entries = [
        {"team": "中華台北(WBC)", "name": nm, "role": role, "pid": pid, "mp3": mp3}
        for pid, nm, role, mp3 in WBC_CT_PLAYERS
    ]
    cpbl_entries = get_cpbl_batters_balanced(build_cheers.TABLE_A_CNT - len(ct_entries))
    selected = ct_entries + cpbl_entries
    assert len(selected) == build_cheers.TABLE_A_CNT
    selected.sort(key=lambda x: x["pid"])

    # 收集六隊嗆司曲 + 中華隊嗆司曲
    team_chances = {"中華台北(WBC)": [("CT", p) for p in CT_CHANCES if os.path.exists(p)]}
    all_chance_mp3s = [p for p in CT_CHANCES if os.path.exists(p)]
    for tn, specs in build_cheers.TEAM_CHANCE_SPECS.items():
        lst = []
        for title, num in specs:
            p = build_cheers.find_chance_mp3(tn, title, num)
            if p:
                lst.append((title, p))
                all_chance_mp3s.append(p)
        team_chances[tn] = lst

    uniq_mp3s = list(dict.fromkeys([p["mp3"] for p in selected] + all_chance_mp3s))
    shared_cnt = sum(1 for p in cpbl_entries if p["mp3"] in {c["mp3"] for c in ct_entries})
    print(f"  TABLE_A 總計: {len(selected)} 人 (WBC中華台北 {len(ct_entries)} 人 + 中職六隊 {len(cpbl_entries)} 人)")
    print(f"  中職與中華隊共用同一 WEM 音檔人數: {shared_cnt} 人")
    print(f"  實際需封裝的唯一 MP3 總數: {len(uniq_mp3s)} 首（大部分已命中 wem_cache 快取）")

    print("\n=== [2/4] 轉檔／讀取 WEM 快取 ===")
    wem_by_mp3 = {}
    workers = max(2, min(6, (os.cpu_count() or 4) - 1))
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
        for mp, wem in ex.map(build_cheers.convert_mp3_to_wem, uniq_mp3s):
            wem_by_mp3[mp] = wem
    silent_wem = build_cheers.make_wwise_pcm_wem(b"\x00" * (48000 // 20 * 2), sr=48000, ch=1)

    print("\n=== [3/4] 寫出輕量外掛 Music_Ouen.bnk + Music_Ouen.pck ===")
    with open(os.path.join(build_cheers.SRC_SND, "Music_Ouen.bnk"), "rb") as f:
        bnk = bytearray(f.read())
    events, actions, objs, sound_offs = build_cheers.parse_bnk_hirc(bnk)

    with open("/Volumes/威中Mac/實況野球2026/拆包遊戲/pawapuro2026/exefs/main", "rb") as f:
        orig_main = f.read()
    orig_ta = [struct.unpack_from("<4I", orig_main, build_cheers.TABLE_A_FO + i * 16) for i in range(build_cheers.TABLE_A_CNT)]
    orig_tb = [struct.unpack_from("<I", orig_main, build_cheers.TABLE_B_FO + i * 4)[0] for i in range(build_cheers.TABLE_B_CNT)]

    SILENT_WEM_ID = 900000000
    mp3_to_wid = {mp: 900000001 + i for i, mp in enumerate(uniq_mp3s)}
    sound_new_wid = {}

    for slot_i, pl in enumerate(selected):
        _, e1, e2, e3 = orig_ta[slot_i]
        p_wid = mp3_to_wid[pl["mp3"]]
        c_list = team_chances.get(pl["team"], [])
        c1_wid = mp3_to_wid[c_list[slot_i % len(c_list)][1]] if c_list else p_wid
        c2_wid = mp3_to_wid[c_list[(slot_i + 1) % len(c_list)][1]] if c_list else p_wid
        for eid, target_wid in ((e1, p_wid), (e2, c1_wid), (e3, c2_wid)):
            prims, mutes = build_cheers.get_event_layer_sounds(eid, events, actions, objs)
            for soid in prims:
                sound_new_wid[soid] = target_wid
            for soid in mutes:
                if soid not in sound_new_wid:
                    sound_new_wid[soid] = SILENT_WEM_ID

    for tb_i, eid in enumerate(orig_tb):
        target_wid = mp3_to_wid[all_chance_mp3s[tb_i % len(all_chance_mp3s)]]
        prims, mutes = build_cheers.get_event_layer_sounds(eid, events, actions, objs)
        for soid in prims:
            if soid not in sound_new_wid:
                sound_new_wid[soid] = target_wid
        for soid in mutes:
            if soid not in sound_new_wid:
                sound_new_wid[soid] = SILENT_WEM_ID

    for soid, new_wid in sound_new_wid.items():
        so = sound_offs[soid]
        struct.pack_into("<I", bnk, so + 4, 0x00010001)
        struct.pack_into("<I", bnk, so + 9, new_wid)

    out_snd = os.path.join(OUT_MOD, "romfs", "cdvdroot", "sound")
    out_exefs = os.path.join(OUT_MOD, "exefs")
    os.makedirs(out_snd, exist_ok=True)
    os.makedirs(out_exefs, exist_ok=True)

    with open(os.path.join(out_snd, "Music_Ouen.bnk"), "wb") as f:
        f.write(bnk)

    with open(os.path.join(build_cheers.SRC_SND, "Music_Ouen.pck"), "rb") as f:
        src_pck = f.read()
    hdr_sz, ver, lang_sz, bnk_sz, wem_sz = struct.unpack_from("<5I", src_pck, 4)
    lang_block = src_pck[28 : 28 + lang_sz]
    bnk_block = src_pck[28 + lang_sz : 28 + lang_sz + bnk_sz]
    wem_tbl_off = 28 + lang_sz + bnk_sz
    orig_cnt = struct.unpack_from("<I", src_pck, wem_tbl_off)[0]
    orig_entries = [struct.unpack_from("<5I", src_pck, wem_tbl_off + 4 + i * 20) for i in range(orig_cnt)]

    used_orig = {struct.unpack_from("<I", bnk, so + 9)[0] for soid, so in sound_offs.items() if soid not in sound_new_wid}
    kept_orig = [(wid, lid, src_pck[off_m * mult : off_m * mult + sz]) for wid, mult, sz, off_m, lid in orig_entries if wid in used_orig]
    new_wems = [(SILENT_WEM_ID, 0, silent_wem)] + [(mp3_to_wid[mp], 0, wem_by_mp3[mp]) for mp in uniq_mp3s]
    all_wems = sorted(kept_orig + new_wems, key=lambda x: x[0])

    new_wem_tbl_sz = 4 + len(all_wems) * 20
    new_hdr_sz = 20 + len(lang_block) + len(bnk_block) + new_wem_tbl_sz
    data_start = (8 + new_hdr_sz + 15) & ~15
    pck_hdr = bytearray(src_pck[:28])
    struct.pack_into("<5I", pck_hdr, 4, new_hdr_sz, ver, len(lang_block), len(bnk_block), new_wem_tbl_sz)

    cur_off = data_start
    tbl_bytes = bytearray(struct.pack("<I", len(all_wems)))
    body_chunks = []
    for wid, lid, wdata in all_wems:
        tbl_bytes.extend(struct.pack("<5I", wid, 1, len(wdata), cur_off, lid))
        body_chunks.append(wdata)
        pad = (16 - (len(wdata) % 16)) % 16
        if pad: body_chunks.append(b"\x00" * pad)
        cur_off += len(wdata) + pad

    out_pck = os.path.join(out_snd, "Music_Ouen.pck")
    with open(out_pck, "wb") as f:
        f.write(pck_hdr); f.write(lang_block); f.write(bnk_block); f.write(tbl_bytes)
        if f.tell() < data_start: f.write(b"\x00" * (data_start - f.tell()))
        for ch in body_chunks: f.write(ch)
    print(f"  Wrote {out_pck} ({os.path.getsize(out_pck)/1e6:.1f} MB)")

    print("\n=== [4/4] 寫出輕量外掛 exefs/main（保留全部隊名＋球場名＋新 94 人綁定） ===")
    # 從備份讀取完整的隊名＋球場名 pchtxt（加上剛產出的 94 位新綁定）
    bak_pch = "/Volumes/威中Mac/Switch模擬器相關/備份_應援曲前_20261204/CPBL_6Teams_Mod_meta/exefs/cpbl_teams.pchtxt"
    ro = json.load(open(os.path.join(WORK_DIR, "rodata_jp_all.json"), encoding="utf-8"))
    va_delta = ro["strings"][0]["va"] - ro["strings"][0]["fo"]

    with open(build_cpbl_mod.REPACK_MAIN, "rb") as f:
        mb = bytearray(f.read())

    # 先套用備份裡原本的隊名（6 CPBL + 30 MLB）
    applied = 0
    with open(bak_pch, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("@") or line.startswith("#") or line.startswith("//"):
                continue
            parts = line.split()
            if len(parts) != 2: continue
            va = int(parts[0], 16)
            pb = bytes.fromhex(parts[1])
            # 跳過舊球場 FO（等下用 build_stadiums 正確 VA 套用）
            if va - va_delta > 0x2E00000 and len(pb) <= 45:
                mb[va - va_delta : va - va_delta + len(pb)] = pb
                applied += 1

    # 套用 21 組正確球場名
    import build_stadiums
    for spec in build_stadiums.STADIUM_SPECS:
        for fo, max_len, new_name in spec["main_patches"]:
            b = new_name.encode("utf-8")
            padded = b + b"\x00" * (max_len + 1 - len(b))
            mb[fo : fo + len(padded)] = padded
            applied += 1

    # 套用新 94 位（15 WBC中華台北 + 79 中職六隊）嚴格遞增排序 pid
    for slot_i, pl in enumerate(selected):
        fo = build_cheers.TABLE_A_FO + slot_i * 16
        struct.pack_into("<I", mb, fo, pl["pid"])
        applied += 1

    out_main = os.path.join(out_exefs, "main")
    with open(out_main, "wb") as f:
        f.write(mb)

    by_tm = {}
    for pl in selected:
        by_tm.setdefault(pl["team"], []).append(pl["name"])
    print(f"\nDONE in {time.time() - t0:.1f}s! 輕量外掛 Mod 路徑: {OUT_MOD}")
    for tn, nms in by_tm.items():
        print(f"  {tn:14s}: {len(nms):2d} 人 -> {', '.join(nms)}")


if __name__ == "__main__":
    main()
