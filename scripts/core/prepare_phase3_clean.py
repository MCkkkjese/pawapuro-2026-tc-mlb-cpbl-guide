#!/usr/bin/env python3
"""
Phase 3:
1. Build exact SEN_WBC.CHK Chinese Taipei (30-player WBC roster) Traditional Chinese patch map.
2. Filter remaining untranslated exefs/main strings to extract ALL remaining:
   - Items, skill books, records, achievements, stats (Tier A)
   - Clean UI menus, modes, event titles, facility/school/team/role names (Tier B, excluding SFX/onomatopoeia)
   into 500-string chunks for parallel AI baseball translation.
"""
import json
import os
import re
import sys

WORK_DIR = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/work"
sys.path.insert(0, WORK_DIR)
import build_full_nsp

# Exact 30-player Chinese Taipei WBC roster in SEN_WBC.CHK (stride 0x20c, starting at 0x4dc8)
# Tuple: (record_offset, full_name, display_name, surname)
WBC_TAIWAN_ROSTER = [
    (0x4dc8, "鄭宗哲", "宗哲", "鄭"),
    (0x4fd4, "", "費爾柴德", "費爾柴德"),
    (0x51e0, "陳傑憲", "傑憲", "陳"),
    (0x53ec, "林安可", "安可", "林"),
    (0x55f8, "吉力吉撈・鞏冠", "吉力吉撈", "鞏冠"),
    (0x5804, "陳晨威", "晨威", "陳"),
    (0x5a10, "林昱珉", "昱珉", "林"),
    (0x5c1c, "徐若熙", "若熙", "徐"),
    (0x5e28, "林維恩", "維恩", "林"),
    (0x6034, "張育成", "育成", "張"),
    (0x6240, "林詩翔", "詩翔", "林"),
    (0x644c, "", "仲敖", "莊陳"),
    (0x6658, "陳柏毓", "柏毓", "陳"),
    (0x6864, "曾峻岳", "峻岳", "曾"),
    (0x6a70, "沙子宸", "子宸", "沙"),
    (0x6c7c, "陳冠宇", "冠宇", "陳"),
    (0x6e88, "林家正", "家正", "林"),
    (0x7094, "蔣少宏", "少宏", "蔣"),
    (0x72a0, "林子偉", "子偉", "林"),
    (0x74ac, "張政禹", "政禹", "張"),
    (0x76b8, "吳念庭", "念庭", "吳"),
    (0x78c4, "古林睿煬", "睿煬", "古林"),
    (0x7ad0, "孫易磊", "易磊", "孫"),
    (0x7cdc, "張奕", "奕", "張"),
    (0x7ee8, "鄭浩均", "浩均", "鄭"),
    (0x80f4, "胡智爲", "智爲", "胡"),
    (0x8300, "林凱威", "凱威", "林"),
    (0x850c, "張峻瑋", "峻瑋", "張"),
    (0x8718, "江坤宇", "坤宇", "江"),
    (0x8924, "宋晟睿", "晟睿", "宋"),
]


def main():
    # 1. Save WBC Taiwan roster patch JSON
    wbc_out = os.path.join(WORK_DIR, "wbc_taiwan_roster.json")
    with open(wbc_out, "w", encoding="utf-8") as f:
        json.dump(WBC_TAIWAN_ROSTER, f, ensure_ascii=False, indent=1)
    print(f"Saved {len(WBC_TAIWAN_ROSTER)} Chinese Taipei WBC players to {wbc_out}")

    # 2. Extract remaining clean UI / Items / Books / Achievements / Modes / Titles
    all_trans = build_full_nsp.load_all_translations()
    ro = json.load(open(os.path.join(WORK_DIR, "rodata_jp_all.json"), encoding="utf-8"))

    keep_jp_kw = (
        "応援曲：", "スタンダード", "オープンスタンス", "クローズドスタンス",
        "クラウチング", "サイドスロー", "オーバースロー", "スリークォーター", "アンダースロー",
    )
    frag_end = (
        "、", "と", "を", "に", "が", "は", "で", "の", "て", "も", "けど", "から", "ので",
        "たら", "なら", "って", "のに", "し", "ば", "たり", "ながら", "ばかり",
        "！", "？", "。", "ね", "よ", "わ", "ぞ", "ぜ", "な", "か", "さ", "だ",
    )
    dlg_markers = (
        "「", "」", "『", "』", "・・・", "…", "やんす", "っす", "オレ", "ボク", "あたし",
        "わし", "おいら", "だろ", "だぜ", "だよ", "よね", "だね", "かな？", "なの？",
        "ってば", "うわ", "ひゃ", "えっ", "あっ", "おっ", "ふふ", "はは", "ハハ", "へへ",
        "ぐぬ", "くそ", "ねえ", "ねぇ", "だぞ", "かよ", "じゃん", "だべ", "っしょ", "だな",
        "ちゃった", "てるよ", "ました", "ません", "ですか", "ですね", "ますよ", "ますね", "ですよ",
    )

    todo = {}
    for x in ro["strings"]:
        s, l = x["jp"], x["len"]
        if s in all_trans:
            continue
        if any(k in s for k in keep_jp_kw):
            continue
        if "\u3000" in s and len(s) <= 10 and not any(c in s for c in "。、！？：%()（）"):
            continue
        if any(m in s for m in dlg_markers):
            continue
        if len(s) > 32:
            continue
        if s.endswith(frag_end):
            continue
        if re.search(r"／[ぁ-んー]+$", s):
            continue
        if re.fullmatch(r"[ぁ-んァ-ヶー]{1,7}", s):  # pure kana SFX/short words like パク/デレデレ
            continue
        if s.startswith(("（", "(")) and s.endswith(("）", ")")):  # SFX like （サラサラ）
            continue
        if s[0] in "をにがはでとのもへや":
            continue
        if s not in todo or l < todo[s]:
            todo[s] = l

    # Prioritize: Items/Books/Records/Achievements first, then strings with Kanji or mode/UI patterns
    items_stats = []
    other_ui = []
    for k, v in todo.items():
        if any(t in k for t in ("回数", "最高値", "通算", "選択数", "プレイ数", "の本", "の書", "キラー", "チケット", "交換券", "レベル", "の極意", "必勝本", "編", "高校", "大学", "学園", "大会", "リーグ", "賞", "杯", "位")):
            items_stats.append({"jp": k, "len": v})
        elif any(0x4E00 <= ord(c) <= 0x9FFF for c in k) or len(k) >= 4:
            other_ui.append({"jp": k, "len": v})

    selected = items_stats + other_ui
    print(f"Phase 3 clean UI/Items/Records/Modes to translate: {len(selected):,d} (Items/Stats={len(items_stats):,d}, Other UI={len(other_ui):,d})")

    out_dir = os.path.join(WORK_DIR, "phase3_chunks")
    os.makedirs(out_dir, exist_ok=True)
    for old in os.listdir(out_dir):
        os.remove(os.path.join(out_dir, old))
    n_chunks = 0
    for i in range(0, len(selected), 500):
        with open(os.path.join(out_dir, f"in_{n_chunks:02d}.json"), "w", encoding="utf-8") as f:
            json.dump(selected[i : i + 500], f, ensure_ascii=False, indent=1)
        n_chunks += 1
    print(f"Wrote {n_chunks} chunks to {out_dir}")


if __name__ == "__main__":
    main()
