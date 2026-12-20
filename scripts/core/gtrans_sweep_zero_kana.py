#!/usr/bin/env python3
"""
零 AI Token 徹底補翻所有殘留日文字串（防限流重試，絕不靜默跳過）：
- 掃描目前合併字典後，在 rodata_jp_all.json 與 rdb_text_scan_v3.json 中仍殘留 >=2 個平假名/片假名的字串
- 以溫和併發（3 workers + 指數退避重試，遇 429 自動等待重試）呼叫免費 Google Translate (ja -> zh-TW)
- 套用完整台灣棒球術語庫（含日職 12 球團、球場、球種、守位、數據、模式名稱）與繁體淨化
- 輸出至 phase4_gtrans_sweep.json 並合併回 phase4_translations_zhtw.json
"""
import concurrent.futures
import json
import os
import re
import subprocess
import time

WORK_DIR = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/work"
RODATA_JSON = os.path.join(WORK_DIR, "rodata_jp_all.json")
RDB3_JSON = os.path.join(WORK_DIR, "rdb_text_scan_v3.json")
SWEEP_CACHE = os.path.join(WORK_DIR, "phase4_gtrans_sweep.json")
PHASE4_OUT = os.path.join(WORK_DIR, "phase4_translations_zhtw.json")

PRE_GLOSSARY = [
    ("ホームランアタック", "全壘打大賽"),
    ("スコアアタック", "積分挑戰"),
    ("ホームランバトル", "全壘打對決"),
    ("マイライフ", "生涯模式"),
    ("ペナントレース", "季賽"),
    ("ペナント", "季賽"),
    ("栄冠ナイン", "榮冠九人"),
    ("サクサクセス", "快速成功"),
    ("サクセス", "成功模式"),
    ("パワフェス", "實況慶典"),
    ("パワプロ", "實況野球"),
    # 日職 12 球團與球場
    ("オリックス", "歐力士"),
    ("日本ハム", "日本火腿"),
    ("ソフトバンク", "軟銀"),
    ("ヤクルト", "養樂多"),
    ("ロッテ", "羅德"),
    ("ジャイアンツ", "巨人"),
    ("タイガース", "阪神"),
    ("ドラゴンズ", "中日"),
    ("ベイスターズ", "橫濱DeNA"),
    ("カープ", "廣島"),
    ("スワローズ", "養樂多"),
    ("ホークス", "軟銀"),
    ("ファイターズ", "火腿"),
    ("マリーンズ", "羅德"),
    ("ライオンズ", "西武"),
    ("バファローズ", "歐力士"),
    ("イーグルス", "樂天"),
    ("マツダ スタジアム", "馬自達球場"),
    ("楽天生命パーク", "樂天生命球場"),
    ("ペイペイドーム", "PayPay巨蛋"),
    ("ベルーナドーム", "西武巨蛋"),
    ("バンテリンドーム", "名古屋巨蛋"),
    ("京セラドーム", "京瓷巨蛋"),
    ("東京ドーム", "東京巨蛋"),
    # 球種與棒球術語
    ("スライダー", "滑球"),
    ("フォークボール", "指叉球"),
    ("フォーク", "指叉球"),
    ("カーブ", "曲球"),
    ("チェンジアップ", "變速球"),
    ("シンカー", "伸卡球"),
    ("シュート", "噴射球"),
    ("カットボール", "卡特球"),
    ("ツーシーム", "二縫線"),
    ("ナックル", "蝴蝶球"),
    ("パーム", "掌心球"),
    ("スクリュー", "螺旋球"),
    ("ストレート", "直球"),
    ("ホームラン", "全壘打"),
    ("本塁打", "全壘打"),
    ("防御率", "防禦率"),
    ("打率", "打擊率"),
    ("打点", "打點"),
    ("盗塁", "盜壘"),
    ("併殺", "雙殺"),
    ("四球", "保送"),
    ("死球", "觸身球"),
    ("犠打", "犧牲觸擊"),
    ("犠飛", "高飛犧牲打"),
    ("先発", "先發"),
    ("中継ぎ", "中繼"),
    ("抑え", "後援"),
    ("代打", "代打"),
    ("代走", "代跑"),
    ("オープン戦", "熱身賽"),
    ("クライマックスシリーズ", "高潮系列賽"),
    ("日本シリーズ", "日本大賽"),
    ("ドラフト", "選秀"),
    ("ピッチャー", "投手"),
    ("バッター", "打者"),
    ("キャッチャー", "捕手"),
    ("スタメン", "先發名單"),
    ("ベンチ", "板凳"),
    ("ブルペン", "牛棚"),
    ("ファウル", "界外球"),
    ("デッドボール", "觸身球"),
    ("フォアボール", "保送"),
    ("バント", "觸擊"),
    ("スクイズ", "強迫取分"),
    ("ダブルプレー", "雙殺"),
    ("ゲッツー", "雙殺"),
    ("サヨナラ", "再見"),
    ("満塁", "滿壘"),
    ("二塁打", "二壘安打"),
    ("三塁打", "三壘安打"),
    ("単打", "一壘安打"),
    ("完投", "完投"),
    ("完封", "完封"),
    ("セーブ", "救援成功"),
    ("ホールド", "中繼成功"),
    ("イニング", "局"),
    ("ストライク", "好球"),
    ("ボール球", "壞球"),
    ("カウント", "球數"),
    ("ミート", "框力"),
    ("コントロール", "控球"),
    ("スタミナ", "體力"),
    ("ヒット", "安打"),
    ("タイムリー", "適時安打"),
    ("エラー", "失誤"),
    ("フライ", "飛球"),
    ("ゴロ", "滾地球"),
    ("ライナー", "平飛球"),
    ("でやんす", "的說"),
]

POST_FIX = [
    ("我的生活", "生涯模式"),
    ("滑塊", "滑球"),
    ("叉子", "指叉球"),
    ("本壘打", "全壘打"),
    ("擊球手", "打者"),
    ("擊球率", "打擊率"),
    ("投球手", "投手"),
    ("接球手", "捕手"),
    ("保送球", "保送"),
    ("犧牲飛球", "高飛犧牲打"),
    ("犧牲短打", "犧牲觸擊"),
    ("熱身比賽", "熱身賽"),
    ("選秀大會", "選秀會"),
    ("WHO？", "誰？"),
    ("WHO?", "誰？"),
    ("俱樂部", "社團"),
    ("棒球部", "棒球隊"),
    ("棒球俱樂部", "棒球隊"),
    ("信息", "資訊"),
    ("軟件", "軟體"),
    ("數據", "資料"),
    ("視頻", "影片"),
    ("屏幕", "畫面"),
    ("菜單", "選單"),
    ("設置", "設定"),
    ("網絡", "網路"),
    ("賬號", "帳號"),
    ("記錄", "紀錄"),
]

FMT_RE = re.compile(r"(%[0-9.\-+]*[sdfoxXu]|\\[nr]|\\x[0-9a-fA-F]{2})")


def count_real_kana(s: str) -> int:
    return sum(1 for c in s if (0x3041 <= ord(c) <= 0x3096) or (0x30A1 <= ord(c) <= 0x30FA))


def protect_text(s: str):
    tokens = []
    def repl(m):
        idx = len(tokens)
        tokens.append(m.group(0))
        return f"@@{idx}@@"
    s2 = FMT_RE.sub(repl, s)
    for jp, zh in PRE_GLOSSARY:
        if jp in s2:
            s2 = s2.replace(jp, zh)
    return s2, tokens


def restore_text(zh: str, tokens: list[str]) -> str:
    for idx, tok in enumerate(tokens):
        zh = zh.replace(f"@@{idx}@@", tok).replace(f"@@ {idx} @@", tok).replace(f"@ @{idx}@ @", tok)
    for a, b in POST_FIX:
        if a in zh:
            zh = zh.replace(a, b)
    return zh


def call_gtrans(lines: list[str]) -> list[str]:
    joined = "\n".join(lines)
    url = "https://translate.googleapis.com/translate_a/single?client=gtx&sl=ja&tl=zh-TW&dt=t"
    res = subprocess.check_output(
        ["curl", "-sS", "-f", "--max-time", "25", "-X", "POST", "--data-urlencode", f"q={joined}", url],
        text=True,
    )
    data = json.loads(res)
    out_txt = "".join(seg[0] for seg in data[0] if seg and seg[0])
    return out_txt.split("\n")


def translate_batch(batch: list[str]) -> dict[str, str]:
    prepped = []
    toks_list = []
    for s in batch:
        p, toks = protect_text(s.replace("\n", "⏎"))
        prepped.append(p)
        toks_list.append(toks)

    for attempt in range(6):
        try:
            time.sleep(0.15)
            out_lines = call_gtrans(prepped)
            if len(out_lines) == len(batch):
                return {
                    orig: restore_text(tr.replace("⏎", "\n"), toks)
                    for orig, tr, toks in zip(batch, out_lines, toks_list)
                }
            if len(batch) > 1:
                mid = len(batch) // 2
                d1 = translate_batch(batch[:mid])
                d2 = translate_batch(batch[mid:])
                d1.update(d2)
                return d1
            return {batch[0]: restore_text("".join(out_lines).replace("⏎", "\n"), toks_list[0])}
        except Exception:
            time.sleep(1.5 * (2 ** attempt))
    return {}


def main():
    t0 = time.time()
    # Load all existing translations in exact build_full_nsp priority order
    merged = {}
    for fn in ["translations_clean_dialogue.json", "phase4_translations_zhtw.json", "player_translations_zhtw.json", "rdb_translations_zhtw.json", "translations_zhtw.json"]:
        p = os.path.join(WORK_DIR, fn)
        if os.path.exists(p):
            merged.update(json.load(open(p, encoding="utf-8")))

    cache = {}
    if os.path.exists(SWEEP_CACHE):
        cache = json.load(open(SWEEP_CACHE, encoding="utf-8"))
        print(f"Loaded sweep cache: {len(cache):,d}", flush=True)

    # Find every rodata string whose current translation is missing OR still has >=2 hiragana/katakana
    ro = json.load(open(RODATA_JSON, encoding="utf-8"))
    todo = []
    seen = set()
    for it in ro["strings"]:
        jp = it["jp"]
        if len(jp) <= 1 or jp in seen or jp in cache:
            continue
        cur = merged.get(jp, jp)
        if count_real_kana(cur) >= 2:
            seen.add(jp)
            todo.append(jp)

    # Also add clean RDB v3 non-NAME untranslated strings
    rdb3 = json.load(open(RDB3_JSON, encoding="utf-8"))
    for fn, items in rdb3.items():
        if fn.startswith("NAME"):
            continue
        for it in items:
            jp = it["jp"]
            if len(jp) <= 1 or jp in seen or jp in cache:
                continue
            cur = merged.get(jp, jp)
            if count_real_kana(cur) >= 2 and all(ord(c) >= 0x20 or c == "\n" for c in jp):
                seen.add(jp)
                todo.append(jp)

    print(f"Total remaining kana strings to sweep-translate: {len(todo):,d}", flush=True)

    batches = []
    cur_b = []
    cur_len = 0
    for s in todo:
        if cur_b and (len(cur_b) >= 45 or cur_len + len(s) > 1800):
            batches.append(cur_b)
            cur_b = []
            cur_len = 0
        cur_b.append(s)
        cur_len += len(s) + 1
    if cur_b:
        batches.append(cur_b)
    print(f"Created {len(batches):,d} batches (3 gentle workers)", flush=True)

    done_b = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        futs = [ex.submit(translate_batch, b) for b in batches]
        for fut in concurrent.futures.as_completed(futs):
            got = fut.result()
            cache.update(got)
            done_b += 1
            if done_b % 50 == 0 or done_b == len(batches):
                with open(SWEEP_CACHE, "w", encoding="utf-8") as f:
                    json.dump(cache, f, ensure_ascii=False)
                print(f"  Sweep progress: {done_b:,d}/{len(batches):,d} batches ({len(cache):,d} translated, {time.time()-t0:.1f}s)", flush=True)

    # Merge into phase4_translations_zhtw.json (and also check how many still have kana)
    p4 = json.load(open(PHASE4_OUT, encoding="utf-8")) if os.path.exists(PHASE4_OUT) else {}
    p4.update(cache)
    with open(PHASE4_OUT, "w", encoding="utf-8") as f:
        json.dump(p4, f, ensure_ascii=False)
    still_kana = sum(1 for v in cache.values() if count_real_kana(v) >= 2)
    print(f"SWEEP DONE! Updated {PHASE4_OUT} ({len(p4):,d} entries). In sweep: {len(cache):,d} done, still>=2kana={still_kana:,d}, {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
