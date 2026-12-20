#!/usr/bin/env python3
"""
Extract ALL remaining player names from:
  1) All 13 non-empty SEN_*.CHK files in RDB (excluding the 30 Chinese Taipei WBC records already translated)
  2) All player names in exefs/main that were previously skipped
Deduplicates into clean 400-entry chunks for parallel AI translation:
  - English/Western names (katakana) -> Original English spelling (e.g. スペンサー -> Spencer)
  - Japanese / Korean / Taiwanese / Asian names -> Traditional Chinese (e.g. キム・ヘソン -> 金慧成, 徳 -> 德)
"""
import json
import os
import re
import sys

WORK_DIR = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/work"
sys.path.insert(0, WORK_DIR)
import build_full_nsp
import rdblib

SEN_FILES = [
    "SEN_CH.CHK", "SEN_CHAS.CHK", "SEN_DRFT.CHK", "SEN_EKN.CHK",
    "SEN_FRGN.CHK", "SEN_JPN.CHK", "SEN_KAN.CHK", "SEN_MAIN.CHK",
    "SEN_OB.CHK", "SEN_OBAS.CHK", "SEN_SCS.CHK", "SEN_SUB.CHK", "SEN_WBC.CHK",
]

# Also record exact byte offsets for each SEN_*.CHK so we can patch safely in-place (84-byte fields)
def main():
    rdi = rdblib.RdiIndex()
    wbc_tw = json.load(open(os.path.join(WORK_DIR, "wbc_taiwan_roster.json"), encoding="utf-8"))
    wbc_tw_offs = set()
    for rec_off, _, _, _ in wbc_tw:
        wbc_tw_offs.add(rec_off + 0x20)
        wbc_tw_offs.add(rec_off + 0x74)
        wbc_tw_offs.add(rec_off + 0xC8)

    sen_map = {}  # fn -> list of {off, jp, maxb}
    unique_names = {}  # jp -> min_len

    for fn in SEN_FILES:
        _, body = rdi.read_chk(fn)
        items = []
        for m in re.finditer(rb"(?<=\x00)([^\x00]{1,84})(?=\x00)", body):
            off = m.start(1)
            if fn == "SEN_WBC.CHK" and off in wbc_tw_offs:
                continue  # Already patched to Chinese Taipei TC!
            seg = m.group(1)
            if not any(b >= 0x80 for b in seg):
                continue
            try:
                s = seg.decode("utf-8")
            except UnicodeDecodeError:
                continue
            if all((0x20 <= ord(c) <= 0x7E) or (0x3000 <= ord(c) <= 0x30FF) or (0x4E00 <= ord(c) <= 0x9FFF) or (0xFF00 <= ord(c) <= 0xFFEF) for c in s):
                # Each SEN_* field is fixed 84 bytes (83 usable + NUL)
                items.append({"off": off, "jp": s, "maxb": 83})
                if s not in unique_names:
                    unique_names[s] = 83
        if items:
            sen_map[fn] = items

    with open(os.path.join(WORK_DIR, "sen_names_map.json"), "w", encoding="utf-8") as f:
        json.dump(sen_map, f, ensure_ascii=False)

    # Also collect player names from exefs/main that were skipped before
    all_trans = build_full_nsp.load_all_translations()
    ro = json.load(open(os.path.join(WORK_DIR, "rodata_jp_all.json"), encoding="utf-8"))
    keep_non_player = (
        "応援曲：", "スタンダード", "オープンスタンス", "クローズドスタンス",
        "クラウチング", "サイドスロー", "オーバースロー", "スリークォーター", "アンダースロー",
    )
    exe_names = 0
    for x in ro["strings"]:
        s, l = x["jp"], x["len"]
        if s in all_trans:
            continue
        if any(k in s for k in keep_non_player):
            continue
        if "\u3000" in s and len(s) <= 10 and not any(c in s for c in "。、！？：%()（）"):
            exe_names += 1
            if s not in unique_names or l < unique_names[s]:
                unique_names[s] = l

    # Also check for standalone katakana/kanji player names in exefs/main that match SEN_* names!
    print(f"SEN_* files: {len(sen_map)} | Total SEN_* name slots: {sum(len(v) for v in sen_map.values()):,d}")
    print(f"EXE player-name strings: {exe_names:,d}")
    print(f"Total unique player name strings to translate: {len(unique_names):,d}")

    out_dir = os.path.join(WORK_DIR, "player_chunks")
    os.makedirs(out_dir, exist_ok=True)
    for old in os.listdir(out_dir):
        os.remove(os.path.join(out_dir, old))

    todo_list = [{"jp": k, "len": v} for k, v in unique_names.items()]
    n_chunks = 0
    for i in range(0, len(todo_list), 400):
        with open(os.path.join(out_dir, f"in_{n_chunks:02d}.json"), "w", encoding="utf-8") as f:
            json.dump(todo_list[i : i + 400], f, ensure_ascii=False, indent=1)
        n_chunks += 1
    print(f"Wrote {n_chunks} chunks to {out_dir}")


if __name__ == "__main__":
    main()
