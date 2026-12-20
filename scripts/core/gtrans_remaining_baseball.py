#!/usr/bin/env python3
"""
零 AI Token 補完剩餘日文字串：
- 保留 phase4_done/ 中已完成的 86,000 條高品質 AI 繁中翻譯
- 其餘 ~71,316 條使用免費 Google Translate (ja -> zh-TW) 批次翻譯
- 套用完整「台灣棒球術語庫（前後置校正）」＋ 繁體字淨化，確保棒球名詞道地且零亂碼
- 最終合併輸出至 phase4_translations_zhtw.json
"""
import concurrent.futures
import json
import os
import re
import subprocess
import time
import urllib.parse

WORK_DIR = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/work"
CHUNK_DIR = os.path.join(WORK_DIR, "phase4_chunks")
DONE_DIR = os.path.join(WORK_DIR, "phase4_done")
GTRANS_CACHE = os.path.join(WORK_DIR, "phase4_gtrans_done.json")
OUT_FINAL = os.path.join(WORK_DIR, "phase4_translations_zhtw.json")

# 台灣棒球術語庫：翻譯前先把最常被機翻錯的日文棒球專有名詞換成繁中（或明確詞彙），避免 Google 翻成「滑塊/叉子/我的生活」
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
    ("三振", "三振"),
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
    ("安打", "安打"),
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
    ("でやんす", "的說"),
]

# 翻譯後校正（修正 Google Translate 常見台灣棒球用語差異與英文誤翻）
POST_FIX = [
    ("我的生活", "生涯模式"),
    ("滑塊", "滑球"),
    ("叉子", "指叉球"),
    ("本壘打", "全壘打"),
    ("擊球手", "打者"),
    ("擊球率", "打擊率"),
    ("投球手", "投手"),
    ("接球手", "捕手"),
    ("雙殺打", "雙殺打"),
    ("保送球", "保送"),
    ("犧牲飛球", "高飛犧牲打"),
    ("犧牲短打", "犧牲觸擊"),
    ("熱身比賽", "熱身賽"),
    ("選秀大會", "選秀會"),
    ("全明星賽", "明星賽"),
    ("WHO？", "誰？"),
    ("WHO?", "誰？"),
    ("什麼？", "什麼？"),
    ("俱樂部", "社團"),
    ("棒球隊", "棒球隊"),
    ("棒球部", "棒球隊"),
    ("棒球俱樂部", "棒球隊"),
    ("監督", "總教練"),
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
    ("比賽記錄", "比賽紀錄"),
    ("球員", "球員"),
    ("隊伍", "球隊"),
]

# 保護格式化控制碼不被 Google Translate 拆壞
FMT_RE = re.compile(r"(%[0-9.\-+]*[sdfoxXu]|\\[nr]|\\x[0-9a-fA-F]{2})")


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
    """Translate a list of single-line strings via Google Translate (curl POST)."""
    joined = "\n".join(lines)
    url = "https://translate.googleapis.com/translate_a/single?client=gtx&sl=ja&tl=zh-TW&dt=t"
    res = subprocess.check_output(
        ["curl", "-sS", "--max-time", "20", "-X", "POST", "--data-urlencode", f"q={joined}", url],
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

    for attempt in range(3):
        try:
            out_lines = call_gtrans(prepped)
            if len(out_lines) == len(batch):
                res = {}
                for orig, tr, toks in zip(batch, out_lines, toks_list):
                    val = restore_text(tr.replace("⏎", "\n"), toks)
                    res[orig] = val
                return res
            # Line count mismatch -> split in half recursively
            if len(batch) > 1:
                mid = len(batch) // 2
                d1 = translate_batch(batch[:mid])
                d2 = translate_batch(batch[mid:])
                d1.update(d2)
                return d1
            else:
                val = restore_text("".join(out_lines).replace("⏎", "\n"), toks_list[0])
                return {batch[0]: val}
        except Exception:
            time.sleep(0.6 * (attempt + 1))
    # Fallback: glossary-only
    return {orig: restore_text(p.replace("⏎", "\n"), toks) for orig, p, toks in zip(batch, prepped, toks_list)}


def main():
    t0 = time.time()
    # 1. Load AI-translated phase4_done
    ai_done = {}
    for fn in sorted(os.listdir(DONE_DIR)):
        if fn.endswith(".json"):
            ai_done.update(json.load(open(os.path.join(DONE_DIR, fn), encoding="utf-8")))
    print(f"Loaded AI phase4_done: {len(ai_done):,d}", flush=True)

    # 2. Load existing gtrans cache if any
    gcache = {}
    if os.path.exists(GTRANS_CACHE):
        gcache = json.load(open(GTRANS_CACHE, encoding="utf-8"))
        print(f"Loaded existing gtrans cache: {len(gcache):,d}", flush=True)

    # 3. Collect remaining untranslated strings
    todo = []
    seen = set()
    for fn in sorted(os.listdir(CHUNK_DIR)):
        if fn.endswith(".json"):
            for it in json.load(open(os.path.join(CHUNK_DIR, fn), encoding="utf-8")):
                jp = it["jp"]
                if jp not in ai_done and jp not in gcache and jp not in seen:
                    seen.add(jp)
                    todo.append(jp)
    print(f"Remaining to Google-Translate + Baseball Glossary: {len(todo):,d}", flush=True)

    # Pack into batches of ~60 strings (keeping payload < 2500 chars)
    batches = []
    cur = []
    cur_len = 0
    for s in todo:
        if cur and (len(cur) >= 60 or cur_len + len(s) > 2200):
            batches.append(cur)
            cur = []
            cur_len = 0
        cur.append(s)
        cur_len += len(s) + 1
    if cur:
        batches.append(cur)
    print(f"Created {len(batches):,d} HTTP batches (10 concurrent workers)", flush=True)

    done_batches = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
        futs = [ex.submit(translate_batch, b) for b in batches]
        for fut in concurrent.futures.as_completed(futs):
            gcache.update(fut.result())
            done_batches += 1
            if done_batches % 100 == 0 or done_batches == len(batches):
                with open(GTRANS_CACHE, "w", encoding="utf-8") as f:
                    json.dump(gcache, f, ensure_ascii=False)
                print(f"  Progress: {done_batches:,d}/{len(batches):,d} batches ({len(gcache):,d} translated, {time.time()-t0:.1f}s)", flush=True)

    # 4. Merge gcache (lower priority) + ai_done (higher priority) -> phase4_translations_zhtw.json
    final_map = {}
    final_map.update(gcache)
    final_map.update(ai_done)
    with open(OUT_FINAL, "w", encoding="utf-8") as f:
        json.dump(final_map, f, ensure_ascii=False)
    print(f"DONE! Wrote {len(final_map):,d} total phase4 translations to {OUT_FINAL} in {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
