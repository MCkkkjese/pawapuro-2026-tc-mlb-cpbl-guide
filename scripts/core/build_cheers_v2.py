#!/usr/bin/env python3
"""
build_cheers_v2.py — 徹底修復靜音 Bug 的最終應援曲引擎：
  1. 100% 比照實測確定發聲格式：48 kHz 16-bit 立體聲 PCM (ch=2, fmt=0xFFFE, dwChannelConfig=0x00003102)
  2. 嚴格保留原版 Music_Ouen.bnk 的所有 src_id 與 Music_Ouen.pck 的 1,613 筆原始 WEM ID 表（不自創新 ID！）
     - Music_Ouen.bnk：全部 3,370 個 CAkSound 統一將 ulPluginID 從 0x00040001 改為 0x00010001 (PCM)
     - Music_Ouen.pck：保留原 1,613 筆原始 WEM ID，各自將 (mult=1, size, offset) 指向共享立體聲 PCM 資料區段
       * TABLE_A (94人: 15 內建 WBC 中華台北 + 79 中職六隊先發主力)：E1 Layer 0 -> 個人真實 MP3；E2/E3 Layer 0 -> 該隊嗆司曲
       * TABLE_B (289 通用／嗆司曲)：Layer 0 -> 六隊 47 首嗆司曲 + 中華隊 12 首嗆司曲
       * Layer 1+ 副音軌 -> 0.05s 合法立體聲靜音 PCM (0x00003102) 徹底防回音
  3. 同步執行二進位完整性驗證，確保 1,613/1,613 條 WEM 全部為合法立體聲 0x00003102 PCM！
"""
import concurrent.futures
import json
import os
import re
import struct
import subprocess
import sys
import time
import zlib

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, WORK_DIR)

import build_cheers
import build_cheers_mod_ct
import build_cpbl_mod
import build_mlb_module
import cpbl_rosters
import expand_table_b

MOD_OUT = build_cpbl_mod.MOD_OUT
SRC_SND = build_cheers.SRC_SND
OUT_SND = os.path.join(MOD_OUT, "romfs", "cdvdroot", "sound")
WEM_CACHE = os.path.join(WORK_DIR, "wem_cache_stereo_60s")
ORIG_TB_CACHE = os.path.join(WORK_DIR, "wem_cache_orig_tb_loud")


def convert_orig_wem_stereo(args: tuple[int, bytes]) -> tuple[int, bytes]:
    """用 vgmstream-cli + ffmpeg 將 Konami 原廠 WEM 還原為 48kHz 16-bit STEREO PCM (0x00003102)，並拉齊音量至 -11 LUFS。"""
    wid, raw_bytes = args
    os.makedirs(ORIG_TB_CACHE, exist_ok=True)
    cp = os.path.join(ORIG_TB_CACHE, f"{wid}.wem")
    if os.path.exists(cp) and os.path.getsize(cp) > 1000:
        with open(cp, "rb") as f:
            return wid, f.read()
    tmp_in = os.path.join(ORIG_TB_CACHE, f"_tmp_{wid}.wem")
    tmp_wav = os.path.join(ORIG_TB_CACHE, f"_tmp_{wid}.wav")
    try:
        with open(tmp_in, "wb") as f:
            f.write(raw_bytes)
        subprocess.run(
            ["vgmstream-cli", "-i", "-o", tmp_wav, tmp_in],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
        )
        r = subprocess.run(
            ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", tmp_wav,
             "-af", "loudnorm=I=-11:TP=-1.0:LRA=7",
             "-ac", "2", "-ar", "48000", "-f", "s16le", "-"],
            stdout=subprocess.PIPE, check=True,
        )
        wem = make_stereo_pcm_wem(r.stdout, sr=48000)
        with open(cp, "wb") as f:
            f.write(wem)
        return wid, wem
    finally:
        for p in (tmp_in, tmp_wav):
            if os.path.exists(p):
                os.remove(p)


def make_stereo_pcm_wem(pcm_bytes: bytes, sr: int = 48000) -> bytes:
    """100% 比照實測有聲版本：48kHz 16-bit STEREO (ch=2, dwChannelConfig=0x00003102)"""
    ch = 2
    block_align = ch * 2
    avg_bps = sr * block_align
    fmt_body = struct.pack("<HHIIHHHHI", 0xFFFE, ch, sr, avg_bps, block_align, 16, 6, 0, 0x00003102)
    fmt_chunk = b"fmt " + struct.pack("<I", len(fmt_body)) + fmt_body
    data_chunk = b"data" + struct.pack("<I", len(pcm_bytes)) + pcm_bytes
    riff_size = 4 + len(fmt_chunk) + len(data_chunk)
    return b"RIFF" + struct.pack("<I", riff_size) + b"WAVE" + fmt_chunk + data_chunk


def prefer_official_mp3(mp3_path: str) -> str:
    """若有官方版 _0.mp3 存在，一律優先改用官方版；但使用者手動剪輯的「已剪開頭」版本絕對保留原檔！"""
    if not mp3_path or "已剪開頭" in mp3_path:
        return mp3_path
    cand0 = re.sub(r"_[1-9]\.mp3$", "_0.mp3", mp3_path)
    if cand0 != mp3_path and os.path.exists(cand0):
        return cand0
    return mp3_path


def convert_mp3_stereo(mp3_path: str) -> tuple[str, bytes]:
    os.makedirs(WEM_CACHE, exist_ok=True)
    key = f"{zlib.crc32(mp3_path.encode('utf-8')) & 0xFFFFFFFF:08x}_{os.path.basename(mp3_path)}.wem"
    cp = os.path.join(WEM_CACHE, key)
    if os.path.exists(cp) and os.path.getsize(cp) > 10000:
        with open(cp, "rb") as f:
            return mp3_path, f.read()

    # 音量提升至 -8.5 LUFS (TP=-0.5dB)，長度上限拉長至 60 秒（完整播完標準應援曲，長循環版安全截斷於 60 秒 + 結尾 0.3s 淡出）！
    pcm = subprocess.check_output([
        "/opt/homebrew/bin/ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-t", "65", "-i", mp3_path,
        "-af", "silenceremove=start_periods=1:start_duration=0.05:start_threshold=-38dB,loudnorm=I=-8.5:TP=-0.5:LRA=7,afade=t=out:st=59.6:d=0.4",
        "-t", "60",
        "-ar", "48000", "-ac", "2", "-f", "s16le", "pipe:1"
    ])
    if len(pcm) < 48000 * 4 * 2:
        pcm = subprocess.check_output([
            "/opt/homebrew/bin/ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-t", "65", "-i", mp3_path,
            "-af", "loudnorm=I=-8.5:TP=-0.5:LRA=7,afade=t=out:st=59.6:d=0.4",
            "-t", "60",
            "-ar", "48000", "-ac", "2", "-f", "s16le", "pipe:1"
        ])
    wem = make_stereo_pcm_wem(pcm, sr=48000)
    with open(cp, "wb") as f:
        f.write(wem)
    return mp3_path, wem


def get_cpbl_batters_position_matched(max_count: int):
    """與新版 build_cpbl_mod.py (assign_players_by_position) 100% 同步取得中職六隊每位球員的精準 pid"""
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
        fold = os.path.join(build_cheers.MP3_ROOT, tname)
        if not os.path.isdir(fold):
            fold = next((os.path.join(build_cheers.MP3_ROOT, d) for d in os.listdir(build_cheers.MP3_ROOT) if d.startswith(tname[:2])), fold)
        files = set(os.listdir(fold)) if os.path.isdir(fold) else set()

        batters = []
        slot_list = list(range(s_start, s_end))
        for s, pl, orig_pc in build_mlb_module.assign_players_by_position(slot_list, clean_scs, tm["players"], lambda p: p[4], 0x20, 524):
            if pl[4] in ("SP", "RP", "CP"):
                continue
            pid = struct.unpack_from("<H", clean_scs, 0x20 + s * 524 + 0x10C)[0]
            pnm = pl[0]
            if pnm in build_cheers_mod_ct.SHARED_CT_MP3 and os.path.exists(build_cheers_mod_ct.SHARED_CT_MP3[pnm]):
                mp3 = prefer_official_mp3(build_cheers_mod_ct.SHARED_CT_MP3[pnm])
            else:
                # 一律優先使用官方版 _0.mp3，其次才用指定預設編號與 _1/_2/_3
                pref = "2" if ("統一" in tname and pnm == "陳傑憲") else "1"
                cand = next((f"{pnm}_{k}.mp3" for k in ("0", pref, "1", "2", "3") if f"{pnm}_{k}.mp3" in files), None)
                mp3 = os.path.join(fold, cand) if cand else None
            if mp3:
                batters.append({"team": tname, "name": pnm, "role": pl[4], "pid": pid, "mp3": mp3})
        per_team[tname] = batters

    picked = []
    idx = 0
    while len(picked) < max_count:
        added = False
        for tname, _, _ in cpbl_ranges:
            if idx < len(per_team[tname]) and len(picked) < max_count:
                picked.append(per_team[tname][idx])
                added = True
        if not added:
            break
        idx += 1
    return picked


def main():
    t0 = time.time()
    print("=== [1/4] 準備 15 位 WBC 中華台北 + 中職六隊全部 100 位野手（共 115 人，TABLE_A 擴充至 120 格！） ===")
    ct_entries = [
        {"team": "中華台北(WBC)", "name": nm, "role": role, "pid": pid, "mp3": prefer_official_mp3(mp3)}
        for pid, nm, role, mp3 in build_cheers_mod_ct.WBC_CT_PLAYERS
    ]
    cpbl_entries = get_cpbl_batters_position_matched(expand_table_b.TABLE_A_EXT_CNT - len(ct_entries))
    selected = ct_entries + cpbl_entries
    assert len(selected) <= expand_table_b.TABLE_A_EXT_CNT
    selected.sort(key=lambda x: x["pid"])

    ct_chances_resolved = [prefer_official_mp3(p) for p in build_cheers_mod_ct.CT_CHANCES if os.path.exists(prefer_official_mp3(p))]
    team_chances = {"中華台北(WBC)": [("CT", p) for p in ct_chances_resolved]}
    all_chance_mp3s = list(ct_chances_resolved)
    # 清除混進嗆司曲的開場曲／全壘打曲／隊歌（含兄弟戰歌已移至全壘打曲、兄弟勝利卡農移至勝利曲）！
    SKIP_CHANCE_TITLES = {"勝利卡農", "我的兄弟", "兄弟戰歌", "獅王點將錄", "王者之獅", "桃猿男兒"}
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

    # 不再把《台灣尚勇》(=統一尚勇旋律) 或任何中職曲目塞進 TABLE_B / fallback！
    # TABLE_B[51..288] 一律還原 Konami 原廠 165 首通用／客隊／投球局應援曲，徹底杜絕任何統一獅旋律亂入別隊！
    func_mp3s = [p for p in build_cheers_mod_ct.CT_FUNC_SONGS.values() if os.path.exists(p)]
    ext_sit_mp3s = expand_table_b.all_situational_mp3s()
    uniq_mp3s = list(dict.fromkeys([p["mp3"] for p in selected] + all_chance_mp3s + func_mp3s + ext_sit_mp3s))
    official_cnt = sum(1 for m in uniq_mp3s if m.endswith("_0.mp3"))
    print(f"  TABLE_A: {len(selected)} 人 (WBC中華台北 {len(ct_entries)} + 中職六隊 {len(cpbl_entries)})")
    print(f"  唯一立體聲 MP3 總數: {len(uniq_mp3s)} 首（官方原音版 _0.mp3: {official_cnt} 首，一般版補齊: {len(uniq_mp3s) - official_cnt} 首）")

    print("\n=== [2/4] 多核心轉檔 48kHz 16-bit STEREO PCM (0x00003102) ===")
    wem_by_mp3 = {}
    workers = max(2, min(6, (os.cpu_count() or 4) - 1))
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
        for i, (mp, wem) in enumerate(ex.map(convert_mp3_stereo, uniq_mp3s), 1):
            wem_by_mp3[mp] = wem
            if i % 30 == 0 or i == len(uniq_mp3s):
                print(f"  已轉檔 {i}/{len(uniq_mp3s)} 首 ({time.time()-t0:.1f}s)", flush=True)

    # 0.05s 合法立體聲靜音 PCM (ch=2, 0x00003102)
    silent_wem = make_stereo_pcm_wem(b"\x00" * (48000 // 20 * 4), sr=48000)

    print("\n=== [3/4] 全數 1,613 WEM 統一 48kHz 立體聲 PCM：TABLE_A 各隊隔離＋TABLE_B 全民通用不混用！ ===")
    with open(os.path.join(SRC_SND, "Music_Ouen.bnk"), "rb") as f:
        bnk = bytearray(f.read())
    events, actions, objs, sound_offs = build_cheers.parse_bnk_hirc(bnk)

    # 全部 3,370 個 CAkSound 統一翻轉 ulPluginID -> 0x00010001 (PCM)，確保開場／嗆司／出局／球員 100% 響亮發聲！
    sound_orig_wid = {}
    for soid, so in sound_offs.items():
        sound_orig_wid[soid] = struct.unpack_from("<I", bnk, so + 9)[0]
        if struct.unpack_from("<I", bnk, so + 4)[0] == 0x00040001:
            struct.pack_into("<I", bnk, so + 4, 0x00010001)

    with open("/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/exefs/main", "rb") as f:
        orig_main = f.read()
    orig_ta = [struct.unpack_from("<4I", orig_main, build_cheers.TABLE_A_FO + i * 16) for i in range(build_cheers.TABLE_A_CNT)]
    orig_tb = [struct.unpack_from("<I", orig_main, build_cheers.TABLE_B_FO + i * 4)[0] for i in range(build_cheers.TABLE_B_CNT)]

    # 1) 收集 TABLE_B 的全部 WEM，從「純 TABLE_A 專屬 WEM 池 (ta_only_wids)」中配發：
    #    - 1 個 SILENT_WID (僅供 Layer 1+ 副音軌防回音 & TB[0..50] 背景疊音靜音)
    #    - 每位球員 1 個唯一 bat_wid (E1/E3 全部主音軌都指向它 -> 100% 發聲絕不靜音!)
    #    - 每位球員 1 個唯一 chance_wid (E2 全部主音軌都指向它 -> 100% 播所屬球隊專屬嗆司曲絕不靜音!)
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
    assert len(ta_pool) >= 1 + len(selected) * 2, f"Not enough TA-only WEM IDs: {len(ta_pool)}"
    SILENT_WID = ta_pool[0]
    wid_to_mp3 = {SILENT_WID: "SILENT"}

    # 消除全部 CAkRanSeqCntr 的 1500.0 ms 交錯重疊淡入淡出（fTransitionTime -> 0.0 ms），杜絕循環或客隊打席雙軌重疊回音！
    cf_zeroed = 0
    for oid, (ot, ob, bnk_off) in objs.items():
        if ot == 5 and len(ob) >= 82:
            ft = struct.unpack_from("<f", bnk, bnk_off + 78)[0]
            if 100.0 <= ft <= 10000.0:
                struct.pack_into("<f", bnk, bnk_off + 78, 0.0)
                cf_zeroed += 1
    print(f"  已歸零 {cf_zeroed} 個 CAkRanSeqCntr 交錯重疊時間 (1500ms -> 0ms)！")

    # 2) TABLE_A 94 人（多槽位真輪播！）：
    #    - E1 (一般打席) -> 唯一 bat_wid (個人官方應援曲)
    #    - E3 (一般得點圈嗆司, 4..7 子槽位) & E2 (超級得點圈嗆司, 3 子槽位) ->
    #      每個子槽位各自指向該隊嗆司池內「不同」的嗆司曲 WEM，讓中華隊 9 首嗆司曲與各隊嗆司曲真正輪流播放！
    all_chance_uniq = list(dict.fromkeys([mp for lst in team_chances.values() for _, mp in lst]))
    pool_cursor = 1
    bat_wids = {}
    for slot_i, pl in enumerate(selected):
        bat_wids[slot_i] = ta_pool[pool_cursor]
        wid_to_mp3[ta_pool[pool_cursor]] = pl["mp3"]
        pool_cursor += 1
    chance_mp3_to_wid = {}
    for mp in all_chance_uniq:
        chance_mp3_to_wid[mp] = ta_pool[pool_cursor]
        wid_to_mp3[ta_pool[pool_cursor]] = mp
        pool_cursor += 1
    func_key_to_wid = {}
    for fk, mp in build_cheers_mod_ct.CT_FUNC_SONGS.items():
        if os.path.exists(mp):
            func_key_to_wid[fk] = ta_pool[pool_cursor]
            wid_to_mp3[ta_pool[pool_cursor]] = mp
            pool_cursor += 1
    ext_sit_mp3_to_wid = {}
    for mp in ext_sit_mp3s:
        ext_sit_mp3_to_wid[mp] = ta_pool[pool_cursor]
        wid_to_mp3[ta_pool[pool_cursor]] = mp
        pool_cursor += 1
    assert pool_cursor <= len(ta_pool), f"ta_pool overflow: {pool_cursor} > {len(ta_pool)}"

    e1_ok = e2_ok = 0
    team_e2_e3 = {}
    base_slots = min(len(selected), build_cheers.TABLE_A_CNT)
    for slot_i in range(base_slots):
        pl = selected[slot_i]
        bat_wid = bat_wids[slot_i]
        c_list = [mp for _, mp in team_chances.get(pl["team"], [])] or [pl["mp3"]]

        _, e1, e2, e3 = orig_ta[slot_i]
        team_e2_e3.setdefault(pl["team"], (e2, e3))
        s_e1 = s_e2 = False
        # E1: 個人應援曲
        prims, mutes = build_cheers.get_event_layer_sounds(e1, events, actions, objs)
        for soid in prims:
            struct.pack_into("<I", bnk, sound_offs[soid] + 9, bat_wid)
            s_e1 = True
        for soid in mutes:
            struct.pack_into("<I", bnk, sound_offs[soid] + 9, SILENT_WID)
        # E3 (一般得點圈) & E2 (超級得點圈): 每個子槽位輪流指派不同嗆司曲！
        for base_off, eid in ((0, e3), (4, e2)):
            prims, mutes = build_cheers.get_event_layer_sounds(eid, events, actions, objs)
            for k, soid in enumerate(prims):
                c_mp = c_list[(slot_i + base_off + k) % len(c_list)]
                c_wid = chance_mp3_to_wid.get(c_mp, bat_wid)
                struct.pack_into("<I", bnk, sound_offs[soid] + 9, c_wid)
                s_e2 = True
            for soid in mutes:
                struct.pack_into("<I", bnk, sound_offs[soid] + 9, SILENT_WID)
        if s_e1: e1_ok += 1
        if s_e2: e2_ok += 1

    # 3) TABLE_B 289 組 (17 rows x 17 cols) — 經反組譯 exefs/main ARM64 程式碼 100% 實證對應：
    #    - TB[0..50] (Rows 0..2): 3 秒背景鼓聲 -> 全部靜音，根除客隊第 1 打席雙重應援曲！
    #    - 非日職欄位 (col 12..16) 的 6 大情境功能曲 + 局間曲：
    #        * Row 12 (0x2AB8BCC, slot 15): 賽前／開場曲 -> 勝利卡農
    #        * Row 3  (0x2ABA00C, slot 0) : 上壘曲 (1B|2B|3B != 7) -> 我們兄弟
    #        * Row 7  (0x2ABA1A8, slot 0) : 上壘曲 (1B|2B|3B != 7) -> 我們兄弟
    #        * Row 8  (0x2AB91CC, slot 3) : 出局／三振曲 -> 兄弟三振出局曲
    #        * Row 15 (0x2AB96B0, slot 1) : 得分曲 -> 兄弟戰歌
    #        * Row 9  (0x2AB99BC, slot 2) : 全壘打曲 -> 兄弟戰歌
    #        * Row 16 (0x2AB9CA4, slot 5/6): 勝利曲 (15局總分勝方) -> 勝利卡農
    #        * Row 13 (0x2D9CC64)         : 第1局/第7局局間曲 -> 勝利卡農
    #    - 其餘 (日職 12 隊 col 0..11 全部 + MLB/客隊打擊 Rows 4..6, 14) -> 還原 Konami 原廠應援曲 (-11 LUFS)，絕不混播！
    ROW_FUNC_MAP = {
        12: "opening",
        3:  "hit",
        7:  "hit",
        8:  "out",
        15: "score",
        9:  "homerun",
        16: "victory",
        13: "inning",
    }
    bg_drum_wids = {99490150, 934926788, 1064795635, 477272665, 876786335}
    orig_tb_wids_needed = set()
    for tb_i, eid in enumerate(orig_tb):
        row, col = divmod(tb_i, 17)
        prims, mutes = build_cheers.get_event_layer_sounds(eid, events, actions, objs)
        if tb_i <= 50:
            for soid in prims + mutes:
                struct.pack_into("<I", bnk, sound_offs[soid] + 9, SILENT_WID)
        elif col >= 12 and row in ROW_FUNC_MAP and ROW_FUNC_MAP[row] in func_key_to_wid:
            fwid = func_key_to_wid[ROW_FUNC_MAP[row]]
            for soid in prims:
                struct.pack_into("<I", bnk, sound_offs[soid] + 9, fwid)
            for soid in mutes:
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

    # 同步還原那 3 個 OTHER 事件的原廠 WEM（若有），絕不使用中職曲目當 fallback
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

    print(f"  TABLE_A 驗證: E1個人曲={e1_ok}/94, E2專屬嗆司曲={e2_ok}/94；TB[0..50] 背景疊音已靜音；還原原廠通用／客隊應援曲 {len(orig_tb_wids_needed)} 首！")

    # 3.5) 24 欄 TABLE_B 擴充 + 120 格 TABLE_A 擴充：
    new_event_map = expand_table_b.clone_hirc_events_for_expanded_cols(
        bnk, orig_tb, events, actions, objs, sound_offs, ext_sit_mp3_to_wid, SILENT_WID
    )
    extra_bat_wids = [bat_wids[i] for i in range(base_slots, len(selected))]
    extra_e1_ids = expand_table_b.clone_hirc_e1_events_for_extra_players(
        bnk, orig_ta[0][1], extra_bat_wids, SILENT_WID
    ) if extra_bat_wids else []

    # 組裝完整 115 人 TABLE_A_EXT 列 (pid, e1, e2, e3)
    ta_ext_rows = []
    for slot_i in range(base_slots):
        _, e1, e2, e3 = orig_ta[slot_i]
        ta_ext_rows.append((selected[slot_i]["pid"], e1, e2, e3))
    for k, slot_i in enumerate(range(base_slots, len(selected))):
        pl = selected[slot_i]
        e2, e3 = team_e2_e3.get(pl["team"], (orig_ta[0][2], orig_ta[0][3]))
        ta_ext_rows.append((pl["pid"], extra_e1_ids[k], e2, e3))

    v_events, v_actions, v_objs, v_sounds = build_cheers.parse_bnk_hirc(bnk)
    for (r, c), new_eid in new_event_map.items():
        assert new_eid in v_events, f"Cloned event {new_eid} missing after re-parse!"
        vp, _ = build_cheers.get_event_layer_sounds(new_eid, v_events, v_actions, v_objs)
        assert len(vp) >= 1, f"Cloned event {new_eid} (row {r}, col {c}) has no primary sound!"
    for new_e1 in extra_e1_ids:
        assert new_e1 in v_events, f"Cloned extra E1 {new_e1} missing after re-parse!"
        vp, _ = build_cheers.get_event_layer_sounds(new_e1, v_events, v_actions, v_objs)
        assert len(vp) >= 1, f"Cloned extra E1 {new_e1} has no primary sound!"
    print(f"  [HIRC 驗證] 重解析通過！56/56 組情境事件 + {len(extra_e1_ids)}/{len(extra_e1_ids)} 位擴充球員個人曲全部有效！")

    # 寫出 Music_Ouen.bnk
    os.makedirs(OUT_SND, exist_ok=True)
    with open(os.path.join(OUT_SND, "Music_Ouen.bnk"), "wb") as f:
        f.write(bnk)

    # 重建 Music_Ouen.pck：100% 保留原 1,613 筆 WEM ID 表，全數指向 48kHz 立體聲 0x00003102 PCM！
    src_pck_path = os.path.join(SRC_SND, "Music_Ouen.pck")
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
        for wid, wb in ex.map(convert_orig_wem_stereo, orig_raw_wems):
            wem_by_mp3[f"ORIG_{wid}"] = wb
    print(f"  已還原原廠 TB[51..288] 立體聲 PCM: {len(orig_raw_wems)} 首 ({time.time()-t0:.1f}s)")

    header_end = 8 + hdr_sz
    data_start = (header_end + 15) & ~15

    out_hdr = bytearray(raw_hdr[:header_end])
    if len(out_hdr) < data_start:
        out_hdr.extend(b"\x00" * (data_start - len(out_hdr)))

    used_mp3s = list(dict.fromkeys([v for v in wid_to_mp3.values() if v != "SILENT"]))
    mp3_loc = {}
    cur_off = data_start
    data_blobs = []

    mp3_loc["SILENT"] = (cur_off, len(silent_wem))
    data_blobs.append(silent_wem)
    pad = (16 - (len(silent_wem) % 16)) % 16
    if pad: data_blobs.append(b"\x00" * pad)
    cur_off += len(silent_wem) + pad

    for mp in used_mp3s:
        wb = wem_by_mp3[mp]
        mp3_loc[mp] = (cur_off, len(wb))
        data_blobs.append(wb)
        pad = (16 - (len(wb) % 16)) % 16
        if pad: data_blobs.append(b"\x00" * pad)
        cur_off += len(wb) + pad

    fallback_mp = "SILENT"
    for i in range(wem_cnt):
        ent_off = wem_tbl_off + 4 + i * 20
        wid, mult, sz, off_m, lid = struct.unpack_from("<5I", out_hdr, ent_off)
        target = wid_to_mp3.get(wid, fallback_mp)
        t_off, t_sz = mp3_loc[target]
        struct.pack_into("<5I", out_hdr, ent_off, wid, 1, t_sz, t_off, lid)

    out_pck = os.path.join(OUT_SND, "Music_Ouen.pck")
    with open(out_pck, "wb") as f:
        f.write(out_hdr)
        for b in data_blobs:
            f.write(b)

    # === 強制二進位驗證：1,613/1,613 條 WEM 全為合法 48kHz STEREO 0x00003102 PCM ===
    with open(out_pck, "rb") as f:
        for i in range(wem_cnt):
            ent_off = wem_tbl_off + 4 + i * 20
            wid, mult, sz, off_m, lid = struct.unpack_from("<5I", out_hdr, ent_off)
            f.seek(off_m * mult)
            wh = f.read(44)
            assert wh[:4] == b"RIFF" and wh[8:12] == b"WAVE" and wh[12:16] == b"fmt ", f"Bad RIFF at entry {i}"
            ft, ch, sr = struct.unpack_from("<HHI", wh, 20)
            ch_cfg = struct.unpack_from("<I", wh, 40)[0]
            assert (ft, ch, sr, ch_cfg) == (0xFFFE, 2, 48000, 0x00003102), f"Bad PCM WEM at entry {i}: {(hex(ft), ch, sr, hex(ch_cfg))}"
    print(f"  VERIFIED 1,613/1,613 WEMs in {out_pck} ({os.path.getsize(out_pck)/1e6:.1f} MB) -> ALL 48kHz STEREO 0x00003102 PCM!")

    print("\n=== [4/4] 寫入 94 人 TABLE_A 綁定至 cpbl_teams.pchtxt（不含任何球場改名！） ===")
    ro = json.load(open(os.path.join(WORK_DIR, "rodata_jp_all.json"), encoding="utf-8"))
    va_delta = ro["strings"][0]["va"] - ro["strings"][0]["fo"]
    pch_path = os.path.join(MOD_OUT, "exefs", "cpbl_teams.pchtxt")
    with open(pch_path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    # 移除舊的 STADIUM_NAMES 與 CPBL_CHEERS 區塊（確保 0 組球場改名！）
    clean = []
    skip = False
    for ln in lines:
        s = ln.strip()
        if s in ("// === STADIUM_NAMES_START ===", "// === CPBL_CHEERS_START ==="):
            skip = True; continue
        if s in ("// === STADIUM_NAMES_END ===", "// === CPBL_CHEERS_END ==="):
            skip = False; continue
        if not skip:
            clean.append(ln)

    add = ["// === CPBL_CHEERS_START ==="]
    # 寫入 120 格 TABLE_A_EXT（全部 115 位球員：15 中華隊 + 100 中職六隊全員！）+ 8 條 ARM64 重導指令
    ta_patches = expand_table_b.generate_table_a_expansion_patches(ta_ext_rows)
    for p_va, p_bytes, p_cmt in ta_patches:
        add.append(f"// {p_cmt}")
        add.append(f"{p_va:08X} {p_bytes.hex().upper()}")
    # 寫入 24 欄 TABLE_B_EXT 擴充表 + 17 列重導 + 邊界放寬 + ARM64 7 隊路由器！
    exp_patches = expand_table_b.generate_exefs_expansion_patches(orig_main, orig_tb, new_event_map)
    for p_va, p_bytes, p_cmt in exp_patches:
        add.append(f"// {p_cmt}")
        add.append(f"{p_va:08X} {p_bytes.hex().upper()}")
    add.append("// === CPBL_CHEERS_END ===")

    with open(pch_path, "w", encoding="utf-8") as f:
        f.write("\n".join(clean + add) + "\n")
    print(f"  Updated {pch_path} with 94 stereo cheer bindings (0 stadium renames)!")
    print(f"\nSTAGE 4 COMPLETE in {time.time() - t0:.1f}s!")


if __name__ == "__main__":
    main()
