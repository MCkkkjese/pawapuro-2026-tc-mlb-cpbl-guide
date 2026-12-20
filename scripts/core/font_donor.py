"""字庫「借位」方案（實況野球 2026 UNCDFONT）

為什麼不擴充字庫：把 UNCDFONT 記錄從 3816 擴到 5291 之後，遊戲內「字碼 >= 0x8000 的字」全部查不到（顯示成〓，
連日文字庫原本就有的 超/越/角/色/集/育/自/選/！ 也壞）。引擎的查字結構尚未逆向清楚，所以不改記錄表、不改字數，
只把字模（4bpp 位圖）重畫進既有的字槽（與先前能正常顯示選手名的做法相同）。

分配順序：
 1. 新舊字形對應（戰→戦、來→来…）：直接重畫該日文新字體的槽（同一個字，日文那一份也只是變成舊字形，無害）
 2. 其餘缺字按「繁中使用頻率」由高到低，依序佔用「日文未翻譯文字裡最少用到」的漢字槽
 3. 仍沒有槽位的字（若有）→ 改用最接近且字庫有的字，絕不使用・
輸出：remap（繁中字→實際寫入的字碼）、並回傳已改寫的 COMMON_FONT.CHK / G2D_FONT.CHK 本體
"""
import collections
import json
import os
import re
import struct

from PIL import ImageFont

import font_patch

WORK = os.path.dirname(os.path.abspath(__file__))
OPENCC_DICT = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/tools/tex_venv/lib/python3.13/site-packages/opencc/dictionary/JPVariants.txt"
PINGFANG = "/System/Library/AssetsV2/com_apple_MobileAsset_Font8/86ba2c91f017a3749571a82f2c6d890ac7ffb2fb.asset/AssetData/PingFang.ttc"
PF_INDEX_MEDIUM = 6   # PingFang TC Medium


def _tc2jp():
    d = {}
    if os.path.exists(OPENCC_DICT):
        for ln in open(OPENCC_DICT, encoding="utf-8"):
            p = ln.rstrip("\n").split("\t")
            if len(p) >= 2 and len(p[0]) == 1:
                for v in p[1].split(" "):
                    if len(v) == 1:
                        d[p[0]] = v
                        break
    return d


def _parse_fonts(body):
    """回傳 [(UNCDFONT 起點, cnt, w, h, {cp:(rec_pos, bitmap_off)})]"""
    out = []
    pos = 0
    while True:
        pos = body.find(b"UNCDFONT", pos)
        if pos == -1:
            break
        cnt, w, h = struct.unpack_from("<III", body, pos + 16)
        recs = {}
        for k in range(cnt):
            cp, o, m = struct.unpack_from("<III", body, pos + 32 + k * 12)
            recs[cp] = (pos + 32 + k * 12, o)
        out.append((pos, cnt, w, h, recs))
        pos += 8
    return out


def _jp_usage(all_trans):
    """日文仍未翻譯的字串裡，各漢字出現次數（決定哪些日文漢字槽可以讓出）"""
    used = collections.Counter()
    ro = json.load(open(os.path.join(WORK, "rodata_jp_all.json"), encoding="utf-8"))
    for x in ro["strings"]:
        if x["jp"] not in all_trans:
            for c in x["jp"]:
                if 0x4E00 <= ord(c) <= 0x9FFF:
                    used[c] += 1
    sp = os.path.join(WORK, "rdb_text_scan_v3.json")
    if os.path.exists(sp):
        scan = json.load(open(sp, encoding="utf-8"))
        for n, lst in scan.items():
            if n.startswith(("SEN_", "NAME_DIC")):
                continue
            for it in lst:
                if it["jp"] not in all_trans and re.search(r"[぀-ヿ]", it["jp"]):
                    for c in it["jp"]:
                        if 0x4E00 <= ord(c) <= 0x9FFF:
                            used[c] += 1
    return used


def build_full_fonts(rdi, all_trans, wbc_json, remap_json, extra_pairs=None):
    """字庫正確擴充：把所有缺的繁中字加進 UNCDFONT（記錄依字碼插入、特殊記錄 IVS 指標同步位移、位圖位移同步）。
    詳見 font_expand.py。remap 為空（文字直接使用真實字碼）。"""
    import font_expand
    _, cf_body = rdi.read_chk("COMMON_FONT.CHK")
    _, gf_body = rdi.read_chk("G2D_FONT.CHK")
    first = _parse_fonts(cf_body)[0]
    native = set(first[4].keys())
    tc_freq = collections.Counter()
    for v in all_trans.values():
        for c in v:
            if 0x4E00 <= ord(c) <= 0x9FFF:
                tc_freq[c] += 1
    if os.path.exists(wbc_json):
        for _, full_n, disp_n, sur_n in json.load(open(wbc_json, encoding="utf-8")):
            for c in full_n + disp_n + sur_n:
                if 0x4E00 <= ord(c) <= 0x9FFF:
                    tc_freq[c] += 100
    missing = sorted([c for c in tc_freq if ord(c) not in native], key=lambda c: ord(c))
    print(f"Distinct CJK chars in all translations: {len(tc_freq):,d} | Missing from native font: {len(missing):,d}", flush=True)

    sizes = {56: 46, 50: 41, 44: 36}
    fonts = {w: ImageFont.truetype(PINGFANG, px, index=PF_INDEX_MEDIUM) for w, px in sizes.items()}
    # 先確認字型真的有這些字（沒有的話會畫成空白/豆腐）
    f = fonts[56]
    nofont = [c for c in missing if f.getmask(c).getbbox() is None]
    remap = {}
    if nofont:
        # 譯文裡混進的簡體字/怪字：PingFang TC 沒有 → 以 OpenCC 簡→繁 對照改成正字；對不到的記錄並略過
        s2t = {}
        stp = os.path.join(os.path.dirname(OPENCC_DICT), "STCharacters.txt")
        if os.path.exists(stp):
            for ln in open(stp, encoding="utf-8"):
                q = ln.rstrip("\n").split("\t")
                if len(q) >= 2 and len(q[0]) == 1:
                    s2t[q[0]] = q[1].split(" ")[0]
        for c in nofont:
            t = s2t.get(c)
            if t and len(t) == 1 and f.getmask(t).getbbox() is not None:
                remap[c] = t
                if ord(t) not in native and t not in missing:
                    missing.append(t)
            else:
                print(f"  ! 無法顯示的字 {c!r} (U+{ord(c):04X})，改為「？」", flush=True)
                remap[c] = "？"
        missing = sorted([c for c in missing if c not in nofont], key=lambda c: ord(c))
        print(f"  fixed non-TC chars via remap: {remap}", flush=True)

    def render(ch, w, h):
        return font_patch.render_4bpp_glyph(ch, w, h, fonts[w])

    add = {56: missing, 50: missing, 44: missing}
    cf_new = font_expand.rebuild(cf_body, add, render)
    gf_new = font_expand.rebuild(gf_body, add, render)
    # 自我檢查：舊字位圖不變、特殊記錄指標正確、一般記錄遞增
    for label, old, new in (("COMMON_FONT.CHK", cf_body, cf_new), ("G2D_FONT.CHK", gf_body, gf_new)):
        o = _parse_fonts(old); n = _parse_fonts(new)
        assert len(o) == len(n)
        for (po, *_), (pn, *_) in zip(o, n):
            font_expand.selfcheck(old[po:], new[pn:], missing)
        print(f"  Expanded {label}: +{len(missing):,d} glyphs in {len(n)} UNCDFONT block(s), self-check OK", flush=True)
    with open(remap_json, "w", encoding="utf-8") as fh:
        json.dump(remap, fh, ensure_ascii=False, indent=1)
    return remap, cf_new, gf_new
