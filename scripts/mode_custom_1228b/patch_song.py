# 開場曲／情境曲欄位（54 欄 TABLE_B_54 @ 0x5A56000）：
#   - Col 0..11  : 日職 12 隊原廠（100% 原封不動）
#   - Col 12..15 : 原廠保留欄（100% 原封不動）
#   - Col 16     : MLB 通用臨場音效 Fallback（0x72xxxxxx）
#   - Col 17..23 : 中職 6 隊＋中華隊（100% 原封不動，修 Bug A/B/C）
#   - Col 24..34 : MLB Group 1 (0xfb..0x105: LAD, NYY, BOS, HOU, SD, NYM, PHI, ATL, BAL, CHC, TEX)
#   - Col 35..49 : MLB Group 2 (0x112..0x120: SEA, TOR, CLE, MIL, ARI, MIN, KC, DET, SF, TB, CIN, STL, PIT, LAA, MIA)
#   - Col 50..53 : MLB Group 3 (0x121..0x124: WSH, OAK, COL, CHW)
import json
import struct
from asm import asm

BASE_BIN = "/Volumes/威中Mac/實況野球2026/libs/模式自訂/基底/main.patched.bin.before-1227b"
EVENTS_JSON = "/Volumes/威中Mac/實況野球2026/工作區/mlb_audio_stage/mlb30_events.json"

TABLE_B_OLD_VA = 0x5CAF410
TABLE_B_54_VA = 0x5A56000  # .data 8KB 全零空位 (0x5A56000..0x5A58000)，單一 4KB 頁內 (3,672 B)
TABLE_A_OLD_VA = 0x5313020
TABLE_A_150_VA = 0x5A57000  # .data 空位 (0x5A57000..0x5A57960, 150*16 = 2,400 B)，前 116 格原樣保留中職/中華隊 + 30 格 MLB 球星
NEW_COLS = 54
ROW_STRIDE = NEW_COLS * 4  # 216 = 0xD8

# 全 .text 32 處指向 TABLE_B_EXT (0x5CAF410 + row*0x60) 的 (adrp_va, adrp_rd, add_va, add_rd, row)
ADRP_ADD_SITES = [
    (0x2AB7E74, 8,  0x2AB7E78, 8,  5),
    (0x2E683FC, 8,  0x2E68400, 8,  6),
    (0x2E684A0, 8,  0x2E684A4, 8,  13),
    (0x2E68548, 20, 0x2E6854C, 20, 13),
    (0x2E68840, 22, 0x2E68844, 22, 13),
    (0x2E68A64, 8,  0x2E68A68, 8,  14),
    (0x2E68B0C, 8,  0x2E68B10, 8,  11),
    (0x2E68B9C, 8,  0x2E68BA0, 8,  11),
    (0x2E68E04, 8,  0x2E68E08, 8,  6),
    (0x2E68F70, 8,  0x2E68F74, 8,  6),
    (0x2E69084, 8,  0x2E69088, 8,  4),
    (0x2E69234, 8,  0x2E69238, 8,  5),
    (0x2E6941C, 8,  0x2E69420, 8,  8),
    (0x2E69690, 21, 0x2E69694, 21, 8),
    (0x2E69698, 22, 0x2E6969C, 22, 3),
    (0x2E696A4, 25, 0x2E696A8, 25, 7),
    (0x2E697D8, 8,  0x2E697DC, 8,  9),
    (0x2E69834, 8,  0x2E69838, 8,  15),
    (0x2E69890, 21, 0x2E69894, 21, 8),
    (0x2E69898, 22, 0x2E6989C, 22, 3),
    (0x2E698A4, 25, 0x2E698A8, 25, 7),
    (0x2E699D8, 8,  0x2E699DC, 8,  9),
    (0x2E69A34, 8,  0x2E69A38, 8,  15),
    (0x2E69B94, 8,  0x2E69B98, 8,  15),
    (0x2E69D44, 8,  0x2E69D48, 8,  3),
    (0x2E69EF4, 8,  0x2E69EF8, 8,  7),
    (0x2E6A0A4, 8,  0x2E6A0A8, 8,  0),
    (0x2E6A254, 8,  0x2E6A258, 8,  1),
    (0x2E6A3FC, 8,  0x2E6A400, 8,  2),
    (0x2E6A5A4, 8,  0x2E6A5A8, 8,  16),
    (0x2E6A74C, 8,  0x2E6A750, 8,  12),
    (0x2E6A8F4, 8,  0x2E6A8F8, 8,  9),
]

# 全音訊區 20 處欄位上限檢查 cmp wN, #0x17 -> cmp wN, #0x35 (53)
CMP_UPPER_SITES = [
    (0x2AB8C08, 0),
    (0x2E683D4, 1),
    (0x2E68528, 1),
    (0x2E6881C, 1),
    (0x2E68AE4, 1),
    (0x2E68C10, 1),
    (0x2E68D34, 1),
    (0x2E68F48, 19),
    (0x2E68FB4, 1),
    (0x2E69164, 1),
    (0x2E69314, 1),
    (0x2E69AC4, 1),
    (0x2E69C74, 1),
    (0x2E69E24, 1),
    (0x2E69FD4, 1),
    (0x2E6A184, 1),
    (0x2E6A334, 1),
    (0x2E6A4D4, 1),
    (0x2E6A684, 1),
    (0x2E6A824, 1),
]


def _enc_adrp(pc: int, target_va: int, rd: int) -> bytes:
    imm = ((target_va & ~0xFFF) - (pc & ~0xFFF)) >> 12
    w = 0x90000000 | ((imm & 3) << 29) | (((imm >> 2) & 0x7FFFF) << 5) | (rd & 0x1F)
    return struct.pack("<I", w)


def _enc_add_imm12(rd: int, rn: int, imm12: int) -> bytes:
    assert 0 <= imm12 < 0x1000
    w = 0x91000000 | (imm12 << 10) | ((rn & 0x1F) << 5) | (rd & 0x1F)
    return struct.pack("<I", w)


def _build_table_b_54() -> bytes:
    with open(BASE_BIN, "rb") as f:
        f.seek(TABLE_B_OLD_VA)
        old_tb = f.read(17 * 24 * 4)
    ev_data = json.load(open(EVENTS_JSON, "r", encoding="utf-8"))
    col16_map = {int(k): v for k, v in ev_data["col16"].items()}
    teams_map = {int(k): {int(r): e for r, e in v["events"].items()} for k, v in ev_data["teams"].items()}

    out = bytearray()
    for row in range(17):
        orig_row = list(struct.unpack_from("<24I", old_tb, row * 24 * 4))
        orig_c16 = orig_row[16]
        # Col 0..15 & Col 17..23 100% 保留原值；Col 16 套用 MLB 通用 fallback
        orig_row[16] = col16_map.get(row, orig_c16)
        row_54 = orig_row + [orig_c16] * 30
        for col in range(24, 54):
            row_54[col] = teams_map[col].get(row, orig_c16)
        out.extend(struct.pack("<54I", *row_54))
    assert len(out) == 17 * NEW_COLS * 4 == 3672
    return bytes(out)


def _build_table_a_150() -> bytes:
    """150 格 TABLE_A_EXT @ 0x5A57000 (2,400 B)：前 116 格中職/中華隊 100% 原封不動 + 30 格 MLB 頭號球星"""
    with open(BASE_BIN, "rb") as f:
        f.seek(TABLE_A_OLD_VA)
        old_ta = f.read(120 * 16)
    entries = []
    for i in range(120):
        rec = struct.unpack_from("<4I", old_ta, i * 16)
        if rec[0] != 0:
            entries.append(rec)
    assert len(entries) == 116, f"Expected 116 CPBL/CT TABLE_A entries, got {len(entries)}"

    ev_data = json.load(open(EVENTS_JSON, "r", encoding="utf-8"))
    for st in ev_data.get("stars", []):
        eid = st["event_id"]
        entries.append((st["pid"], eid, eid, eid))
    assert len(entries) <= 150
    while len(entries) < 150:
        entries.append((0, 0, 0, 0))
    out = b"".join(struct.pack("<4I", *e) for e in entries)
    assert len(out) == 150 * 16 == 2400
    return out


def _build_router() -> bytes:
    """
    無分支葉函式 @ 0x2E68C28 (188 bytes, 0x2E68C28..0x2E68CE4，零 inline data、零 x18)：
      - CPBL 6 隊 (舊 ID 0xbd2..0xbc4 與新 ID 0xf5..0xfa) -> Col 17..22
      - 中華隊 WBC (0x822) -> Col 23（41 已關掉，改落回 16）
      - MLB Group 1 (0xfb..0x105) -> Col 24..34 (w0 - 0xfb + 24)
      - 其餘 -> Col 16
    """
    lines = ["mov w8, #0x10"]
    routes = [
        (0xBD2, 17), (0xF8, 17),  # 中信兄弟
        (0xBDA, 18), (0xF5, 18),  # 樂天桃猿
        (0xBB9, 19), (0xF6, 19),  # 富邦悍將
        (0xBBB, 20), (0xF7, 20),  # 統一獅
        (0xBBC, 21), (0xF9, 21),  # 味全龍
        (0xBC4, 22), (0xFA, 22),  # 台鋼雄鷹
        (0x822, 23),              # 中華隊 WBC
    ]
    for tid, col in routes:
        lines.append(f"cmp w0, #{tid:#x}")
        lines.append(f"mov w9, #{col}")
        lines.append("csel w8, w9, w8, eq")
    # MLB Group 1: 0xfb..0x105 (11 隊) -> Col 24..34
    lines.extend([
        "sub w9, w0, #0xfb",
        "cmp w9, #11",
        "add w9, w9, #24",
        "csel w8, w9, w8, lo",
        "mov w0, w8",
        "mov w20, w8",
        "ret",
    ])
    code = asm(0x2E68C28, "\n".join(lines))
    assert len(code) == 188 and 0x2E68C28 + len(code) == 0x2E68CE4
    return code


def patches():
    tramp_va = 0x2E68CE4
    tramp = asm(tramp_va, "bl 0x2e68c28\nb 0x2d9c324\nnop\nnop\nnop\nnop\nnop\nnop")
    assert len(tramp) == 32 and tramp_va + len(tramp) == 0x2E68D04

    P = [
        # 1. 寫入 54 欄 TABLE_B_54 @ 0x5A56000 (3,672 B)
        (TABLE_B_54_VA, _build_table_b_54()),
        # 2. MLB Group 2 (0x112..0x120, 15 隊) -> Col 35..49
        (0x4BFA640, struct.pack("<15i", *range(35, 50))),
        # 3. MLB Group 3 (0x121..0x124: WSH/OAK/COL/CHW) -> Col 50..53
        (0x2D9C1F8, asm(0x2D9C1F8, "cmp w8, #4")),
        (0x2D9C200, asm(0x2D9C200, "add w0, w8, #50")),
        # 4. 新無分支路由器 @ 0x2E68C28 + 純指令 trampoline @ 0x2E68CE4
        (0x2E68C28, _build_router()),
        (tramp_va, tramp),
        (0x2D9C320, asm(0x2D9C320, f"b {tramp_va:#x}")),
        # 5. 修 Bug C：哨兵值 0x11 -> 0xff（避免與中信兄弟 Col 17 撞號）
        (0x2ABB150, asm(0x2ABB150, "mov w0, #0xff")),
        (0x2D9C2F4, asm(0x2D9C2F4, "mov w0, #0xff")),
        (0x2ABABC4, asm(0x2ABABC4, "cmp w0, #0xff")),
        (0x2ABAC34, asm(0x2ABAC34, "cmp w0, #0xff")),
        (0x2AB9E00, asm(0x2AB9E00, "cmp w0, #0xff")),
        (0x2AB9E48, asm(0x2AB9E48, "cmp w0, #0xff")),
    ]

    # 6. 重導全 .text 32 處 ADRP+ADD 到 TABLE_B_54 (0x5A56000 + row*0xD8)
    for adrp_va, adrp_rd, add_va, add_rd, row in ADRP_ADD_SITES:
        row_va = TABLE_B_54_VA + row * ROW_STRIDE
        P.append((adrp_va, _enc_adrp(adrp_va, row_va, adrp_rd)))
        P.append((add_va, _enc_add_imm12(add_rd, adrp_rd, row_va & 0xFFF)))

    # 7. 放寬全音訊區 20 處上限檢查 cmp wN, #0x17 -> cmp wN, #0x35 (53)
    for cmp_va, rn in CMP_UPPER_SITES:
        P.append((cmp_va, asm(cmp_va, f"cmp w{rn}, #0x35")))

    # 8. 擴充 TABLE_A_EXT 至 150 格 @ 0x5A57000（前 116 格中職/中華隊原樣保留 + 30 格 MLB 頭號球星）
    P.extend([
        (TABLE_A_150_VA, _build_table_a_150()),
        (0x2E67CE8, _enc_adrp(0x2E67CE8, TABLE_A_150_VA, 8)),
        (0x2E67CEC, _enc_add_imm12(8, 8, 0x10)),
        (0x2E67D10, asm(0x2E67D10, "cmp x23, #0x97")),  # 150 + 1 = 151 (0x97)
        (0x2E67D50, _enc_adrp(0x2E67D50, TABLE_A_150_VA, 8)),
        (0x2E67D54, _enc_add_imm12(8, 8, 0x0)),
        (0x2E68EF4, _enc_adrp(0x2E68EF4, TABLE_A_150_VA, 9)),
        (0x2E68EF8, _enc_add_imm12(9, 9, 0x0)),
        (0x2E68F04, asm(0x2E68F04, "cmp x8, #0x960")),  # 150 * 16 = 0x960
    ])

    return P


if __name__ == "__main__":
    print(len(patches()), "patches")
