#!/usr/bin/env python3
"""
Extract the highest-visibility ~4,000-5,000 UI/System/Settings/Menu/Ability/Mode strings
from Pawapuro 2026-2027 rodata_jp_all.json for Phase 2 batch translation.
Excludes story dialogue, NPB player names, and binary garbage.
"""
import json
import os
import re

WORK_DIR = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/work"
RODATA_JSON = os.path.join(WORK_DIR, "rodata_jp_all.json")
TRANS_JSON = os.path.join(WORK_DIR, "translations_zhtw.json")
OUT_BATCH = os.path.join(WORK_DIR, "ui_batch_todo.json")

DLG_BAD = (
    "「", "」", "『", "』", "・・・", "…", "やんす", "っす", "オレ", "ボク", "あたし",
    "わし", "おいら", "だろ", "だぜ", "だよ", "よね", "だね", "かな？", "なの？",
    "ってば", "うわ", "ひゃ", "えっ", "あっ", "おっ", "ふふ", "はは", "ハハ", "へへ",
    "ぐぬ", "くそ", "ねえ", "ねぇ", "だぞ", "ぜ！", "ぞ！", "よ！", "ね！", "わ！",
    "かよ", "じゃん", "だべ", "っしょ", "だな", "かな。", "かも。", "ちゃった", "てるよ",
    "応援曲：（", "応援曲：", "（にじさんじ）", "スタンダード", "オープンスタンス",
    "サイドスロー", "オーバースロー", "スリークォーター", "アンダースロー",
)

# High-priority UI keywords
UI_KWS = (
    "オートセーブ", "セーブ", "ロード", "システム", "電源", "コントローラー", "ボタン", "スティック",
    "画面", "音量", "BGM", "ＢＧＭ", "カメラ", "試合", "イニング", "延長", "コールド", "球場", "天気",
    "打撃", "投球", "守備", "走塁", "能力", "特殊能力", "球種", "変化球", "練習", "監督", "コーチ",
    "スカウト", "ドラフト", "契約", "トレード", "引退", "ペナント", "マイライフ", "栄冠", "サクセス",
    "パワフェス", "アレンジ", "ショップ", "オプション", "設定", "確認", "変更", "決定", "キャンセル",
    "戻る", "終了", "開始", "選択", "操作", "メニュー", "データ", "ファイル", "エラー", "接続",
    "オンライン", "ネットワーク", "アップデート", "バージョン", "利用規約", "ロック", "削除", "消去",
    "上書き", "保存", "読み込み", "初期化", "リセット", "デフォルト", "ガイド", "ヘルプ", "チュートリアル",
    "難易度", "スピード", "レベル", "チーム", "オーダー", "スタメン", "ベンチ", "控え", "先発", "中継ぎ",
    "抑え", "投手", "捕手", "野手", "打順", "守備位置", "調子", "疲労", "ケガ", "回復", "経験点",
    "ポイント", "アイテム", "装備", "ショップ", "購入", "売却", "成績", "記録", "ランキング", "タイトル",
    "表彰", "ミッション", "実績", "トロフィー", "プロフィール", "観戦", "高速試合", "スキップ",
    "日程", "スケジュール", "キャンプ", "オープン戦", "交流戦", "オールスター", "クライマックス",
    "日本シリーズ", "甲子園", "合宿", "特訓", "器材", "機材", "部室", "グラウンド", "評価", "信頼",
    "ミート", "パワー", "走力", "肩力", "守備力", "捕球", "弾道", "球速", "コントロール", "スタミナ",
    "チャンス", "対ピンチ", "対左", "盗塁", "送球", "キャッチャー", "ノビ", "キレ", "クイック",
    "打たれ強さ", "バント", "ストレート", "スライダー", "カーブ", "フォーク", "シンカー", "チェンジアップ",
    "シュート", "カットボール", "ナックル", "スクリュー", "パーム", "ツーシーム",
    "ひとりで", "ふたりで", "みんなで", "プレイヤー", "COM", "ＣＯＭ", "オート", "マニュアル", "セミオート",
)

POLITE_ENDS = (
    "ます。", "ください。", "下さい。", "ですか？", "ませんか？", "します", "できます",
    "なります", "あります", "いません", "ません。", "されました。", "しました。", "しています。", "してください",
)


def main():
    d = json.load(open(RODATA_JSON, encoding="utf-8"))
    existing = json.load(open(TRANS_JSON, encoding="utf-8")) if os.path.exists(TRANS_JSON) else {}

    seen = set()
    p1 = []  # Boot/Save/System/Settings/Help polite descriptions with UI_KWS
    p2 = []  # Short UI labels / abilities / menus with UI_KWS
    p3 = []  # Other short polite UI descriptions

    for x in d["strings"]:
        s = x["jp"]
        if s in seen or s in existing:
            continue
        if any(b in s for b in DLG_BAD):
            continue
        if "\u3000" in s and len(s) <= 12 and not any(k in s for k in UI_KWS):
            continue  # likely Japanese player name "姓　名"
        if re.search(r"アイテムID:\d+|スロット\d+|打撃音\d+|打撃基本操作", s):
            continue

        has_kw = any(k in s for k in UI_KWS)
        is_polite = any(s.endswith(e) for e in POLITE_ENDS)

        if has_kw and is_polite and 6 <= len(s) <= 140:
            p1.append({"jp": s, "len": x["len"]})
            seen.add(s)
        elif has_kw and 2 <= len(s) <= 24 and "\n" not in s and not any(c in s for c in ("。", "！", "？")):
            p2.append({"jp": s, "len": x["len"]})
            seen.add(s)
        elif is_polite and 8 <= len(s) <= 80 and "\n" not in s:
            p3.append({"jp": s, "len": x["len"]})
            seen.add(s)

    print(f"P1 (UI_KWS + polite desc): {len(p1):,d} ({sum(x['len'] for x in p1)/1024:.1f} KB)")
    print(f"P2 (UI_KWS + short label): {len(p2):,d} ({sum(x['len'] for x in p2)/1024:.1f} KB)")
    print(f"P3 (other polite desc):    {len(p3):,d} ({sum(x['len'] for x in p3)/1024:.1f} KB)")

    # Take ALL P1 (4,119 polite UI descriptions/dialogs) + top 1,881 clean visible UI labels from P2 = 6,000 strings!
    p2_bad = ("回数", "最高値", "閲覧", "最大", "合計", "総数", "記録（", "プレイ数")
    p2_clean = [
        x for x in p2
        if not re.search(r"[0-9０-９]{3,}", x["jp"])
        and "：" not in x["jp"]
        and not any(b in x["jp"] for b in p2_bad)
        and len(x["jp"]) <= 18
    ]
    selected = p1 + p2_clean[:1881]
    total_kb = sum(x["len"] for x in selected) / 1024
    print(f"Selected batch: {len(selected):,d} strings ({total_kb:.1f} KB)")

    chunks_dir = os.path.join(WORK_DIR, "chunks")
    os.makedirs(chunks_dir, exist_ok=True)
    chunk_size = 500
    n_chunks = 0
    for i in range(0, len(selected), chunk_size):
        chunk = selected[i : i + chunk_size]
        with open(os.path.join(chunks_dir, f"in_{n_chunks:02d}.json"), "w", encoding="utf-8") as cf:
            json.dump(chunk, cf, ensure_ascii=False, indent=1)
        n_chunks += 1
    print(f"Wrote {n_chunks} chunks into {chunks_dir}")

    with open(OUT_BATCH, "w", encoding="utf-8") as f:
        json.dump(selected, f, ensure_ascii=False, indent=1)
    print(f"Saved {OUT_BATCH}")
    print("Sample P2 clean:", [x["jp"] for x in p2_clean[:20]])


if __name__ == "__main__":
    main()
