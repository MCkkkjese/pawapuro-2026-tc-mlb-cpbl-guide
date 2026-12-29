#!/usr/bin/env python3
"""
expand_table_b.py — 將實況野球 2026-2027 的 TABLE_B 從 17 欄正式擴充為 24 欄 (col 0..23)：
  - col 0..11 : 日職 12 球團（100% 原封不動！）
  - col 12..16: 原廠 5 個非日職欄（保留原樣供 MLB / 其他自創隊使用）
  - col 17    : 中信兄弟 (tid=3026 / idx=249)
  - col 18    : 樂天桃猿 (tid=3034 / idx=246)
  - col 19    : 富邦悍將 (tid=3001 / idx=247)
  - col 20    : 統一7-ELEVEn獅 (tid=3003 / idx=248)
  - col 21    : 味全龍 (tid=3004 / idx=250)
  - col 22    : 台鋼雄鷹 (tid=3012 / idx=251)
  - col 23    : 中華隊 WBC (tid=2082 / enum=41)

三大核心模組：
  1. Wwise HIRC 事件複製器：為 col 17..23 × 8 大情境列（Row 12 開場, Row 3/7 上壘, Row 8 出局,
     Row 15 得分, Row 9 全壘打, Row 16 勝利, Row 13 一/七局間）共 56 組新事件複製完整 HIRC 子樹
     (Event -> PlayAction -> LayerCntr -> Sound_prim + Sound_mute)，保留原始 Stop Actions。
  2. exefs/main 24 欄 TABLE_B_EXT 擴充表：寫入已驗證 0 引用的 .data 空白區 VA=0x5CAF410 (1,632 bytes)，
     並重導全 .text 所有 17 列 PlayOuen_RowX 的 ADRP+ADD 與邊界檢查 (cmp #0x10 -> cmp #0x17)。
  3. 無分支 ARM64 7 隊路由器：寫入已驗證 0 呼叫的死碼區 VA=0x2E68C28 (184 bytes)，
     並於 4 處 fallback_16 (0x2ABABF8, 0x2ABAC68, 0x2AB9E84, 0x2AB9F08) 掛載 BL 0x2E68C28。
"""
import os
import struct
import subprocess
import tempfile

MP3_ROOT = "/Volumes/威中Mac/Switch模擬器相關/應援曲/MP3"
CT_DIR = os.path.join(MP3_ROOT, "中華隊用曲")
TRIM_DIR = os.path.join(CT_DIR, "已剪開頭")

# 經反組譯 exefs/main ARM64 程式碼 100% 實證的 8 大情境列號：
SITUATIONAL_ROWS = {
    12: "opening",  # 0x2AB8BCC (slot 15): 賽前／開場曲
    3:  "hit",      # 0x2ABA00C (slot 0) : 上壘曲 (1B|2B|3B != 7)
    7:  "hit",      # 0x2ABA1A8 (slot 0) : 上壘曲 (1B|2B|3B != 7)
    8:  "out",      # 0x2AB91CC (slot 3) : 出局／三振曲
    15: "score",    # 0x2AB96B0 (slot 1) : 得分曲
    9:  "homerun",  # 0x2AB99BC (slot 2) : 全壘打曲
    16: "victory",  # 0x2AB9CA4 (slot 5/6): 勝利曲 (15 局總分勝方)
    13: "inning",   # 0x2D9CC64          : 第 1 局／第 7 局局間曲
}

# 7 隊完全獨立的 6 大情境曲目表（col 17..23）
TEAM_SITUATIONAL_SONGS = {
    17: {
        "name": "中信兄弟",
        "opening": os.path.join(CT_DIR, "034 勝利卡農_0.mp3"),
        "hit":     os.path.join(CT_DIR, "039 我們兄弟_安打曲_0.mp3"),
        "out":     os.path.join(CT_DIR, "038 兄弟三振出局曲_0.mp3"),
        "score":   os.path.join(TRIM_DIR, "035 兄弟戰歌_1.mp3"),
        "homerun": os.path.join(TRIM_DIR, "035 兄弟戰歌_1.mp3"),
        "victory": os.path.join(CT_DIR, "040 勝利卡農_勝利曲_0.mp3"),
        "inning":  os.path.join(CT_DIR, "034 勝利卡農_0.mp3"),
    },
    18: {
        "name": "樂天桃猿",
        "opening": os.path.join(MP3_ROOT, "樂天桃猿", "嗆司曲", "桃猿男兒_0.mp3"),
        "hit":     os.path.join(MP3_ROOT, "樂天桃猿", "情境曲", "安打曲_0.mp3"),
        "out":     os.path.join(MP3_ROOT, "樂天桃猿", "情境曲", "出局三振曲_0.mp3"),
        "score":   os.path.join(MP3_ROOT, "樂天桃猿", "情境曲", "得分全壘打曲_0.mp3"),
        "homerun": os.path.join(MP3_ROOT, "樂天桃猿", "情境曲", "得分全壘打曲_0.mp3"),
        "victory": os.path.join(MP3_ROOT, "樂天桃猿", "嗆司曲", "做伙勝利_0.mp3"),
        "inning":  os.path.join(MP3_ROOT, "樂天桃猿", "嗆司曲", "桃猿男兒_0.mp3"),
    },
    19: {
        "name": "富邦悍將",
        "opening": os.path.join(MP3_ROOT, "富邦悍將", "嗆司曲", "Go Stronger_0.mp3"),
        "hit":     os.path.join(MP3_ROOT, "富邦悍將", "情境曲", "安打曲_0.mp3"),
        "out":     os.path.join(MP3_ROOT, "富邦悍將", "情境曲", "出局三振曲_0.mp3"),
        "score":   os.path.join(MP3_ROOT, "富邦悍將", "情境曲", "得分全壘打曲_0.mp3"),
        "homerun": os.path.join(MP3_ROOT, "富邦悍將", "情境曲", "得分全壘打曲_0.mp3"),
        "victory": os.path.join(MP3_ROOT, "富邦悍將", "情境曲", "勝利曲_0.mp3"),
        "inning":  os.path.join(MP3_ROOT, "富邦悍將", "嗆司曲", "Go Stronger_0.mp3"),
    },
    20: {
        "name": "統一7-ELEVEn獅",
        "opening": os.path.join(MP3_ROOT, "統一7-ELEVEn獅", "嗆司曲", "獅王點將錄_0.mp3"),
        "hit":     os.path.join(MP3_ROOT, "統一7-ELEVEn獅", "情境曲", "安打曲_0.mp3"),
        "out":     os.path.join(MP3_ROOT, "統一7-ELEVEn獅", "情境曲", "出局三振曲_0.mp3"),
        "score":   os.path.join(MP3_ROOT, "統一7-ELEVEn獅", "情境曲", "得分全壘打曲_0.mp3"),
        "homerun": os.path.join(MP3_ROOT, "統一7-ELEVEn獅", "情境曲", "得分全壘打曲_0.mp3"),
        "victory": os.path.join(MP3_ROOT, "統一7-ELEVEn獅", "嗆司曲", "王者之獅_0.mp3"),
        "inning":  os.path.join(MP3_ROOT, "統一7-ELEVEn獅", "嗆司曲", "獅王點將錄_0.mp3"),
    },
    21: {
        "name": "味全龍",
        "opening": os.path.join(MP3_ROOT, "味全龍", "情境曲", "開場曲_0.mp3"),
        "hit":     os.path.join(MP3_ROOT, "味全龍", "情境曲", "安打曲_0.mp3"),
        "out":     os.path.join(MP3_ROOT, "味全龍", "情境曲", "出局三振曲_0.mp3"),
        "score":   os.path.join(MP3_ROOT, "味全龍", "情境曲", "得分全壘打曲_0.mp3"),
        "homerun": os.path.join(MP3_ROOT, "味全龍", "情境曲", "得分全壘打曲_0.mp3"),
        "victory": os.path.join(MP3_ROOT, "味全龍", "情境曲", "勝利曲_0.mp3"),
        "inning":  os.path.join(MP3_ROOT, "味全龍", "情境曲", "開場曲_0.mp3"),
    },
    22: {
        "name": "台鋼雄鷹",
        "opening": os.path.join(MP3_ROOT, "台鋼雄鷹", "嗆司曲", "蓋世鷹雄_0.mp3"),
        "hit":     os.path.join(MP3_ROOT, "台鋼雄鷹", "情境曲", "安打曲_0.mp3"),
        "out":     os.path.join(MP3_ROOT, "台鋼雄鷹", "情境曲", "出局三振曲_0.mp3"),
        "score":   os.path.join(MP3_ROOT, "台鋼雄鷹", "情境曲", "得分全壘打曲_0.mp3"),
        "homerun": os.path.join(MP3_ROOT, "台鋼雄鷹", "情境曲", "得分全壘打曲_0.mp3"),
        "victory": os.path.join(MP3_ROOT, "台鋼雄鷹", "情境曲", "勝利曲_0.mp3"),
        "inning":  os.path.join(MP3_ROOT, "台鋼雄鷹", "嗆司曲", "蓋世鷹雄_0.mp3"),
    },
    23: {
        "name": "中華隊(WBC)",
        "opening": os.path.join(TRIM_DIR, "041 中職元年主題曲_from12s_0.mp3"),
        "hit":     os.path.join(CT_DIR, "039 我們兄弟_安打曲_0.mp3"),
        "out":     os.path.join(CT_DIR, "038 兄弟三振出局曲_0.mp3"),
        "score":   os.path.join(TRIM_DIR, "035 兄弟戰歌_1.mp3"),
        "homerun": os.path.join(TRIM_DIR, "035 兄弟戰歌_1.mp3"),
        "victory": os.path.join(TRIM_DIR, "022 Team Taiwan_4.mp3"),
        "inning":  os.path.join(TRIM_DIR, "041 中職元年主題曲_from12s_0.mp3"),
    },
}

TABLE_B_ORIG_VA = 0x5CBEF64
TABLE_B_EXT_VA  = 0x5CAF410  # .data 0-ref zero cave (17 * 24 * 4 = 1632 bytes)
TABLE_A_EXT_VA  = 0x5313020  # .data 0-ref zero cave (120 * 16 = 1920 bytes)
TABLE_A_EXT_CNT = 120        # 必須為偶數 (2e67ce4 每次 +2，上限 cmp #0x79 = 121)
ROUTER_CAVE_VA  = 0x2E68C28  # .text 0-caller dead Row 10 function (248 bytes)
NEW_COLS = 24


def all_situational_mp3s() -> list[str]:
    out = []
    for col, cfg in TEAM_SITUATIONAL_SONGS.items():
        for k in ("opening", "hit", "out", "score", "homerun", "victory", "inning"):
            p = cfg[k]
            assert os.path.exists(p), f"Missing situational MP3 for col {col} ({cfg['name']}) {k}: {p}"
            if p not in out:
                out.append(p)
    return out


def _replace_u32_id(buf: bytearray, old_id: int, new_id: int) -> int:
    old_b = struct.pack("<I", old_id)
    new_b = struct.pack("<I", new_id)
    cnt = 0
    pos = 0
    while True:
        idx = buf.find(old_b, pos)
        if idx == -1:
            break
        buf[idx : idx + 4] = new_b
        cnt += 1
        pos = idx + 4
    return cnt


def clone_hirc_events_for_expanded_cols(
    bnk: bytearray,
    orig_tb: list[int],
    events: dict,
    actions: dict,
    objs: dict,
    sound_offs: dict,
    mp3_to_wid: dict[str, int],
    silent_wid: int,
    rows: dict[int, str] | None = None,
) -> dict[tuple[int, int], int]:
    """
    在 Music_Ouen.bnk 的 HIRC 區塊尾端，為 col 17..23 × 指定情境列
    複製完整的 (Sound_prim, Sound_mute, LayerCntr, PlayAction, Event) 物件。
    回傳 {(row, col): new_event_id}。
    """
    active_rows = SITUATIONAL_ROWS if rows is None else rows
    # 定位 HIRC 區塊起點與大小
    pos = 0
    hirc_off = None
    while pos + 8 <= len(bnk):
        tag = bnk[pos : pos + 4]
        csz = struct.unpack_from("<I", bnk, pos + 4)[0]
        if tag == b"HIRC":
            hirc_off = pos
            hirc_sz = csz
            break
        pos += 8 + csz
    assert hirc_off is not None, "HIRC section not found in Music_Ouen.bnk"
    hirc_end = hirc_off + 8 + hirc_sz
    num_objs = struct.unpack_from("<I", bnk, hirc_off + 8)[0]

    # 取得原始 HIRC 物件原始位元組 (不含 5-byte header: type + size)
    raw_obj_bytes = {}
    cur = hirc_off + 12
    for _ in range(num_objs):
        ot = bnk[cur]
        osz = struct.unpack_from("<I", bnk, cur + 1)[0]
        oid = struct.unpack_from("<I", bnk, cur + 5)[0]
        raw_obj_bytes[oid] = (ot, bytes(bnk[cur + 5 : cur + 5 + osz]))
        cur += 5 + osz
    assert cur == hirc_end, f"HIRC parse mismatch: {cur} != {hirc_end}"

    used_ids = set(raw_obj_bytes.keys())
    next_id = 0x70000001

    def alloc_id() -> int:
        nonlocal next_id
        while next_id in used_ids:
            next_id += 1
        used_ids.add(next_id)
        v = next_id
        next_id += 1
        return v

    new_chunks = bytearray()
    added_objs = 0
    new_event_map: dict[tuple[int, int], int] = {}

    for row, func_key in active_rows.items():
        tmpl_eid = orig_tb[row * 17 + 16]
        tmpl_acts = events[tmpl_eid]
        # 找出 play action (type 1027 -> LayerCntr type 9)
        play_aid = None
        layer_oid = None
        for aid in tmpl_acts:
            atype, target = actions.get(aid, (None, None))
            if target in raw_obj_bytes and raw_obj_bytes[target][0] == 9:
                play_aid = aid
                layer_oid = target
                break
        assert play_aid is not None and layer_oid is not None, f"Row {row} template missing LayerCntr"

        # 找出 LayerCntr 底下兩個 CAkSound (layer 0 = prim, layer 1+ = mute)
        import build_cheers
        prims, mutes = build_cheers.get_event_layer_sounds(tmpl_eid, events, actions, objs)
        assert len(prims) >= 1, f"Row {row} template has no primary sound"

        for col in range(17, NEW_COLS):
            target_mp3 = TEAM_SITUATIONAL_SONGS[col][func_key]
            target_wid = mp3_to_wid[target_mp3]

            new_eid = alloc_id()
            new_play_aid = alloc_id()
            new_layer_oid = alloc_id()

            # 1) 複製所有 child CAkSound (prim -> target_wid, mute -> silent_wid)
            sound_id_map = {}
            for soid in prims + mutes:
                new_soid = alloc_id()
                sound_id_map[soid] = new_soid
                s_ot, s_raw = raw_obj_bytes[soid]
                assert s_ot == 2
                sb = bytearray(s_raw)
                struct.pack_into("<I", sb, 0, new_soid)
                struct.pack_into("<I", sb, 4, 0x00010001)  # PCM
                struct.pack_into("<I", sb, 9, target_wid if soid in prims else silent_wid)
                # 若 CAkSound 內有指向父 LayerCntr ID，同步改為 new_layer_oid
                _replace_u32_id(sb, layer_oid, new_layer_oid)
                new_chunks.extend(struct.pack("<BI", 2, len(sb)))
                new_chunks.extend(sb)
                added_objs += 1

            # 2) 複製 LayerCntr (type 9)
            l_ot, l_raw = raw_obj_bytes[layer_oid]
            lb = bytearray(l_raw)
            struct.pack_into("<I", lb, 0, new_layer_oid)
            for old_s, new_s in sound_id_map.items():
                cnt = _replace_u32_id(lb, old_s, new_s)
                assert cnt >= 1, f"Failed to remap child sound {old_s} in LayerCntr {layer_oid}"
            new_chunks.extend(struct.pack("<BI", l_ot, len(lb)))
            new_chunks.extend(lb)
            added_objs += 1

            # 3) 複製 PlayAction (type 3)
            a_ot, a_raw = raw_obj_bytes[play_aid]
            ab = bytearray(a_raw)
            struct.pack_into("<I", ab, 0, new_play_aid)
            cnt = _replace_u32_id(ab, layer_oid, new_layer_oid)
            assert cnt >= 1, f"Failed to remap target {layer_oid} in PlayAction {play_aid}"
            new_chunks.extend(struct.pack("<BI", a_ot, len(ab)))
            new_chunks.extend(ab)
            added_objs += 1

            # 4) 複製 Event (type 4) — 保留原本的 Stop Actions，僅替換 PlayAction！
            e_ot, e_raw = raw_obj_bytes[tmpl_eid]
            eb = bytearray(e_raw)
            struct.pack_into("<I", eb, 0, new_eid)
            cnt = _replace_u32_id(eb, play_aid, new_play_aid)
            assert cnt >= 1, f"Failed to remap play_aid {play_aid} in Event {tmpl_eid}"
            new_chunks.extend(struct.pack("<BI", e_ot, len(eb)))
            new_chunks.extend(eb)
            added_objs += 1

            new_event_map[(row, col)] = new_eid

    # 插回 HIRC 尾端並更新 HIRC 區塊長度與物件總數
    bnk[hirc_end:hirc_end] = new_chunks
    struct.pack_into("<I", bnk, hirc_off + 4, hirc_sz + len(new_chunks))
    struct.pack_into("<I", bnk, hirc_off + 8, num_objs + added_objs)
    print(f"  [HIRC 擴充] 成功複製 {len(new_event_map)} 組獨立事件 (共新增 {added_objs} 個 Wwise 物件, +{len(new_chunks):,d} bytes)！")
    return new_event_map


def _encode_adrp(pc: int, target_va: int, rd: int) -> int:
    imm = ((target_va & ~0xFFF) - (pc & ~0xFFF)) >> 12
    immlo = imm & 3
    immhi = (imm >> 2) & 0x7FFFF
    return 0x90000000 | (immlo << 29) | (immhi << 5) | (rd & 0x1F)


def _encode_add_imm12(rd: int, rn: int, imm12: int) -> int:
    return 0x91000000 | ((imm12 & 0xFFF) << 10) | ((rn & 0x1F) << 5) | (rd & 0x1F)


def _encode_bl(pc: int, target_va: int) -> int:
    diff = (target_va - pc) >> 2
    assert -(1 << 25) <= diff < (1 << 25), f"BL out of range: 0x{pc:X} -> 0x{target_va:X}"
    return 0x94000000 | (diff & 0x3FFFFFF)


def build_arm64_router_bytes() -> bytes:
    """
    無分支葉函式 (Leaf Function)，置於死碼區 VA=0x2E68C28 (184 bytes <= 248 bytes)：
      Input : w0 = MatchState::GetTeamId(side) (> 27)
      Output: w0 = w20 = col (17..23 for CPBL 6 + WBC CT, else 16)
      Clobbers: w8, w9 (caller-saved)
    """
    insns = []
    # mov w8, #16
    insns.append(0x52800008 | (16 << 5))
    routes = [
        (3026, 17), (249, 17),   # 中信兄弟
        (3034, 18), (246, 18),   # 樂天桃猿
        (3001, 19), (247, 19),   # 富邦悍將
        (3003, 20), (248, 20),   # 統一7-ELEVEn獅
        (3004, 21), (250, 21),   # 味全龍
        (3012, 22), (251, 22),   # 台鋼雄鷹
        (2082, 23), (41,  23),   # 中華隊 WBC
    ]
    for val, col in routes:
        assert 0 <= val < 4096
        insns.append(0x7100001F | (val << 10))          # cmp w0, #val
        insns.append(0x52800009 | (col << 5))           # mov w9, #col
        insns.append(0x1A880128)                        # csel w8, w9, w8, eq
    insns.append(0x2A0803E0)                            # mov w0, w8
    insns.append(0x2A0803F4)                            # mov w20, w8
    insns.append(0xD65F03C0)                            # ret
    raw = b"".join(struct.pack("<I", x) for x in insns)
    assert len(raw) <= 248, f"Router too large: {len(raw)} bytes"
    return raw


def generate_exefs_expansion_patches(orig_main: bytes, orig_tb: list[int], new_event_map: dict[tuple[int, int], int]) -> list[tuple[int, bytes, str]]:
    """
    產出全部 (va, patch_bytes, comment) 清單，用於寫入 cpbl_teams.pchtxt：
      1. 24 欄 TABLE_B_EXT (1,632 bytes) 寫入 VA=0x5CAF410
      2. 全 .text 所有 TABLE_B 列參考 (ADRP+ADD) 重導至 TABLE_B_EXT + row*96
      3. 所有 PlayOuen_RowX 邊界檢查 cmp w?, #0x10 -> cmp w?, #0x17
      4. 寫入 ARM64 7 隊路由器至 VA=0x2E68C28
      5. 4 處 fallback_16 掛載 BL 0x2E68C28
    """
    patches: list[tuple[int, bytes, str]] = []

    # 1. 組裝 17 x 24 擴充表 (1,632 bytes)
    ext_tb = bytearray()
    for row in range(17):
        for col in range(17):
            ext_tb.extend(struct.pack("<I", orig_tb[row * 17 + col]))
        for col in range(17, NEW_COLS):
            eid = new_event_map.get((row, col), orig_tb[row * 17 + 16])
            ext_tb.extend(struct.pack("<I", eid))
    assert len(ext_tb) == 17 * NEW_COLS * 4
    # 拆成每列 96 bytes 寫入 pchtxt（整齊易讀）
    for row in range(17):
        row_va = TABLE_B_EXT_VA + row * NEW_COLS * 4
        row_bytes = bytes(ext_tb[row * NEW_COLS * 4 : (row + 1) * NEW_COLS * 4])
        patches.append((row_va, row_bytes, f"TABLE_B_EXT Row {row:02d} (24 cols)"))

    # 2. 掃描全 .text，重導所有 TABLE_B 列參考 (ADRP + ADD)
    t_fo, t_sz = 0x10A, 0x2E83740
    text = orig_main[t_fo : t_fo + t_sz]
    row_orig_addrs = {TABLE_B_ORIG_VA + r * 68: r for r in range(17)}
    redirected = 0
    for i in range(0, len(text), 4):
        ins = struct.unpack_from("<I", text, i)[0]
        if (ins & 0x9F000000) == 0x90000000:
            immlo = (ins >> 29) & 3
            immhi = (ins >> 5) & 0x7FFFF
            imm = (immhi << 2) | immlo
            if imm & (1 << 20):
                imm -= (1 << 21)
            page = (i & ~0xFFF) + (imm << 12)
            if page in (0x5CBE000, 0x5CBF000):
                rd = ins & 0x1F
                for j in range(1, 5):
                    if i + j * 4 >= len(text):
                        break
                    nxt = struct.unpack_from("<I", text, i + j * 4)[0]
                    if (nxt & 0xFFC00000) == 0x91000000:
                        imm12 = (nxt >> 10) & 0xFFF
                        rn = (nxt >> 5) & 0x1F
                        add_rd = nxt & 0x1F
                        if rn == rd and (page + imm12) in row_orig_addrs:
                            r = row_orig_addrs[page + imm12]
                            # 跳過我們拿來當 router 的死碼區 Row 10 (0x2E68C28..0x2E68D20)
                            if ROUTER_CAVE_VA <= i < ROUTER_CAVE_VA + 248:
                                continue
                            new_row_va = TABLE_B_EXT_VA + r * NEW_COLS * 4
                            new_adrp = _encode_adrp(i, new_row_va, rd)
                            new_add = _encode_add_imm12(add_rd, rn, new_row_va & 0xFFF)
                            patches.append((i, struct.pack("<I", new_adrp), f"Redirect Row {r:02d} ADRP -> 0x{new_row_va:X}"))
                            patches.append((i + j * 4, struct.pack("<I", new_add), f"Redirect Row {r:02d} ADD -> 0x{new_row_va:X}"))
                            redirected += 1
    print(f"  [exefs 擴充] 重導 {redirected} 處 TABLE_B ADRP+ADD 參考至 24 欄表 0x{TABLE_B_EXT_VA:X}！")

    # 3. 擴充邊界檢查：cmp w?, #0x10 -> cmp w?, #0x17 (col 0..23)
    cmp_patched = 0
    for pc in list(range(0x2E68300, 0x2E6AA00, 4)) + [0x2AB8C08]:
        if ROUTER_CAVE_VA <= pc < ROUTER_CAVE_VA + 248:
            continue
        ins = struct.unpack_from("<I", text, pc)[0]
        if (ins & 0xFFFFFC1F) == 0x7100401F:  # cmp wN, #0x10
            rn = (ins >> 5) & 0x1F
            new_cmp = 0x7100001F | (0x17 << 10) | (rn << 5)  # cmp wN, #0x17
            patches.append((pc, struct.pack("<I", new_cmp), f"Expand col bound cmp w{rn}, #0x10 -> #0x17"))
            cmp_patched += 1
    print(f"  [exefs 擴充] 放寬 {cmp_patched} 處欄位上限檢查 (17 -> 24 欄)！")

    # 4. 寫入 ARM64 7 隊路由器至死碼區 VA=0x2E68C28
    router_bytes = build_arm64_router_bytes()
    patches.append((ROUTER_CAVE_VA, router_bytes, "ARM64 7-team CPBL+WBC Ouen col router (17..23)"))

    # 5. 於 4 處 fallback_16 掛載 BL 0x2E68C28
    for hook_va, expected_ins in [
        (0x2ABABF8, 0x52800200),
        (0x2ABAC68, 0x52800200),
        (0x2AB9E84, 0x52800214),
        (0x2AB9F08, 0x52800214),
    ]:
        actual = struct.unpack_from("<I", text, hook_va)[0]
        assert actual == expected_ins, f"Hook mismatch at 0x{hook_va:X}: got 0x{actual:08X}, expected 0x{expected_ins:08X}"
        bl_ins = _encode_bl(hook_va, ROUTER_CAVE_VA)
        patches.append((hook_va, struct.pack("<I", bl_ins), f"Hook fallback_16 -> BL 0x{ROUTER_CAVE_VA:X}"))
    print(f"  [exefs 擴充] 已於 4 處掛載 7 隊路由器 BL 0x{ROUTER_CAVE_VA:X} (共 {len(router_bytes)} bytes)！")

    return patches


def clone_hirc_e1_events_for_extra_players(
    bnk: bytearray,
    tmpl_eid: int,
    extra_bat_wids: list[int],
    silent_wid: int,
) -> list[int]:
    """
    為超出原本 94 格的額外球員 (slot 94..114) 複製 E1 個人應援曲事件：
    直接遞迴複製 tmpl_eid (orig_ta[0].E1) 的 PlayAction -> RanSeqCntr -> LayerCntr -> CAkSound 子樹，
    將所有 prim CAkSound 指向該球員的 bat_wid、mute 指向 silent_wid，並將 RanSeqCntr 的 fTransitionTime 歸零！
    回傳 new_e1_ids（長度等於 len(extra_bat_wids)）。
    """
    import build_cheers

    # 重新解析目前 bnk（含先前新增的 56 組情境事件）
    events, actions, objs, sound_offs = build_cheers.parse_bnk_hirc(bnk)

    pos = 0
    hirc_off = None
    while pos + 8 <= len(bnk):
        tag = bnk[pos : pos + 4]
        csz = struct.unpack_from("<I", bnk, pos + 4)[0]
        if tag == b"HIRC":
            hirc_off = pos
            hirc_sz = csz
            break
        pos += 8 + csz
    assert hirc_off is not None
    hirc_end = hirc_off + 8 + hirc_sz
    num_objs = struct.unpack_from("<I", bnk, hirc_off + 8)[0]

    raw_obj_bytes = {}
    cur = hirc_off + 12
    for _ in range(num_objs):
        ot = bnk[cur]
        osz = struct.unpack_from("<I", bnk, cur + 1)[0]
        oid = struct.unpack_from("<I", bnk, cur + 5)[0]
        raw_obj_bytes[oid] = (ot, bytes(bnk[cur + 5 : cur + 5 + osz]))
        cur += 5 + osz
    assert cur == hirc_end

    # 找出 tmpl_eid 的 play_aid (type 1027 -> RanSeqCntr type 5) 及其完整子孫集合
    tmpl_acts = events[tmpl_eid]
    play_aid = None
    root_cntr = None
    for aid in tmpl_acts:
        at, tgt = actions.get(aid, (None, None))
        if tgt in raw_obj_bytes and raw_obj_bytes[tgt][0] in (5, 9):
            play_aid = aid
            root_cntr = tgt
            break
    assert play_aid is not None and root_cntr is not None

    prims, mutes = build_cheers.get_event_layer_sounds(tmpl_eid, events, actions, objs)
    prims_set = set(prims)
    mutes_set = set(mutes)

    # 收集 root_cntr 底下所有中介容器 (RanSeqCntr / LayerCntr) 與 CAkSound
    sub_ids = []
    seen = set()
    def collect(oid):
        if oid in seen or oid not in raw_obj_bytes:
            return
        seen.add(oid)
        ot, raw = raw_obj_bytes[oid]
        if ot == 2:
            sub_ids.append(oid)
            return
        # 找所有在 raw 中出現的其他 HIRC 物件 ID（僅限 layer/ranseq/sound 子節點）
        for child_id in list(prims_set | mutes_set):
            if struct.pack("<I", child_id) in raw:
                collect(child_id)
        for cand_id, (cot, _) in raw_obj_bytes.items():
            if cot in (5, 9) and cand_id != oid and cand_id not in seen:
                if struct.pack("<I", cand_id) in raw:
                    # 確保真的是 child（存在於 objs[oid] 的子樹，而不是父層）
                    if cot == 9 and ot == 5:
                        collect(cand_id)
        sub_ids.append(oid)

    collect(root_cntr)
    assert prims_set.issubset(seen), f"Missed some prims in collect: {prims_set - seen}"

    used_ids = set(raw_obj_bytes.keys())
    next_id = 0x71000001
    def alloc_id():
        nonlocal next_id
        while next_id in used_ids:
            next_id += 1
        used_ids.add(next_id)
        v = next_id
        next_id += 1
        return v

    new_chunks = bytearray()
    added_objs = 0
    new_e1_ids = []

    for bat_wid in extra_bat_wids:
        id_map = {oid: alloc_id() for oid in sub_ids}
        new_play_aid = alloc_id()
        new_eid = alloc_id()

        for oid in sub_ids:
            ot, raw = raw_obj_bytes[oid]
            buf = bytearray(raw)
            struct.pack_into("<I", buf, 0, id_map[oid])
            if ot == 2:
                struct.pack_into("<I", buf, 4, 0x00010001)
                struct.pack_into("<I", buf, 9, bat_wid if oid in prims_set else silent_wid)
            for old_x, new_x in id_map.items():
                if old_x != oid:
                    _replace_u32_id(buf, old_x, new_x)
            new_chunks.extend(struct.pack("<BI", ot, len(buf)))
            new_chunks.extend(buf)
            added_objs += 1

        # PlayAction
        a_ot, a_raw = raw_obj_bytes[play_aid]
        ab = bytearray(a_raw)
        struct.pack_into("<I", ab, 0, new_play_aid)
        _replace_u32_id(ab, root_cntr, id_map[root_cntr])
        new_chunks.extend(struct.pack("<BI", a_ot, len(ab)))
        new_chunks.extend(ab)
        added_objs += 1

        # Event
        e_ot, e_raw = raw_obj_bytes[tmpl_eid]
        eb = bytearray(e_raw)
        struct.pack_into("<I", eb, 0, new_eid)
        _replace_u32_id(eb, play_aid, new_play_aid)
        new_chunks.extend(struct.pack("<BI", e_ot, len(eb)))
        new_chunks.extend(eb)
        added_objs += 1

        new_e1_ids.append(new_eid)

    bnk[hirc_end:hirc_end] = new_chunks
    struct.pack_into("<I", bnk, hirc_off + 4, hirc_sz + len(new_chunks))
    struct.pack_into("<I", bnk, hirc_off + 8, num_objs + added_objs)
    print(f"  [HIRC TABLE_A 擴充] 成功複製 {len(new_e1_ids)} 位額外球員 E1 個人曲事件 (+{added_objs} 物件, +{len(new_chunks):,d} bytes)！")
    return new_e1_ids


def generate_table_a_expansion_patches(ta_rows: list[tuple[int, int, int, int]]) -> list[tuple[int, bytes, str]]:
    """
    將 TABLE_A 從 94 格擴充至 120 格，置於 0 引用 .data 空白區 VA=0x5313020，
    並修補全 .text 僅有的 8 條 TABLE_A 參考指令：
      - 0x2E67CE8/CEC : ADRP/ADD x8, TABLE_A_EXT + 16
      - 0x2E67D10     : cmp x23, #0x5f -> cmp x23, #0x79 (120 + 1)
      - 0x2E67D50/D54 : ADRP/ADD x8, TABLE_A_EXT
      - 0x2E68EF4/EF8 : ADRP/ADD x9, TABLE_A_EXT
      - 0x2E68F04     : cmp x8, #0x5e0 -> cmp x8, #0x780 (120 * 16)
    """
    assert len(ta_rows) <= TABLE_A_EXT_CNT
    patches: list[tuple[int, bytes, str]] = []

    # 補齊至 120 格 (未使用格填 0)
    padded = list(ta_rows) + [(0, 0, 0, 0)] * (TABLE_A_EXT_CNT - len(ta_rows))
    for i, (pid, e1, e2, e3) in enumerate(padded):
        va = TABLE_A_EXT_VA + i * 16
        patches.append((va, struct.pack("<4I", pid, e1, e2, e3), f"TABLE_A_EXT[{i:03d}] pid={pid}"))

    # 8 條 ARM64 程式碼重導與上限放寬指令
    ta_plus16 = TABLE_A_EXT_VA + 16
    patches.append((0x2E67CE8, struct.pack("<I", _encode_adrp(0x2E67CE8, ta_plus16, 8)), f"TABLE_A_EXT+16 ADRP x8 -> 0x{ta_plus16:X}"))
    patches.append((0x2E67CEC, struct.pack("<I", _encode_add_imm12(8, 8, ta_plus16 & 0xFFF)), f"TABLE_A_EXT+16 ADD x8"))
    # cmp x23, #0x79 -> 0xF100001F | (0x79 << 10) | (23 << 5)
    patches.append((0x2E67D10, struct.pack("<I", 0xF100001F | ((TABLE_A_EXT_CNT + 1) << 10) | (23 << 5)), f"TABLE_A_EXT bound cmp x23, #{TABLE_A_EXT_CNT+1}"))
    patches.append((0x2E67D50, struct.pack("<I", _encode_adrp(0x2E67D50, TABLE_A_EXT_VA, 8)), f"TABLE_A_EXT ADRP x8 -> 0x{TABLE_A_EXT_VA:X}"))
    patches.append((0x2E67D54, struct.pack("<I", _encode_add_imm12(8, 8, TABLE_A_EXT_VA & 0xFFF)), f"TABLE_A_EXT ADD x8"))
    patches.append((0x2E68EF4, struct.pack("<I", _encode_adrp(0x2E68EF4, TABLE_A_EXT_VA, 9)), f"TABLE_A_EXT ADRP x9 -> 0x{TABLE_A_EXT_VA:X}"))
    patches.append((0x2E68EF8, struct.pack("<I", _encode_add_imm12(9, 9, TABLE_A_EXT_VA & 0xFFF)), f"TABLE_A_EXT ADD x9"))
    # cmp x8, #0x780 -> 0xF100001F | (0x780 << 10) | (8 << 5)
    patches.append((0x2E68F04, struct.pack("<I", 0xF100001F | ((TABLE_A_EXT_CNT * 16) << 10) | (8 << 5)), f"TABLE_A_EXT bound cmp x8, #0x{TABLE_A_EXT_CNT*16:X}"))
    print(f"  [exefs TABLE_A 擴充] 寫入 120 格 TABLE_A_EXT (含 {len(ta_rows)} 位球員) 至 0x{TABLE_A_EXT_VA:X} + 8 條 ARM64 指令！")
    return patches


def verify_router_disasm():
    """用 xcrun objdump -d 實際反組譯產出的 ARM64 路由器位元組，確保每條指令 100% 合法！"""
    code = build_arm64_router_bytes()
    shstrtab = b"\x00.text\x00.shstrtab\x00"
    ehdr_sz = shdr_sz = 64
    code_off = ehdr_sz
    shstr_off = code_off + len(code)
    shoff = (shstr_off + len(shstrtab) + 7) & ~7
    ehdr = struct.pack(
        "<16sHHIQQQIHHHHHH",
        b"\x7fELF\x02\x01\x01\x00" + b"\x00" * 8,
        2, 183, 1, ROUTER_CAVE_VA, 0, shoff, 0, ehdr_sz, 0, 0, shdr_sz, 3, 2,
    )
    sh1 = struct.pack("<IIQQQQIIQQ", 1, 1, 6, ROUTER_CAVE_VA, code_off, len(code), 0, 0, 4, 0)
    sh2 = struct.pack("<IIQQQQIIQQ", 7, 3, 0, 0, shstr_off, len(shstrtab), 0, 0, 1, 0)
    elf = bytearray(ehdr + code + shstrtab)
    elf.extend(b"\x00" * (shoff - len(elf)))
    elf.extend(b"\x00" * 64 + sh1 + sh2)
    with tempfile.NamedTemporaryFile(suffix=".elf", delete=False) as tf:
        tf.write(elf)
        tmp = tf.name
    try:
        out = subprocess.check_output(["xcrun", "objdump", "-d", tmp], text=True)
        assert "<unknown>" not in out and "udf" not in out, f"Invalid ARM64 insn in router:\n{out}"
        return out
    finally:
        os.remove(tmp)


if __name__ == "__main__":
    mp3s = all_situational_mp3s()
    print(f"Verified {len(mp3s)} unique situational MP3 files across all 7 teams (col 17..23)!")
    print(verify_router_disasm())
