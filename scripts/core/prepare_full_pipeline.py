#!/usr/bin/env python3
"""
Inventory & prepare ALL translatable pure-text strings across BOTH:
  1) All 396 RDB CHK files (excluding NPB player-name tables)
  2) All 242,436 exefs/main .rodata strings (excluding player names / cheer songs / stance IDs)
Splits into clean 500-string JSON chunks for parallel translation with resume support!
"""
import json
import os
import re
import struct
import sys
import zlib

WORK_DIR = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/work"
sys.path.insert(0, WORK_DIR)
import rdblib

RODATA_JSON = os.path.join(WORK_DIR, "rodata_jp_all.json")
RDB_INV_JSON = os.path.join(WORK_DIR, "rdb_text_inventory.json")
TRANS_JSON = os.path.join(WORK_DIR, "translations_zhtw.json")

# Player-name / dictionary CHK files to keep in original Japanese
SKIP_RDB_FILES = {
    "SEN_MAIN.CHK", "SEN_FRGN.CHK", "SEN_WBC.CHK", "SEN_OB.CHK",
    "SEN_SUB.CHK", "SEN_SCS.CHK", "NAME_DIC.CHK",
}

# Patterns in exefs/main that are pure Japanese player names, cheer songs, or form IDs (keep original JP)
KEEP_JP_RE = re.compile(
    r"^(スタンダード|オープンスタンス|クローズドスタンス|クラウチング|一本足|振り子|神主|"
    r"オーバースロー|スリークォーター|サイドスロー|アンダースロー|トルネード|ワインドアップ|"
    r"セットポジション|バスター|打撃音|応援曲：|「[^「」]{1,16}\u3000[^「」]{1,16}」の$)"
)


def is_valid_jp(s: str) -> bool:
    if not (2 <= len(s) <= 400):
        return False
    has_kana = False
    for c in s:
        o = ord(c)
        if 0x3040 <= o <= 0x30FF:
            has_kana = True
        ok = (
            (0x09 <= o <= 0x0D)
            or (0x20 <= o <= 0x7E)
            or (0x00A0 <= o <= 0x024F)
            or (0x2000 <= o <= 0x27BF)
            or (0x3000 <= o <= 0x30FF)
            or (0x31F0 <= o <= 0x33FF)
            or (0x4E00 <= o <= 0x9FFF)
            or (0xFF00 <= o <= 0xFFEF)
        )
        if not ok:
            return False
    return has_kana


def extract_rdb_strings():
    inv = json.load(open(RDB_INV_JSON, encoding="utf-8"))
    rdi = rdblib.RdiIndex()
    rdb_map = {}  # filename -> list of {off, len, jp}
    unique_rdb = {}  # jp -> min_len
    for fobj in inv["files"]:
        name = fobj["name"]
        if name in SKIP_RDB_FILES:
            continue
        _, body = rdi.read_chk(name)
        items = []
        pos = 0
        n = len(body)
        while pos < n:
            end = body.find(b"\x00", pos)
            if end == -1:
                end = n
            seg = body[pos:end]
            if 3 <= len(seg) <= 512 and b"\xe3" in seg:
                try:
                    s = seg.decode("utf-8")
                    if is_valid_jp(s):
                        items.append({"off": pos, "len": len(seg), "jp": s})
                        if s not in unique_rdb or len(seg) < unique_rdb[s]:
                            unique_rdb[s] = len(seg)
                except UnicodeDecodeError:
                    pass
            pos = end + 1
        if items:
            rdb_map[name] = items
    with open(os.path.join(WORK_DIR, "rdb_strings_map.json"), "w", encoding="utf-8") as f:
        json.dump(rdb_map, f, ensure_ascii=False)
    print(f"RDB translatable files: {len(rdb_map)}, total occurrences: {sum(len(v) for v in rdb_map.values()):,d}, unique strings: {len(unique_rdb):,d}")
    return unique_rdb


def main():
    existing = json.load(open(TRANS_JSON, encoding="utf-8")) if os.path.exists(TRANS_JSON) else {}
    unique_rdb = extract_rdb_strings()

    ro = json.load(open(RODATA_JSON, encoding="utf-8"))
    # Categorize remaining rodata strings into:
    #   Wave 1 (ALL RDB + ALL non-dialogue UI/menu/settings/system/ability/mode/help strings in main)
    #   Wave 2 (ALL remaining story/event dialogue strings in main)
    dlg_markers = ("「", "」", "『", "』", "・・・", "…", "やんす", "っす", "オレ", "ボク", "あたし", "わし", "おいら", "だろ", "だぜ", "だよ", "よね", "だね", "かな？", "なの？", "ってば", "うわ", "ひゃ", "えっ", "あっ", "おっ", "ふふ", "はは", "ハハ", "へへ", "ぐぬ", "くそ", "ねえ", "ねぇ", "だぞ", "ぜ！", "ぞ！", "よ！", "ね！", "わ！", "かよ", "じゃん", "だべ", "っしょ", "だな", "ちゃった", "てるよ")

    wave1_map = {}  # jp -> min_len (RDB + Main UI/Menus/Settings/Systems/Abilities)
    wave2_map = {}  # jp -> min_len (Main Story/Event dialogue)
    skipped_keep_jp = 0

    for s, l in unique_rdb.items():
        if s not in existing:
            wave1_map[s] = l

    for x in ro["strings"]:
        s = x["jp"]
        l = x["len"]
        if s in existing:
            continue
        if KEEP_JP_RE.search(s):
            skipped_keep_jp += 1
            continue
        # Skip pure "姓　名" player names (2-10 chars with fullwidth space, no punctuation)
        if "\u3000" in s and len(s) <= 10 and not any(c in s for c in "。、！？：%()（）"):
            skipped_keep_jp += 1
            continue

        is_dlg = any(m in s for m in dlg_markers) or (len(s) > 22 and any(s.endswith(e) for e in ("！", "？", "よ。", "ね。", "わ。", "ぞ。", "ぜ。", "な。", "さ。", "か。", "だ。", "た。", "る。", "い。", "う。")))
        if not is_dlg:
            if s not in wave1_map or l < wave1_map[s]:
                wave1_map[s] = l
        else:
            if s not in wave1_map and (s not in wave2_map or l < wave2_map[s]):
                wave2_map[s] = l

    print(f"Already translated: {len(existing):,d}")
    print(f"Kept original JP (player names / stances / cheer songs): {skipped_keep_jp:,d}")
    print(f"Wave 1 (ALL RDB + ALL Main UI/Menus/Settings/Modes/Abilities): {len(wave1_map):,d} unique strings")
    print(f"Wave 2 (ALL Main Story/Event Dialogue):                        {len(wave2_map):,d} unique strings")

    # Save Wave 1 chunks (500 per chunk)
    w1_dir = os.path.join(WORK_DIR, "chunks_w1")
    os.makedirs(w1_dir, exist_ok=True)
    w1_list = [{"jp": k, "len": v} for k, v in wave1_map.items()]
    for i in range(0, len(w1_list), 500):
        idx = i // 500
        with open(os.path.join(w1_dir, f"in_{idx:03d}.json"), "w", encoding="utf-8") as f:
            json.dump(w1_list[i : i + 500], f, ensure_ascii=False)
    print(f"Wrote {(len(w1_list) + 499) // 500} chunks to {w1_dir}")

    # Save Wave 2 chunks (1000 per chunk)
    w2_dir = os.path.join(WORK_DIR, "chunks_w2")
    os.makedirs(w2_dir, exist_ok=True)
    w2_list = [{"jp": k, "len": v} for k, v in wave2_map.items()]
    for i in range(0, len(w2_list), 1000):
        idx = i // 1000
        with open(os.path.join(w2_dir, f"in_{idx:03d}.json"), "w", encoding="utf-8") as f:
            json.dump(w2_list[i : i + 1000], f, ensure_ascii=False)
    print(f"Wrote {(len(w2_list) + 999) // 1000} chunks to {w2_dir}")


if __name__ == "__main__":
    main()
