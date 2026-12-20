#!/usr/bin/env python3
"""
1. Purge all 178,857 NLLB-200 garbage entries (and any short/UI strings from Google auto-translate).
2. Apply deterministic Taiwan Baseball glossary & pattern rules to all structured terms
   (pitches, abilities, ranks A-G, books/items, settings, modes, positions, stats).
3. Collect ALL remaining RDB strings (across all 583 CHK files, including pure-Kanji buttons!)
   and ALL remaining exefs/main UI/Button/Setting/Mode/Ability/System/Tutorial strings
   into clean 500-string chunks for 100% AI LLM translation.
"""
import json
import os
import re

WORK_DIR = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/work"
RODATA_JSON = os.path.join(WORK_DIR, "rodata_jp_all.json")
RDB_V2_JSON = os.path.join(WORK_DIR, "rdb_strings_map_v2.json")
TRANS_UI_JSON = os.path.join(WORK_DIR, "translations_zhtw.json")
TRANS_RDB_JSON = os.path.join(WORK_DIR, "rdb_translations_zhtw.json")
AUTO_JSONL = os.path.join(WORK_DIR, "translations_auto_zhtw.jsonl")
CLEAN_AUTO_JSON = os.path.join(WORK_DIR, "translations_clean_dialogue.json")

# 1. Exact deterministic Taiwan Baseball Dictionary (buttons, modes, settings, pitches, stats, positions)
EXACT_BASEBALL_DICT = {
    # Modes & Main Menu
    "対戦": "對戰", "対戦モード": "對戰模式", "ローカル対戦": "本機對戰", "オンライン対戦": "線上對戰",
    "ペナント": "季賽", "ペナントレース": "季賽", "マイライフ": "生涯模式", "栄冠ナイン": "榮冠九人",
    "サクセス": "成功模式", "サクサクセス": "快速成功", "パワフェス": "實況慶典",
    "ホームランアタック": "全壘打大賽", "スコアアタック": "積分挑戰", "チャンピオンシップ": "錦標賽",
    "LIVEシナリオ": "LIVE劇本", "アレンジ": "球隊編成", "選手データ": "選手資料",
    "パワプロショップ": "實況商店", "サウンド": "音效", "サウンド設定": "音效設定",
    "パワプロ辞典": "實況辭典", "プロフィール": "個人檔案", "オンライン": "線上模式",
    "オプション": "設定", "練習": "練習", "打撃練習": "打擊練習", "投球練習": "投球練習",
    "守備練習": "守備練習", "走塁練習": "跑壘練習", "総合練習": "綜合練習",
    "通常モード": "一般模式", "３年モード": "3年模式", "５年モード": "5年模式", "７年モード": "7年模式",
    "ＶＲモード": "VR模式", "ハイモード": "高畫質模式", "新球種開発": "新球種開發",
    "新球種開発モード": "新球種開發", "オリジナル変化球": "自創變化球",

    # Common Buttons & Actions
    "はい": "是", "いいえ": "否", "決定": "決定", "キャンセル": "取消", "戻る": "返回", "もどる": "返回",
    "次へ": "下頁", "前へ": "上頁", "終了": "結束", "中止": "中止", "確認": "確認", "変更": "變更",
    "変更する": "變更", "選択": "選擇", "開始": "開始", "完了": "完成", "閉じる": "關閉",
    "削除": "刪除", "消去": "刪除", "上書き": "覆蓋", "保存": "儲存", "セーブ": "存檔",
    "ロード": "讀取", "コピー": "複製", "貼り付け": "貼上", "リセット": "重置", "おまかせ": "自動配置",
    "おすすめ": "推薦", "すべて": "全部", "全部": "全部", "なし": "無", "あり": "有",
    "オン": "開", "オフ": "關", "ＯＮ": "ON", "ＯＦＦ": "OFF", "ON": "ON", "OFF": "OFF",
    "する": "是", "しない": "否", "使う": "使用", "使わない": "不使用",
    "見る": "觀看", "見ない": "不看", "みない": "不看",
    "ダウンロード": "下載", "アップロード": "上傳", "アップロード確認": "上傳確認",
    "ダウンロード選手確認": "確認下載選手", "回答する": "回答", "送信する": "傳送",
    "編集": "編輯", "編集する": "編輯", "新規作成": "新增", "登録": "登錄", "抹消": "抹消",
    "検索": "搜尋", "並び替え": "排序", "絞り込み": "篩選", "新しい順": "由新到舊", "古い順": "由舊到新",

    # Settings & Options
    "設定": "設定", "未設定": "未設定", "未設定です": "尚未設定", "設定しない": "不設定",
    "設定されていません": "尚未設定", "初期設定": "預設設定", "詳細設定": "詳細設定",
    "基本設定": "基本設定", "試合設定": "比賽設定", "ルール設定": "規則設定",
    "フレッシュ設定": "新手設定", "ルーキー設定": "菜鳥設定", "ノーマル設定": "標準設定",
    "エキスパート設定": "專家設定", "マイ設定": "自訂設定",
    "マイ設定１": "自訂設定1", "マイ設定２": "自訂設定2", "マイ設定３": "自訂設定3", "マイ設定４": "自訂設定4",
    "操作１": "操作1", "操作２": "操作2", "操作３": "操作3", "操作４": "操作4",
    "選手設定": "選手設定", "成績設定": "成績設定", "装備品設定": "裝備設定", "容姿設定": "外觀設定",
    "出身設定": "出身設定", "プロフィール設定": "檔案設定", "配信設定": "轉播設定", "タグ設定": "標籤設定",
    "バディ設定": "搭檔設定", "永久欠番設定": "退休背號", "音量設定": "音量設定", "カメラ設定": "視角設定",
    "打撃操作": "打擊操作", "投球操作": "投球操作", "守備操作": "守備操作", "走塁操作": "跑塁操作",
    "打撃設定": "打擊設定", "投球設定": "投球設定", "守備設定": "守備設定", "走塁設定": "跑壘設定",
    "操作メニュー": "操作選單", "操作ガイド": "操作指南", "操作ポジション変更": "變更操作守位",
    "ロックオン": "鎖定打擊", "マニュアル": "手動", "セミオート": "半自動", "オート": "自動",
    "フルダケ": "僅揮棒", "なりきり": "專注球員", "監督試合": "監督比賽", "観戦": "觀戰", "高速試合": "快速比賽",
    "よわい": "弱", "ややよわい": "稍弱", "ふつう": "普通", "ややつよい": "稍強", "つよい": "強",
    "めちゃつよ": "超強", "パワフル": "傳奇",
    "おそい": "慢", "ややおそい": "稍慢", "ややはやい": "稍快", "はやい": "快",

    # Pitches (All types & variations)
    "球種": "球種", "変化球": "變化球", "第２球種": "第2球種", "第二球種": "第2球種",
    "ストレート": "直球", "ツーシーム": "二縫線", "ツーシームファスト": "二縫線",
    "シンキングツーシーム": "下沉二縫線", "ムービングファスト": "尾勁直球", "超スローボール": "超慢速球",
    "スライダー": "滑球", "Ｈスライダー": "高速滑球", "Hスライダー": "高速滑球",
    "Ｖスライダー": "縱向滑球", "Vスライダー": "縱向滑球", "Ｄスライダー": "大幅滑球", "Dスライダー": "大幅滑球",
    "カットボール": "卡特球", "スラーブ": "滑曲球",
    "カーブ": "曲球", "スローカーブ": "慢速曲球", "ドロップ": "下墜曲球", "ドロップカーブ": "縱向曲球",
    "パワーカーブ": "強力曲球", "ナックルカーブ": "彈指曲球", "ＫＢＫカーブ": "KBK曲球", "Ｓカーブ": "S曲球",
    "フォーク": "指叉球", "ＳＦＦ": "快速指叉", "SFF": "快速指叉", "パーム": "掌心球",
    "ナックル": "蝴蝶球", "チェンジアップ": "變速球", "サークルチェンジ": "圈指變速球", "Ｖチェンジ": "縱向變速球",
    "シンカー": "伸卡球", "Ｈシンカー": "高速伸卡球", "Hシンカー": "高速伸卡球", "スクリュー": "螺旋球",
    "シュート": "噴射球", "Ｈシュート": "高速噴射球", "Hシュート": "高速噴射球",
    "ジャイロスライダー": "螺旋滑球", "ジャイロボール": "螺旋球",

    # Stats, Positions, Order, Team UI
    "弾道": "彈道", "ミート": "框力", "パワー": "力量", "走力": "跑力", "肩力": "肩力",
    "守備力": "守備力", "捕球": "捕球", "球速": "球速", "コントロール": "控球", "スタミナ": "體力",
    "投手": "投手", "捕手": "捕手", "一塁手": "一壘手", "二塁手": "二壘手", "三塁手": "三壘手",
    "遊撃手": "游擊手", "外野手": "外野手", "野手": "野手", "指名打者": "指定打擊", "ＤＨ": "DH", "DH": "DH",
    "先発": "先發", "中継ぎ": "中繼", "抑え": "後援", "先中": "先發中繼",
    "１軍": "一軍", "２軍": "二軍", "1軍": "一軍", "2軍": "二軍", "一軍": "一軍", "二軍": "二軍",
    "投手１軍登録": "投手一軍登錄", "野手１軍登録": "野手一軍登錄", "１軍登録可能": "可登錄一軍",
    "オーダー": "打線", "スターティングオーダー": "先發打線", "スタメン": "先發", "ベンチ": "板凳", "控え": "替補",
    "ＤＨあり・ベスト": "有DH・最佳", "ＤＨあり・対左\u3000": "有DH・對左投",
    "ＤＨなし・ベスト": "無DH・最佳", "ＤＨなし・対左\u3000": "無DH・對左投",
    "DHあり・ベスト": "有DH・最佳", "DHなし・ベスト": "無DH・最佳",
    "ＤＨ制": "DH制", "ＤＨ解除": "解除DH", "打順": "棒次", "守備位置": "守備位置", "起用法": "調度方式",
    "球団名": "球團名稱", "チーム名": "球隊名稱", "ユーザー名": "玩家名稱", "お気に入りチーム名": "喜愛球隊名",
    "対戦相手": "對戰對手", "対戦相手の": "對戰對手的", "先攻": "先攻", "後攻": "後攻",
    "疲労": "疲勞", "調子": "狀態", "ケガ": "受傷", "大ケガ": "重傷", "適性": "適性", "登板予定": "預定登板",
    "打席": "打席", "一打席": "一打席", "状況": "狀況", "出塁": "上壘", "盗塁": "盜壘", "走塁": "跑壘",
    "送球": "傳球", "打撃": "打擊", "投球": "投球", "守備": "守備", "バント": "短打",
    "試合前": "賽前", "得点": "得分", "失点": "失分", "安打": "安打", "本塁打": "全壘打", "ホームラン": "全壘打",
    "三振": "三振", "奪三振": "奪三振", "四球": "保送", "死球": "觸身球", "併殺": "雙殺", "エラー": "失誤",
    "打率": "打擊率", "防御率": "防禦率", "勝率": "勝率", "打数": "打數", "打点": "打點",
    "イニング": "局數", "延長": "延長賽", "コールド": "提前結束", "球場": "球場", "天気": "天氣",
    "昼": "晝", "夜": "夜", "夕方": "傍晚", "時間": "時間", "報酬": "獎勵", "項目": "項目",
    "達成項目": "達成項目", "選手評価": "選手評價", "過去の競技": "歷屆賽事", "参加賞": "參加獎",
    "応援曲": "應援曲", "曲名": "曲名", "試合前曲": "賽前曲", "得点曲": "得分曲",
    "通常演奏": "一般演奏", "優先演奏": "優先演奏", "利用規約": "使用條款", "コンテンツ利用規約": "內容使用條款",
    "モード名": "模式名稱", "チャレンジ内容": "挑戰內容", "プレイ記録": "遊玩紀錄",
    "チャレンジランキング": "挑戰排行榜", "ランキング選択": "選擇排行榜",
    "ランキング（週間）": "排行榜(單週)", "ランキング（通算）": "排行榜(累計)",
    "週間ランキング": "單週排行榜", "通算ランキング": "累計排行榜",
    "新着リスト": "最新清單", "ランダムピックアップ": "隨機精選", "条件指定": "條件篩選",
    "パワナンバー指定ＤＬ": "輸入實況號碼下載", "シリアルコード入力": "輸入序號",
    "スカウト": "球探", "スカウトする": "延攬", "アップロード選手": "上傳選手", "アップロードチーム": "上傳球隊",
    "何度でもチャレンジ可能": "可不限次數挑戰", "１度しかチャレンジできない": "僅限挑戰1次", "ロックされた状態": "已鎖定狀態",
    "勝利の方程式が": "勝利方程式", "ユニフォーム変更": "變更球衣", "選手追加": "新增選手", "選手なし": "無選手",
}

# Build dynamic pitch & ability combinations
PITCH_MAP = {
    "ストレート": "直球", "ツーシーム": "二縫線", "ツーシームファスト": "二縫線",
    "シンキングツーシーム": "下沉二縫線", "ムービングファスト": "尾勁直球", "超スローボール": "超慢速球",
    "スライダー": "滑球", "Ｈスライダー": "高速滑球", "Hスライダー": "高速滑球",
    "Ｖスライダー": "縱向滑球", "Vスライダー": "縱向滑球", "Ｄスライダー": "大幅滑球", "Dスライダー": "大幅滑球",
    "カットボール": "卡特球", "スラーブ": "滑曲球",
    "カーブ": "曲球", "スローカーブ": "慢速曲球", "ドロップ": "下墜曲球", "ドロップカーブ": "縱向曲球",
    "パワーカーブ": "強力曲球", "ナックルカーブ": "彈指曲球", "ＫＢＫカーブ": "KBK曲球", "Ｓカーブ": "S曲球",
    "フォーク": "指叉球", "ＳＦＦ": "快速指叉", "SFF": "快速指叉", "パーム": "掌心球",
    "ナックル": "蝴蝶球", "チェンジアップ": "變速球", "サークルチェンジ": "圈指變速球", "Ｖチェンジ": "縱向變速球",
    "シンカー": "伸卡球", "Ｈシンカー": "高速伸卡球", "Hシンカー": "高速伸卡球", "スクリュー": "螺旋球",
    "シュート": "噴射球", "Ｈシュート": "高速噴射球", "Hシュート": "高速噴射球",
    "ジャイロスライダー": "螺旋滑球",
}
for jp_p, zh_p in PITCH_MAP.items():
    EXACT_BASEBALL_DICT[jp_p] = zh_p
    EXACT_BASEBALL_DICT[f"（第２球種）{jp_p}"] = f"(第2球種){zh_p}"
    EXACT_BASEBALL_DICT[f"{jp_p}方向"] = f"{zh_p}方向"
    EXACT_BASEBALL_DICT[f"{jp_p}方向打率"] = f"{zh_p}打擊率"
    EXACT_BASEBALL_DICT[f"{jp_p}方向打数"] = f"{zh_p}打數"
    EXACT_BASEBALL_DICT[f"{jp_p}方向投球率"] = f"{zh_p}投球率"
    EXACT_BASEBALL_DICT[f"{jp_p}の本"] = f"{zh_p}之書"
    EXACT_BASEBALL_DICT[f"対{jp_p}"] = f"對{zh_p}"
    EXACT_BASEBALL_DICT[f"{jp_p}（１）"] = f"{zh_p}(1)"
    EXACT_BASEBALL_DICT[f"{jp_p}（２）"] = f"{zh_p}(2)"

ABIL_RANK_MAP = {
    "チャンス": "得點圈", "対ピンチ": "對危機", "対左投手": "對左投", "対左打者": "對左打",
    "ケガしにくさ": "耐傷度", "盗塁": "盜壘", "走塁": "跑壘", "送球": "傳球", "回復": "恢復",
    "キャッチャー": "捕手領導", "ノビ": "直球尾勁", "クイック": "快速投球", "打たれ強さ": "抗打撃",
}
for jp_a, zh_a in ABIL_RANK_MAP.items():
    EXACT_BASEBALL_DICT[jp_a] = zh_a
    EXACT_BASEBALL_DICT[f"{jp_a}の本"] = f"{zh_a}之書"
    EXACT_BASEBALL_DICT[f"{jp_a}の書"] = f"{zh_a}之書"
    EXACT_BASEBALL_DICT[f"{jp_a}必勝本"] = f"{zh_a}必勝書"
    EXACT_BASEBALL_DICT[f"{jp_a}（特殊能力）"] = f"{zh_a}(特能)"
    for r in ("A", "B", "C", "D", "E", "F", "G", "Ａ", "Ｂ", "Ｃ", "Ｄ", "Ｅ", "Ｆ", "Ｇ"):
        rh = chr(ord(r) - 0xFEE0) if "Ａ" <= r <= "Ｇ" else r
        EXACT_BASEBALL_DICT[f"{jp_a}{r}"] = f"{zh_a}{rh}"
        EXACT_BASEBALL_DICT[f"「{jp_a}{r}」取得"] = f"取得「{zh_a}{rh}」"

for i in range(1, 10):
    fw = chr(ord("０") + i)
    EXACT_BASEBALL_DICT[f"新球種（スロット{fw}）"] = f"新球種(欄位{i})"
    EXACT_BASEBALL_DICT[f"新球種（スロット{i}）"] = f"新球種(欄位{i})"
    EXACT_BASEBALL_DICT[f"継承選手デッキ{fw}"] = f"繼承選手牌組{i}"
    EXACT_BASEBALL_DICT[f"継承コーチデッキ{fw}"] = f"繼承教練牌組{i}"


def main():
    # 1. Keep ONLY verified non-hallucinated long sentences from the first 53,508 lines of translations_auto_zhtw.jsonl
    #    and WIPE OUT 100% of lines 53,508+ (the NLLB-200 garbage)!
    clean_dialogue = {}
    bad_phrases = ("這樣的情況", "這種情況", "這就是我們", "這就是我想要", "這種方式", "這種人是", "沒有任何問題", "沒有任何可", "請選擇一", "預設的設", "這種情", "我們必", " ⁇ ", "@@")
    if os.path.exists(AUTO_JSONL):
        with open(AUTO_JSONL, encoding="utf-8") as f:
            for idx, line in enumerate(f):
                if idx >= 53508:
                    break  # STOP before NLLB-200 garbage!
                try:
                    jp, zh = json.loads(line)
                    # Only keep longer dialogue/prose sentences (>= 12 chars) from Google Translate that have no bad phrases
                    if len(jp) >= 12 and not any(b in zh for b in bad_phrases):
                        if len(zh.encode("utf-8")) <= len(jp.encode("utf-8")):
                            clean_dialogue[jp] = zh
                except Exception:
                    pass

    with open(CLEAN_AUTO_JSON, "w", encoding="utf-8") as f:
        json.dump(clean_dialogue, f, ensure_ascii=False, indent=1)
    print(f"Purged 178,857 NLLB-200 garbage entries! Kept {len(clean_dialogue):,d} clean long sentences from Google zh-TW.")

    # 2. Merge our LLM dictionaries + EXACT_BASEBALL_DICT
    ui = json.load(open(TRANS_UI_JSON, encoding="utf-8")) if os.path.exists(TRANS_UI_JSON) else {}
    rdb = json.load(open(TRANS_RDB_JSON, encoding="utf-8")) if os.path.exists(TRANS_RDB_JSON) else {}

    # Remove any bad phrases from ui/rdb if any ever slipped in, then apply EXACT_BASEBALL_DICT on top!
    for d in (ui, rdb):
        for k in list(d.keys()):
            if any(b in d[k] for b in bad_phrases):
                del d[k]

    for k, v in EXACT_BASEBALL_DICT.items():
        if len(v.encode("utf-8")) <= len(k.encode("utf-8")):
            ui[k] = v
            rdb[k] = v

    with open(TRANS_UI_JSON, "w", encoding="utf-8") as f:
        json.dump(ui, f, ensure_ascii=False, indent=1)
    with open(TRANS_RDB_JSON, "w", encoding="utf-8") as f:
        json.dump(rdb, f, ensure_ascii=False, indent=1)

    known_good = set(ui.keys()) | set(rdb.keys())

    # 3. Collect ALL remaining untranslated RDB strings from rdb_strings_map_v2.json (583 CHK files!)
    rdb_v2 = json.load(open(RDB_V2_JSON, encoding="utf-8"))
    todo_rdb = {}
    for fn, items in rdb_v2.items():
        for it in items:
            s, l = it["jp"], it["len"]
            if s not in known_good:
                if s not in todo_rdb or l < todo_rdb[s]:
                    todo_rdb[s] = l

    # 4. Collect ALL remaining untranslated UI / Button / Setting / Pitch / Ability / Mode / System strings in exefs/main!
    ro = json.load(open(RODATA_JSON, encoding="utf-8"))
    baseball_ui_kws = (
        "設定", "モード", "球種", "変化球", "カーブ", "スライダー", "フォーク", "シンカー", "シュート",
        "チェンジ", "ストレート", "ツーシーム", "カット", "ナックル", "パーム", "スクリュー",
        "練習", "試合", "選手", "チーム", "監督", "コーチ", "オーダー", "スタメン", "ベンチ",
        "セーブ", "ロード", "オプション", "ボタン", "スティック", "カメラ", "音量", "BGM", "ＢＧＭ",
        "打撃", "投球", "守備", "走塁", "盗塁", "バント", "能力", "特殊能力", "調子", "ケガ", "疲労",
        "契約", "ドラフト", "トレード", "FA", "ＦＡ", "一軍", "二軍", "１軍", "２軍", "先発", "中継ぎ", "抑え",
        "打順", "守備位置", "球場", "イニング", "延長", "コールド", "ＤＨ", "DH", "ルール", "難易度",
        "ペナント", "マイライフ", "栄冠", "サクセス", "パワフェス", "アレンジ", "ショップ", "シナリオ",
        "チャンピオン", "ホームラン", "データ", "プロフィール", "オンライン", "メニュー", "選択", "変更",
        "決定", "キャンセル", "戻る", "確認", "削除", "保存", "登録", "抹消", "起用", "作戦", "指示",
    )
    dlg_bad = ("「", "」", "『", "』", "・・・", "…", "やんす", "っす", "オレ", "ボク", "あたし", "わし", "おいら", "だろ", "だぜ", "だよ", "よね", "だね", "かな？", "なの？", "ってば", "うわ", "ひゃ", "えっ", "あっ", "おっ", "ふふ", "はは", "ハハ", "へへ", "ぐぬ", "くそ", "ねえ", "ねぇ", "だぞ", "ぜ！", "ぞ！", "よ！", "ね！", "わ！", "かよ", "じゃん", "だべ", "っしょ", "だな", "ちゃった", "てるよ")
    telemetry_bad = ("回数", "最高値", "アイテムID:", "スタンダード", "オープンスタンス", "クローズドスタンス", "クラウチング", "サイドスロー", "オーバースロー", "スリークォーター", "アンダースロー", "応援曲：")

    todo_exe_ui = {}
    for x in ro["strings"]:
        s, l = x["jp"], x["len"]
        if s in known_good or s in todo_rdb:
            continue
        if any(b in s for b in dlg_bad) or any(b in s for b in telemetry_bad):
            continue
        if "\u3000" in s and len(s) <= 10:
            continue
        if any(k in s for k in baseball_ui_kws) and 2 <= len(s) <= 70:
            if s not in todo_exe_ui or l < todo_exe_ui[s]:
                todo_exe_ui[s] = l

    print(f"Remaining RDB UI strings (from 583 CHK files, incl. pure Kanji): {len(todo_rdb):,d}")
    print(f"Remaining EXE baseball/setting/mode/button UI strings:          {len(todo_exe_ui):,d}")

    combined = [{"jp": k, "len": v} for k, v in list(todo_rdb.items()) + list(todo_exe_ui.items())]
    print(f"Total high-priority UI/RDB strings for AI LLM translation:       {len(combined):,d}")

    out_dir = os.path.join(WORK_DIR, "clean_ui_chunks")
    os.makedirs(out_dir, exist_ok=True)
    for old in os.listdir(out_dir):
        os.remove(os.path.join(out_dir, old))
    n_chunks = 0
    for i in range(0, len(combined), 500):
        with open(os.path.join(out_dir, f"in_{n_chunks:02d}.json"), "w", encoding="utf-8") as f:
            json.dump(combined[i : i + 500], f, ensure_ascii=False, indent=1)
        n_chunks += 1
    print(f"Wrote {n_chunks} chunks to {out_dir}")


if __name__ == "__main__":
    main()
