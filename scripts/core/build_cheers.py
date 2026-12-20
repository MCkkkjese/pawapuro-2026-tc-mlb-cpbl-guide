#!/usr/bin/env python3
"""
build_cheers.py — 中職六隊個人應援曲（94 位主力自動綁定）＋ 六隊嗆司曲 MP3 批量轉檔與寫入
- 讀取 CPBL_6Teams_Mod 的 SEN_SCS.CHK 取得中職六隊每位球員的精準唯一 ID (+0x10C pid)
- 透過 ffmpeg 多核心平行處理所有 MP3：自動裁切開頭靜音 + loudnorm (-14 LUFS) + 48kHz 16-bit PCM WEM (0xFFFE)
- 解析 Music_Ouen.bnk 的 Event -> RanSeqCntr -> LayerCntr -> CAkSound 結構：
    * Layer 0 播真實 MP3 PCM WEM，Layer 1+ 指向 0.05s 靜音 WEM（徹底消除重疊回音）
    * 改寫 exefs/main 的 TABLE_A (0x4c42af6, 94 格嚴格遞增排序)：
        - E1 (一般打席) -> 球員個人真實 MP3
        - E2 / E3 (得點圈／嗆司變體) -> 該球員所屬球隊的嗆司曲真實 MP3
    * 將 TABLE_B (289 首通用／球隊嗆司曲) 替換為六隊嗆司曲 + Team Taiwan / Charge / 炸裂
- 輸出 Music_Ouen.bnk / Music_Ouen.pck / Music_Ouen_Brassband.bnk / Music_Ouen_Brassband.pck 至 CPBL_6Teams_Mod
- 同步將 TABLE_A 94 筆綁定追加至 cpbl_teams.pchtxt 並更新 CPBL_6Teams_Mod/exefs/main
"""
import concurrent.futures
import json
import os
import struct
import subprocess
import sys
import time
import zlib

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, WORK_DIR)

import build_cpbl_mod
import cpbl_rosters
import rdblib

SRC_SND = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/repack_romfs/cdvdroot/sound"
MOD_OUT = build_cpbl_mod.MOD_OUT
OUT_SND = os.path.join(MOD_OUT, "romfs", "cdvdroot", "sound")
MP3_ROOT = "/Volumes/威中Mac/Switch模擬器相關/應援曲/MP3"
WEM_CACHE = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/work/wem_cache"

TABLE_A_FO = 0x4C42AF6
TABLE_A_CNT = 94
TABLE_B_FO = 0x5CBE6BE
TABLE_B_CNT = 289

# 任務 3：六隊嗆司曲指定清單（依序，沒寫編號用 _1）
TEAM_CHANCE_SPECS = {
    "樂天桃猿": [
        ("做伙勝利", "1"), ("催落去", "1"), ("為勝利突破", "1"), ("樂天大勝", "1"), ("JUMP", "1"),
        ("突破", "0"), ("猿風加油", "0"), ("全猿猛擊", "0"), ("征服", "0"), ("桃猿男兒", "1"),
    ],
    "富邦悍將": [
        ("藍色風暴", "1"), ("Strive衝鋒曲", "1"), ("Go Stronger", "1"), ("藍色狂潮", "1"),
        ("藍色旋風", "1"), ("悍將強襲", "1"), ("一擊稱霸", "1"), ("強悍出擊", "1"), ("FireUp", "0"),
    ],
    "統一7-ELEVEn獅": [
        ("放手一搏", "1"), ("統一贏戰", "1"), ("登峰造極", "1"), ("制霸天下", "1"),
        ("誰與爭鋒", "2"), ("霸氣稱王", "1"), ("統一尚勇", "1"), ("火力全開", "1"), ("心連心", "0"),
        ("王者之獅", "1"), ("獅王點將錄", "1"),
    ],
    "中信兄弟": [
        ("王者信念", "1"), ("猛象出擊", "3"), ("黃潮降臨", "1"), ("進取勝利", "1"),
        ("Charge", "1"), ("兄弟精神", "1"), ("黃潮來襲", "1"), ("黃潮再起", "1"), ("黃潮無敵", "0"),
        ("兄弟戰歌", "1"), ("勝利卡農", "1"), ("我的兄弟", "1"),
    ],
    "味全龍": [
        ("龍之怒吼", "1"), ("遍地開花", "1"), ("Red不可當", "1"), ("龍焰爆擊", "1"),
        ("龍光乍現", "1"), ("龍霸四方", "1"), ("龍魂不滅", "0"), ("紅色狂潮", "0"), ("龍捲風", "0"),
    ],
    "台鋼雄鷹": [
        ("強棒出擊", "1"), ("乒乒乓乓", "1"), ("天降神兵", "1"), ("蓋世鷹雄", "1"),
        ("氣蓋山河", "1"), ("敢衝敢拼", "1"), ("雄鷹展翅", "0"), ("鷹勇向前", "0"), ("展翅高飛", "0"),
    ],
}

CT_EXTRA_MP3S = [
    os.path.join(MP3_ROOT, "中華隊用曲", "022 Team Taiwan_1.mp3"),
    os.path.join(MP3_ROOT, "中華隊用曲", "016 Charge_1.mp3"),
    os.path.join(MP3_ROOT, "中華隊用曲", "017 炸裂_3.mp3"),
    os.path.join(MP3_ROOT, "中華隊用曲", "001 陳傑憲_2.mp3"),
]


def make_wwise_pcm_wem(pcm_bytes: bytes, sr: int = 48000, ch: int = 1) -> bytes:
    block_align = ch * 2
    avg_bps = sr * block_align
    ch_cfg = 0x00003102 if ch == 2 else 0x00003101
    fmt_body = struct.pack("<HHIIHHHHI", 0xFFFE, ch, sr, avg_bps, block_align, 16, 6, 0, ch_cfg)
    fmt_chunk = b"fmt " + struct.pack("<I", len(fmt_body)) + fmt_body
    data_chunk = b"data" + struct.pack("<I", len(pcm_bytes)) + pcm_bytes
    riff_size = 4 + len(fmt_chunk) + len(data_chunk)
    return b"RIFF" + struct.pack("<I", riff_size) + b"WAVE" + fmt_chunk + data_chunk


def convert_mp3_to_wem(mp3_path: str) -> tuple[str, bytes]:
    os.makedirs(WEM_CACHE, exist_ok=True)
    key = str(abs(hash(mp3_path))) + "_" + os.path.basename(mp3_path) + ".wem"
    cache_p = os.path.join(WEM_CACHE, key)
    if os.path.exists(cache_p) and os.path.getsize(cache_p) > 10000:
        with open(cache_p, "rb") as f:
            return mp3_path, f.read()

    # 自動裁切開頭靜音 + loudnorm 標準化 + 48kHz 16-bit MONO PCM（每首最長 24 秒無縫循環，約 2.3 MB）
    pcm = subprocess.check_output([
        "/opt/homebrew/bin/ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", mp3_path,
        "-af", "silenceremove=start_periods=1:start_duration=0.05:start_threshold=-38dB,loudnorm=I=-14:TP=-1.5:LRA=11",
        "-t", "24",
        "-ar", "48000", "-ac", "1", "-f", "s16le", "pipe:1"
    ])
    # 若裁靜音後過短（< 2 秒），改不裁靜音重轉一次
    if len(pcm) < 48000 * 2 * 2:
        pcm = subprocess.check_output([
            "/opt/homebrew/bin/ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", mp3_path,
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
            "-t", "24",
            "-ar", "48000", "-ac", "1", "-f", "s16le", "pipe:1"
        ])
    wem = make_wwise_pcm_wem(pcm, sr=48000, ch=1)
    with open(cache_p, "wb") as f:
        f.write(wem)
    return mp3_path, wem


def find_chance_mp3(team_folder: str, song_title: str, pref_num: str) -> str | None:
    cdir = os.path.join(MP3_ROOT, team_folder, "嗆司曲")
    if not os.path.isdir(cdir):
        return None
    files = os.listdir(cdir)
    # 1) 優先使用官方原音版 _0.mp3
    official_exact = f"{song_title}_0.mp3"
    if official_exact in files:
        return os.path.join(cdir, official_exact)
    for f in files:
        if f.endswith("_0.mp3") and (song_title.lower() in f.lower()):
            return os.path.join(cdir, f)
    # 2) 次之比對指定編號 <song_title>_<pref_num>.mp3，再模糊比對
    exact = f"{song_title}_{pref_num}.mp3"
    if exact in files:
        return os.path.join(cdir, exact)
    for num in (pref_num, "1", "2", "3"):
        for f in files:
            if f.endswith(f"_{num}.mp3") and (song_title.lower() in f.lower()):
                return os.path.join(cdir, f)
    return None


def get_cpbl_players_with_pids():
    """從 CPBL_6Teams_Mod 的 SEN_SCS.CHK 精準讀取中職六隊 (slots 539..717) 每位球員的唯一 pid (+0x10C)"""
    clean_rdi = build_cpbl_mod.RepackRdiIndex()
    _, clean_scs = clean_rdi.read_chk("SEN_SCS.CHK")

    mod_rdi_path = os.path.join(MOD_OUT, "romfs/cdvdroot/RES00.RDI")
    mod_rdb_path = os.path.join(MOD_OUT, "romfs/cdvdroot/RES10.RDB")
    with open(mod_rdi_path, "rb") as f:
        dec = rdblib.crypt_bytes(f.read(), rdblib.RDI_KEY)
    flag3, fcnt, t2cnt = struct.unpack_from("<I", dec, 12)[0], struct.unpack_from("<I", dec, 16)[0], struct.unpack_from("<I", dec, 36)[0]
    off = 48 + (16 if flag3 == 2 else 8)
    name_offs = struct.unpack_from(f"<{fcnt}I", dec, off)
    entries_off = off + fcnt * 4
    names_base = entries_off + fcnt * 9 + t2cnt * 8
    n2i = {dec[names_base+no:dec.index(b"\x00", names_base+no)].decode("ascii"): i for i, no in enumerate(name_offs)}
    idx = n2i["SEN_SCS.CHK"]
    val, dsz, flg = struct.unpack_from("<IIB", dec, entries_off + idx * 9)
    with open(mod_rdb_path, "rb") as frdb:
        frdb.seek((val - rdblib.RES10_SECTOR_BASE) * 0x200)
        d = rdblib.crypt_bytes(frdb.read(dsz), rdblib.RDI_KEY ^ rdblib.generate_key("SEN_SCS.CHK"))
    mod_scs = zlib.decompress(d[32:32+struct.unpack_from("<I", d, 0x18)[0]])

    # 與 build_cpbl_mod.py 第 746-751 行 100% 一致的六隊 slot 範圍
    cpbl_ranges = [
        ("樂天桃猿",       539, 568),
        ("富邦悍將",       568, 597),
        ("統一7-ELEVEn獅", 597, 626),
        ("中信兄弟",       626, 655),
        ("味全龍",         655, 684),
        ("台鋼雄鷹",       684, 718),
    ]
    tm_by_name = {t["team_name"]: t for t in cpbl_rosters.TEAMS}

    all_players = []
    for tname, s_start, s_end in cpbl_ranges:
        tm = tm_by_name[tname]
        p_list = [p for p in tm["players"] if p[4] in ("SP", "RP", "CP")]
        f_list = [p for p in tm["players"] if p[4] not in ("SP", "RP", "CP")]
        pi = fi = 0
        for s in range(s_start, s_end):
            rec = mod_scs[32 + s * 524 : 32 + (s + 1) * 524]
            pid = struct.unpack_from("<H", rec, 0x10C)[0]
            orig_vel = (int.from_bytes(clean_scs[32 + s * 524 + 0x137 : 32 + s * 524 + 0x13B], "little") >> 7) & 0xFF
            is_p = orig_vel > 90
            if is_p and pi < len(p_list):
                pl = p_list[pi]; pi += 1
            elif (not is_p) and fi < len(f_list):
                pl = f_list[fi]; fi += 1
            elif pi < len(p_list):
                pl = p_list[pi]; pi += 1
            else:
                pl = f_list[fi % len(f_list)]; fi += 1
            all_players.append({
                "team": tname,
                "name": pl[0],
                "role": pl[4],
                "is_pitcher": pl[4] in ("SP", "RP", "CP"),
                "pid": pid,
            })
    return all_players


def parse_bnk_hirc(bnk_bytes: bytes):
    pos = 0
    events, actions, objs = {}, {}, {}
    sound_offsets = {}  # sound_oid -> file_offset_in_bnk_of_plugin_id
    while pos + 8 <= len(bnk_bytes):
        tag = bnk_bytes[pos:pos+4]; sz = struct.unpack_from("<I", bnk_bytes, pos+4)[0]
        if tag == b"HIRC":
            h_start = pos + 8
            cnt = struct.unpack_from("<I", bnk_bytes, h_start)[0]
            hp = h_start + 4
            for _ in range(cnt):
                ot = bnk_bytes[hp]
                osz = struct.unpack_from("<I", bnk_bytes, hp + 1)[0]
                ob = bnk_bytes[hp + 5 : hp + 5 + osz]
                oid = struct.unpack_from("<I", ob, 0)[0]
                objs[oid] = (ot, ob, hp + 5)
                if ot == 4:
                    events[oid] = [struct.unpack_from("<I", ob, 5 + i * 4)[0] for i in range(ob[4])]
                elif ot == 3:
                    actions[oid] = (struct.unpack_from("<H", ob, 4)[0], struct.unpack_from("<I", ob, 6)[0])
                elif ot == 2:
                    sound_offsets[oid] = hp + 5
                hp += 5 + osz
        pos += 8 + sz
    return events, actions, objs, sound_offsets


def get_event_layer_sounds(eid, events, actions, objs):
    """回傳該 Event 底下所有 (primary_sound_oid, [mute_sound_oids])，確保不重疊回音"""
    primaries = []
    mutes = []
    for a in events.get(eid, []):
        at, tgt = actions.get(a, (0, 0))
        if at != 0x0403 or tgt not in objs:
            continue
        ot, ob, _ = objs[tgt]
        # Walk RanSeq(5) -> LayerCntr(9) -> CAkSound(2)
        layer_oids = []
        if ot == 5:
            for j in range(4, len(ob) - 3):
                v = struct.unpack_from("<I", ob, j)[0]
                if v in objs and v != tgt and objs[v][0] == 9:
                    layer_oids.append(v)
        elif ot == 9:
            layer_oids.append(tgt)
        elif ot == 2:
            primaries.append(tgt)

        for loid in dict.fromkeys(layer_oids):
            _, lob, _ = objs[loid]
            lsounds = []
            for j in range(4, len(lob) - 3):
                v = struct.unpack_from("<I", lob, j)[0]
                if v in objs and objs[v][0] == 2:
                    lsounds.append(v)
            lsounds = list(dict.fromkeys(lsounds))
            if lsounds:
                primaries.append(lsounds[0])
                mutes.extend(lsounds[1:])
    return list(dict.fromkeys(primaries)), list(dict.fromkeys(mutes))


def main():
    t0 = time.time()
    print("=== [1/5] 掃描中職六隊球員 pid 與 MP3 對應 ===")
    players = get_cpbl_players_with_pids()

    matched_batters = []
    matched_pitchers = []
    skipped_players = []
    for pl in players:
        tn = pl["team"]
        fold = os.path.join(MP3_ROOT, tn)
        if not os.path.isdir(fold):
            fold = next((os.path.join(MP3_ROOT, d) for d in os.listdir(MP3_ROOT) if d.startswith(tn[:2])), fold)
        files = set(os.listdir(fold)) if os.path.isdir(fold) else set()
        pref = "2" if ("統一" in tn and pl["name"] == "陳傑憲") else "1"
        cand = f"{pl['name']}_{pref}.mp3"
        if cand not in files:
            cand = next((f"{pl['name']}_{k}.mp3" for k in ("1", "2", "3") if f"{pl['name']}_{k}.mp3" in files), None)
        if cand:
            pl["mp3"] = os.path.join(fold, cand)
            (matched_pitchers if pl["is_pitcher"] else matched_batters).append(pl)
        else:
            skipped_players.append(pl)

    # 優先塞滿 TABLE_A 94 格：全數野手優先，有餘額再補有曲的投手，並依 pid 嚴格遞增排序！
    selected = (matched_batters + matched_pitchers)[:TABLE_A_CNT]
    overflow = (matched_batters + matched_pitchers)[TABLE_A_CNT:]
    selected.sort(key=lambda x: x["pid"])
    print(f"  匹配成功: 野手={len(matched_batters)} 位, 投手={len(matched_pitchers)} 位")
    print(f"  綁定進 TABLE_A (上限 {TABLE_A_CNT}): {len(selected)} 位（超額略過 {len(overflow)} 位，無 MP3 跳過 {len(skipped_players)} 位）")

    # 收集六隊嗆司曲
    team_chances = {}
    all_chance_mp3s = []
    for tn, specs in TEAM_CHANCE_SPECS.items():
        lst = []
        for title, num in specs:
            p = find_chance_mp3(tn, title, num)
            if p:
                lst.append((title, p))
                all_chance_mp3s.append(p)
            else:
                print(f"  WARN 找不到嗆司曲: {tn} / {title}_{num}.mp3")
        team_chances[tn] = lst
        print(f"  嗆司曲 {tn:12s}: {len(lst)}/{len(specs)} 首就緒")

    # 收集全部需轉檔的唯一 MP3
    uniq_mp3s = list(dict.fromkeys(
        [p["mp3"] for p in selected]
        + all_chance_mp3s
        + [p for p in CT_EXTRA_MP3S if os.path.exists(p)]
    ))
    print(f"\n=== [2/5] 多核心平行轉檔 {len(uniq_mp3s)} 首 MP3（裁靜音 + loudnorm + 48kHz PCM WEM） ===")
    wem_by_mp3 = {}
    workers = max(2, min(6, (os.cpu_count() or 4) - 1))
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
        for i, (mp, wem) in enumerate(ex.map(convert_mp3_to_wem, uniq_mp3s), 1):
            wem_by_mp3[mp] = wem
            if i % 25 == 0 or i == len(uniq_mp3s):
                print(f"  已轉檔 {i}/{len(uniq_mp3s)} 首 ({time.time()-t0:.1f}s)", flush=True)

    # 0.05s 靜音 PCM WEM（供副音軌消音防回音）
    silent_wem = make_wwise_pcm_wem(b"\x00" * (48000 // 20 * 2), sr=48000, ch=1)

    print("\n=== [3/5] 改寫 Music_Ouen.bnk + 重建 Music_Ouen.pck（全部 94 位個人曲 + 六隊嗆司曲） ===")
    with open(os.path.join(SRC_SND, "Music_Ouen.bnk"), "rb") as f:
        bnk = bytearray(f.read())
    events, actions, objs, sound_offs = parse_bnk_hirc(bnk)

    with open("/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/exefs/main", "rb") as f:
        orig_main = f.read()

    # 讀取原本 TABLE_A 94 組 (E1, E2, E3) 與 TABLE_B 289 組 EID
    orig_ta = [struct.unpack_from("<4I", orig_main, TABLE_A_FO + i * 16) for i in range(TABLE_A_CNT)]
    orig_tb = [struct.unpack_from("<I", orig_main, TABLE_B_FO + i * 4)[0] for i in range(TABLE_B_CNT)]

    # 給每個 unique MP3 一個新的專屬 WEM ID (900000001..)，0.05s 靜音用 900000000
    SILENT_WEM_ID = 900000000
    mp3_to_wid = {mp: 900000001 + i for i, mp in enumerate(uniq_mp3s)}

    # 記錄哪些 CAkSound 要改成哪個 WEM ID（同時把它的 pluginID 改成 0x00010001 PCM！）
    sound_new_wid = {}

    # 1) 綁定 TABLE_A 94 位中職主力球員：E1=個人曲，E2/E3=該隊嗆司曲
    for slot_i, pl in enumerate(selected):
        _, e1, e2, e3 = orig_ta[slot_i]
        p_wid = mp3_to_wid[pl["mp3"]]
        c_list = team_chances.get(pl["team"], [])
        c1_wid = mp3_to_wid[c_list[slot_i % len(c_list)][1]] if c_list else p_wid
        c2_wid = mp3_to_wid[c_list[(slot_i + 1) % len(c_list)][1]] if c_list else p_wid

        for eid, target_wid in ((e1, p_wid), (e2, c1_wid), (e3, c2_wid)):
            prims, mutes = get_event_layer_sounds(eid, events, actions, objs)
            for soid in prims:
                sound_new_wid[soid] = target_wid
            for soid in mutes:
                if soid not in sound_new_wid:
                    sound_new_wid[soid] = SILENT_WEM_ID

    # 2) 綁定 TABLE_B 289 組通用／球隊嗆司曲（輪流填入六隊全部嗆司曲 + 中華隊曲）
    pool_tb = all_chance_mp3s + [p for p in CT_EXTRA_MP3S if os.path.exists(p)]
    for tb_i, eid in enumerate(orig_tb):
        target_wid = mp3_to_wid[pool_tb[tb_i % len(pool_tb)]]
        prims, mutes = get_event_layer_sounds(eid, events, actions, objs)
        for soid in prims:
            if soid not in sound_new_wid:
                sound_new_wid[soid] = target_wid
        for soid in mutes:
            if soid not in sound_new_wid:
                sound_new_wid[soid] = SILENT_WEM_ID

    # 3) 將所有被修改的 CAkSound 寫入 Music_Ouen.bnk（pluginID = 0x00010001 PCM, src_id = new_wid）
    for soid, new_wid in sound_new_wid.items():
        so = sound_offs[soid]
        struct.pack_into("<I", bnk, so + 4, 0x00010001)  # PCM!
        struct.pack_into("<I", bnk, so + 9, new_wid)     # New WEM ID!
    print(f"  Music_Ouen.bnk: 已改寫 {len(sound_new_wid)} 個 CAkSound 為 PCM 並綁定專屬 WEM ID")

    os.makedirs(OUT_SND, exist_ok=True)
    with open(os.path.join(OUT_SND, "Music_Ouen.bnk"), "wb") as f:
        f.write(bnk)

    # 4) 重建 Music_Ouen.pck：保留原 1,613 首（供未改到的日職曲目）＋ 追加我們的 ~140 首新 PCM WEM！
    with open(os.path.join(SRC_SND, "Music_Ouen.pck"), "rb") as f:
        src_pck = f.read()
    hdr_sz, ver, lang_sz, bnk_sz, wem_sz = struct.unpack_from("<5I", src_pck, 4)
    lang_block = src_pck[28 : 28 + lang_sz]
    bnk_block = src_pck[28 + lang_sz : 28 + lang_sz + bnk_sz]
    wem_tbl_off = 28 + lang_sz + bnk_sz
    orig_cnt = struct.unpack_from("<I", src_pck, wem_tbl_off)[0]
    orig_entries = [struct.unpack_from("<5I", src_pck, wem_tbl_off + 4 + i * 20) for i in range(orig_cnt)]

    # 僅保留仍被 Music_Ouen.bnk 未改音軌使用的原版 WEM，節省大量空間！
    used_orig_wids = set()
    for soid, so in sound_offs.items():
        if soid not in sound_new_wid:
            used_orig_wids.add(struct.unpack_from("<I", bnk, so + 9)[0])

    kept_orig = []
    for wid, mult, sz, off_m, lid in orig_entries:
        if wid in used_orig_wids:
            kept_orig.append((wid, lid, src_pck[off_m * mult : off_m * mult + sz]))

    new_wems = [(SILENT_WEM_ID, 0, silent_wem)] + [(mp3_to_wid[mp], 0, wem_by_mp3[mp]) for mp in uniq_mp3s]
    all_wems = sorted(kept_orig + new_wems, key=lambda x: x[0])

    new_wem_tbl_sz = 4 + len(all_wems) * 20
    new_hdr_sz = 20 + len(lang_block) + len(bnk_block) + new_wem_tbl_sz
    data_start = (8 + new_hdr_sz + 15) & ~15

    # 組裝新 AKPK
    pck_out = bytearray()
    pck_out.extend(b"AKPK")
    pck_out.extend(struct.pack("<6I", new_hdr_sz, ver, len(lang_block), len(bnk_block), new_wem_tbl_sz, 0)[:24])
    # 修正標準 28-byte AKPK 檔頭（magic + hdr_sz + ver + lang_sz + bnk_sz + wem_sz + ext_sz? 直接複製原檔前 28 bytes 改欄位最準）
    pck_hdr = bytearray(src_pck[:28])
    struct.pack_into("<5I", pck_hdr, 4, new_hdr_sz, ver, len(lang_block), len(bnk_block), new_wem_tbl_sz)

    cur_off = data_start
    tbl_bytes = bytearray(struct.pack("<I", len(all_wems)))
    body_chunks = []
    for wid, lid, wdata in all_wems:
        tbl_bytes.extend(struct.pack("<5I", wid, 1, len(wdata), cur_off, lid))
        body_chunks.append(wdata)
        pad = (16 - (len(wdata) % 16)) % 16
        if pad:
            body_chunks.append(b"\x00" * pad)
        cur_off += len(wdata) + pad

    out_pck_path = os.path.join(OUT_SND, "Music_Ouen.pck")
    with open(out_pck_path, "wb") as f:
        f.write(pck_hdr)
        f.write(lang_block)
        f.write(bnk_block)
        f.write(tbl_bytes)
        if f.tell() < data_start:
            f.write(b"\x00" * (data_start - f.tell()))
        for ch in body_chunks:
            f.write(ch)
    print(f"  Wrote {out_pck_path}: {os.path.getsize(out_pck_path)/1e6:.1f} MB ({len(kept_orig)} kept NPB + {len(new_wems)} CPBL PCM WEMs)")

    # 清除舊的 Brassband 測試檔（讓吹奏樂維持原版乾淨）
    for bb in ("Music_Ouen_Brassband.bnk", "Music_Ouen_Brassband.pck"):
        bp = os.path.join(OUT_SND, bb)
        if os.path.exists(bp):
            os.remove(bp)

    print("\n=== [4/5] 寫入 TABLE_A 94 位中職主力綁定至 cpbl_teams.pchtxt 與 exefs/main ===")
    ro = json.load(open(os.path.join(WORK_DIR, "rodata_jp_all.json"), encoding="utf-8"))
    va_delta = ro["strings"][0]["va"] - ro["strings"][0]["fo"]

    pch_path = os.path.join(MOD_OUT, "exefs", "cpbl_teams.pchtxt")
    with open(pch_path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()
    clean = []
    skip = False
    for ln in lines:
        if ln.strip() == "// === CPBL_CHEERS_START ===":
            skip = True; continue
        if ln.strip() == "// === CPBL_CHEERS_END ===":
            skip = False; continue
        if not skip:
            clean.append(ln)

    add = ["// === CPBL_CHEERS_START ==="]
    for slot_i, pl in enumerate(selected):
        fo = TABLE_A_FO + slot_i * 16
        va = fo + va_delta
        add.append(f"// [{slot_i:02d}] {pl['team']} {pl['name']} (pid={pl['pid']})")
        add.append(f"{va:08X} {struct.pack('<I', pl['pid']).hex().upper()}")
    add.append("// === CPBL_CHEERS_END ===")

    with open(pch_path, "w", encoding="utf-8") as f:
        f.write("\n".join(clean + add) + "\n")

    # 同步套用全部 pchtxt（球隊名 + 21球場名 + 94球員應援綁定）到 CPBL_6Teams_Mod/exefs/main
    with open(build_cpbl_mod.REPACK_MAIN, "rb") as f:
        mb = bytearray(f.read())
    applied = 0
    with open(pch_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("@") or line.startswith("#") or line.startswith("//"):
                continue
            parts = line.split()
            if len(parts) != 2:
                continue
            va = int(parts[0], 16)
            pb = bytes.fromhex(parts[1])
            mb[va - va_delta : va - va_delta + len(pb)] = pb
            applied += 1
    with open(os.path.join(MOD_OUT, "exefs", "main"), "wb") as f:
        f.write(mb)
    print(f"  Updated cpbl_teams.pchtxt & exefs/main ({applied} total patches applied!)")

    print("\n=== [5/5] 輸出完整清單報告 ===")
    report = {
        "bound_count": len(selected),
        "bound_by_team": {},
        "overflow": [(p["team"], p["name"], p["role"]) for p in overflow],
        "skipped_no_mp3": [(p["team"], p["name"], p["role"]) for p in skipped_players],
        "chances": {tn: [t for t, _ in lst] for tn, lst in team_chances.items()},
    }
    for p in selected:
        report["bound_by_team"].setdefault(p["team"], []).append(f"{p['name']}({p['role']})")
    rep_path = os.path.join(WORK_DIR, "cheers_report.json")
    with open(rep_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    for tn, lst in report["bound_by_team"].items():
        print(f"  {tn:12s}: 綁定 {len(lst):2d} 位主力打者 -> {', '.join(lst[:6])}...")
    print(f"\nALL CHEERS DONE in {time.time() - t0:.1f}s! Report: {rep_path}")


if __name__ == "__main__":
    main()
