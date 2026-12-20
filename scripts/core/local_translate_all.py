#!/usr/bin/env python3
"""
100% Local, Offline, Zero-Rate-Limit Japanese -> Traditional Chinese translator
running on Apple M4 via CTranslate2 int8 (NLLB-200-distilled-600M jpn_Jpan -> zho_Hant).
All models and caches live exclusively on the external hard drive.
"""
import json
import os
import re
import time

TOOLS_DIR = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/tools"
os.environ["HF_HOME"] = os.path.join(TOOLS_DIR, "hf_cache")
os.environ["TMPDIR"] = os.path.join(TOOLS_DIR, "tmp")

import ctranslate2
import sentencepiece as spm
from huggingface_hub import hf_hub_download, snapshot_download

WORK_DIR = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/work"
RODATA_JSON = os.path.join(WORK_DIR, "rodata_jp_all.json")
TRANS_UI_JSON = os.path.join(WORK_DIR, "translations_zhtw.json")
TRANS_RDB_JSON = os.path.join(WORK_DIR, "rdb_translations_zhtw.json")
AUTO_JSONL = os.path.join(WORK_DIR, "translations_auto_zhtw.jsonl")

KEEP_JP_RE = re.compile(
    r"^(スタンダード|オープンスタンス|クローズドスタンス|クラウチング|一本足|振り子|神主|"
    r"オーバースロー|スリークォーター|サイドスロー|アンダースロー|トルネード|ワインドアップ|"
    r"セットポジション|バスター|打撃音|応援曲：|「[^「」]{1,16}\u3000[^「」]{1,16}」の$)"
)
TOKEN_RE = re.compile(r"(<[^<>]{1,40}>|%[-+0-9.#*]*[sdifuxXoeg%])")

TW_FIXES = [
    ("錦旗賽", "季賽"), ("錦旗比賽", "季賽"), ("錦旗", "季賽"),
    ("我的生活", "生涯模式"), ("榮冠九", "榮冠九人"),
    ("戰鬥模式", "對戰模式"), ("匹配設定", "比賽設定"),
    ("保存數據", "存檔資料"), ("自動保存", "自動存檔"), ("加載", "讀取"),
    ("本壘打", "全壘打"), ("擊球手", "打者"), ("跑步者", "跑者"), ("跑壘員", "跑者"),
    ("觸擊球", "短打"), ("四個球", "保送"), ("四壞球", "保送"), ("三振出局", "三振"),
    ("滑塊", "滑球"), ("沉沒者", "伸卡球"), ("曲線球", "曲球"),
    ("併殺", "雙殺"), ("設置", "設定"), ("默認", "預設"),
    ("數據", "資料"), ("文件", "檔案"), ("信息", "資訊"),
    ("屏幕", "畫面"), ("菜單", "選單"), ("手柄", "手把"),
    ("經理", "監督"), ("體育場", "球場"), ("軟件", "軟體"), ("硬件", "硬體"),
    ("網絡", "網路"), ("聯機", "連線"), ("在線", "線上"), ("離線", "離線"),
    ("支持", "支援"),
]


def load_model():
    print("Downloading/loading NLLB-200-distilled-600M-ct2-int8 on external drive...", flush=True)
    model_dir = snapshot_download(
        repo_id="JustFrederik/nllb-200-distilled-600M-ct2-int8",
        cache_dir=os.path.join(TOOLS_DIR, "hf_cache"),
    )
    sp_path = os.path.join(model_dir, "sentencepiece.bpe.model")
    if not os.path.exists(sp_path):
        sp_path = hf_hub_download(
            repo_id="facebook/nllb-200-distilled-600M",
            filename="sentencepiece.bpe.model",
            cache_dir=os.path.join(TOOLS_DIR, "hf_cache"),
        )
    sp = spm.SentencePieceProcessor()
    sp.load(sp_path)
    translator = ctranslate2.Translator(
        model_dir,
        device="cpu",
        compute_type="int8",
        inter_threads=4,
        intra_threads=2,
    )
    print("Model loaded successfully!", flush=True)
    return sp, translator


def protect(s: str):
    toks = []
    def repl(m):
        i = len(toks)
        toks.append(m.group(0))
        return f" X{i}X "
    s2 = TOKEN_RE.sub(repl, s.replace("\r", ""))
    return s2, toks


def restore(s: str, toks: list[str]) -> str:
    for i, t in enumerate(toks):
        s = re.sub(rf"\s*X\s*{i}\s*X\s*", lambda _: t, s, flags=re.IGNORECASE)
    for old, new in TW_FIXES:
        if old in s:
            s = s.replace(old, new)
    return s.strip()


def main():
    ro = json.load(open(RODATA_JSON, encoding="utf-8"))
    done = set()
    for p in (TRANS_UI_JSON, TRANS_RDB_JSON):
        if os.path.exists(p):
            done.update(json.load(open(p, encoding="utf-8")).keys())
    if os.path.exists(AUTO_JSONL):
        with open(AUTO_JSONL, encoding="utf-8") as f:
            for line in f:
                try:
                    done.add(json.loads(line)[0])
                except Exception:
                    pass

    todo_map = {}
    for x in ro["strings"]:
        s, l = x["jp"], x["len"]
        if s in done:
            continue
        if KEEP_JP_RE.search(s):
            continue
        if "\u3000" in s and len(s) <= 10 and not any(c in s for c in "。、！？：%()（）"):
            continue
        if s not in todo_map or l < todo_map[s]:
            todo_map[s] = l

    # Sort by length for optimal CTranslate2 padding efficiency!
    todo = sorted(todo_map.items(), key=lambda kv: len(kv[0]))
    print(f"Already done: {len(done):,d} | Remaining for local M4 NLLB-200: {len(todo):,d}", flush=True)
    if not todo:
        return

    sp, translator = load_model()

    # Translate line-by-line while preserving newlines
    t0 = time.time()
    saved = 0
    BATCH = 256
    with open(AUTO_JSONL, "a", encoding="utf-8") as fout:
        for start in range(0, len(todo), BATCH):
            chunk = todo[start : start + BATCH]
            # Flatten multiline strings into individual segments for clean translation
            seg_sources = []
            meta = []  # (jp, olen, toks, seg_start, seg_count)
            for jp, olen in chunk:
                p, toks = protect(jp)
                parts = p.split("\n")
                s0 = len(seg_sources)
                for pt in parts:
                    seg_sources.append(["jpn_Jpan"] + sp.encode(pt, out_type=str) + ["</s>"])
                meta.append((jp, olen, toks, s0, len(parts)))

            results = translator.translate_batch(
                seg_sources,
                target_prefix=[["zho_Hant"]] * len(seg_sources),
                beam_size=1,
                max_decoding_length=160,
                max_batch_size=128,
                batch_type="examples",
            )

            decoded = []
            for r in results:
                hyp = r.hypotheses[0]
                if hyp and hyp[0] == "zho_Hant":
                    hyp = hyp[1:]
                decoded.append(sp.decode(hyp))

            for jp, olen, toks, s0, cnt in meta:
                zh_raw = "\n".join(decoded[s0 : s0 + cnt])
                zh = restore(zh_raw, toks)
                while len(zh.encode("utf-8")) > olen and len(zh) > 1:
                    zh = zh[:-1]
                if zh and len(zh.encode("utf-8")) <= olen:
                    fout.write(json.dumps([jp, zh], ensure_ascii=False) + "\n")
                    saved += 1

            if (start // BATCH) % 10 == 0 or start + BATCH >= len(todo):
                fout.flush()
                el = time.time() - t0
                rate = saved / max(el, 0.1)
                eta = (len(todo) - (start + len(chunk))) / max(rate, 1.0)
                print(
                    f"  [{start + len(chunk):,d}/{len(todo):,d}] saved={saved:,d} ({rate:.1f} strs/s, elapsed={el:.0f}s, ETA={eta/60:.1f}m)",
                    flush=True,
                )

    print(f"ALL LOCAL TRANSLATION COMPLETE! Newly saved: {saved:,d} in {(time.time()-t0)/60:.1f} min", flush=True)


if __name__ == "__main__":
    main()
