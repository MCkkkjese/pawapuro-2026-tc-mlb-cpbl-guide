#!/usr/bin/env python3
"""
High-speed concurrent ja -> zh-TW batch translator for all remaining exefs/main strings.
- Protects printf/control tokens (%s, %d, %.1f, <RGB ...>, <DC>, \n) during translation.
- Applies Taiwan baseball terminology post-processing.
- Enforces UTF-8 byte length <= original length.
- Saves progress incrementally to translations_auto_zhtw.jsonl (100% resumable).
"""
import concurrent.futures
import json
import os
import re
import subprocess
import time

WORK_DIR = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/work"
RODATA_JSON = os.path.join(WORK_DIR, "rodata_jp_all.json")
TRANS_JSON = os.path.join(WORK_DIR, "translations_zhtw.json")
AUTO_JSONL = os.path.join(WORK_DIR, "translations_auto_zhtw.jsonl")

KEEP_JP_RE = re.compile(
    r"^(スタンダード|オープンスタンス|クローズドスタンス|クラウチング|一本足|振り子|神主|"
    r"オーバースロー|スリークォーター|サイドスロー|アンダースロー|トルネード|ワインドアップ|"
    r"セットポジション|バスター|打撃音|応援曲：|「[^「」]{1,16}\u3000[^「」]{1,16}」の$)"
)

TOKEN_RE = re.compile(r"(<[^<>]{1,40}>|%[-+0-9.#*]*[sdifuxXoeg%])")

# Taiwan baseball terminology fixes (post-processing)
TW_FIXES = [
    ("錦旗賽", "季賽"), ("錦旗比賽", "季賽"), ("錦旗", "季賽"),
    ("我的生活", "生涯模式"), ("榮冠九", "榮冠九人"), ("冠九", "榮冠九人"),
    ("戰鬥模式", "對戰模式"), ("匹配設定", "比賽設定"), ("更改匹配", "變更比賽"),
    ("保存數據", "存檔資料"), ("保存資料", "存檔資料"), ("存儲數據", "存檔資料"),
    ("自動保存", "自動存檔"), ("加載", "讀取"), ("正在加載", "正在讀取"),
    ("本壘打", "全壘打"), ("安打率", "打擊率"), ("擊球率", "打擊率"),
    ("擊球手", "打者"), ("打擊手", "打者"), ("跑步者", "跑者"), ("跑壘員", "跑者"),
    ("觸擊球", "短打"), ("犧牲觸擊", "犧牲短打"),
    ("四個球", "保送"), ("四壞球", "保送"), ("三振出局", "三振"),
    ("滑塊", "滑球"), ("叉子", "指叉球"), ("指叉", "指叉球"),
    ("沉沒者", "伸卡球"), ("變速箱", "變速球"), ("曲線球", "曲球"),
    ("卡特球", "卡特球"), ("切球", "卡特球"),
    ("雙殺打", "雙殺"), ("併殺", "雙殺"),
    ("體力值", "體力"), ("耐力", "體力"), ("控制力", "控球"),
    ("設置", "設定"), ("選項", "設定"), ("默認", "預設"), ("取消", "取消"),
    ("確認", "確認"), ("數據", "資料"), ("文件", "檔案"), ("信息", "資訊"),
    ("顯示器", "畫面"), ("屏幕", "畫面"), ("菜單", "選單"), ("主菜單", "主選單"),
    ("玩家", "玩家"), ("控制器", "手把"), ("手柄", "手把"),
    ("經理", "監督"), ("主教練", "總教練"), ("體育場", "球場"),
    ("遊戲結束", "比賽結束"), ("延長賽", "延長賽"),
    ("球季", "賽季"), ("季後賽", "季後賽"),
    ("實況力量棒球", "實況野球"), ("力量專業", "實況野球"), ("帕瓦普羅", "實況野球"),
    ("力量節", "實況慶典"), ("成功模式", "成功模式"),
    ("軟體", "軟體"), ("硬體", "硬體"), ("網路", "網路"), ("聯機", "連線"),
    ("線上", "線上"), ("離線", "離線"), ("更新", "更新"),
    ("支援", "支援"), ("支持", "支援"), ("啟動", "啟動"), ("關閉", "關閉"),
]


def protect_tokens(s: str):
    tokens = []
    def repl(m):
        idx = len(tokens)
        tokens.append(m.group(0))
        return f"@@{idx}@@"
    # Also replace newlines with a separator token so batch line alignment never breaks!
    s2 = s.replace("\r", "").replace("\n", "@@NL@@")
    s2 = TOKEN_RE.sub(repl, s2)
    return s2, tokens


def restore_tokens(s: str, tokens: list[str]) -> str:
    # Fix spaces Google Translate sometimes inserts around @@...@@
    s = re.sub(r"@@\s*NL\s*@@", "\n", s, flags=re.IGNORECASE)
    for idx, tok in enumerate(tokens):
        s = re.sub(rf"@@\s*{idx}\s*@@", lambda _: tok, s)
    # Remove any stray @@ markers if corrupted
    s = re.sub(r"@@\s*\d+\s*@@", "", s)
    for old, new in TW_FIXES:
        if old in s:
            s = s.replace(old, new)
    return s.strip()


def translate_batch(batch_items):
    """Translate a list of (jp, orig_len) tuples using a single curl POST."""
    protected = []
    tok_lists = []
    for jp, _ in batch_items:
        p, toks = protect_tokens(jp)
        protected.append(p)
        tok_lists.append(toks)

    payload = "\n".join(protected)
    url = "https://translate.googleapis.com/translate_a/single?client=gtx&sl=ja&tl=zh-TW&dt=t"
    for attempt in range(4):
        try:
            out = subprocess.check_output(
                ["curl", "-sS", "--max-time", "20", "-X", "POST", "--data-urlencode", "q=" + payload, url],
                stderr=subprocess.DEVNULL,
            )
            data = json.loads(out.decode("utf-8"))
            joined = "".join(seg[0] for seg in data[0] if seg and seg[0])
            lines = joined.split("\n")
            if len(lines) == len(batch_items):
                res = []
                for (jp, olen), zh_raw, toks in zip(batch_items, lines, tok_lists):
                    zh = restore_tokens(zh_raw, toks)
                    # Enforce UTF-8 byte length <= orig_len
                    while len(zh.encode("utf-8")) > olen and len(zh) > 1:
                        zh = zh[:-1]
                    if zh and zh != jp and len(zh.encode("utf-8")) <= olen:
                        res.append((jp, zh))
                return res
            else:
                # Line count mismatch -> split batch in half and retry!
                if len(batch_items) > 1:
                    mid = len(batch_items) // 2
                    return translate_batch(batch_items[:mid]) + translate_batch(batch_items[mid:])
                return []
        except Exception:
            time.sleep(1.0 * (attempt + 1))
    return []


def main():
    ro = json.load(open(RODATA_JSON, encoding="utf-8"))
    existing = json.load(open(TRANS_JSON, encoding="utf-8")) if os.path.exists(TRANS_JSON) else {}
    done = set(existing.keys())

    if os.path.exists(AUTO_JSONL):
        with open(AUTO_JSONL, encoding="utf-8") as f:
            for line in f:
                try:
                    k = json.loads(line)[0]
                    done.add(k)
                except Exception:
                    pass

    # Collect unique remaining strings
    todo_map = {}
    for x in ro["strings"]:
        s = x["jp"]
        l = x["len"]
        if s in done:
            continue
        if KEEP_JP_RE.search(s):
            continue
        if "\u3000" in s and len(s) <= 10 and not any(c in s for c in "。、！？：%()（）"):
            continue
        if s not in todo_map or l < todo_map[s]:
            todo_map[s] = l

    todo = list(todo_map.items())
    print(f"Already done: {len(done):,d} | Remaining to auto-translate: {len(todo):,d}", flush=True)
    if not todo:
        return

    # Pack into batches of ~3,500 chars (~60-100 strings each)
    batches = []
    cur = []
    cur_chars = 0
    for jp, olen in todo:
        if cur and (cur_chars + len(jp) > 3200 or len(cur) >= 80):
            batches.append(cur)
            cur = []
            cur_chars = 0
        cur.append((jp, olen))
        cur_chars += len(jp) + 2
    if cur:
        batches.append(cur)

    print(f"Total batches: {len(batches):,d} (running 10 concurrent workers)...", flush=True)
    t0 = time.time()
    saved = 0
    completed_batches = 0

    with open(AUTO_JSONL, "a", encoding="utf-8") as fout:
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
            futs = [ex.submit(translate_batch, b) for b in batches]
            for fut in concurrent.futures.as_completed(futs):
                completed_batches += 1
                pairs = fut.result()
                for jp, zh in pairs:
                    fout.write(json.dumps([jp, zh], ensure_ascii=False) + "\n")
                    saved += 1
                if completed_batches % 50 == 0 or completed_batches == len(batches):
                    fout.flush()
                    el = time.time() - t0
                    rate = saved / max(el, 0.1)
                    print(
                        f"  [{completed_batches}/{len(batches)}] saved={saved:,d} ({rate:.0f} strs/s, elapsed={el:.0f}s)",
                        flush=True,
                    )

    print(f"DONE! Total newly auto-translated: {saved:,d} in {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
