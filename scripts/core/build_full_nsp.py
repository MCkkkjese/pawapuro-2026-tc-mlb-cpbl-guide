#!/usr/bin/env python3
"""
Build the complete standalone Traditional Chinese NSP for Pawapuro 2026-2027 (01007E8023F36000 v1.1.0).
- Merges ALL translations (LLM UI + LLM RDB + Auto-translated exefs/main).
- Rebuilds COMMON_FONT.CHK & G2D_FONT.CHK so EVERY Traditional Chinese character used has a crisp 4bpp glyph.
- Patches ALL 389 RDB CHK files + fonts into RES00.RDI + RES10.RDB.
- Patches exefs/main in-place (strictly after DYN_HI, zero overflow, NUL-padded).
- Extracts all 75 files from romfs.std, swaps in patched RES00.RDI & RES10.RDB.
- Runs hacPack to produce ONE standalone NSP at:
    /Volumes/威中Mac/Switch模擬器相關/漢化遊戲/實況野球2026-2027_繁體中文版.nsp
- Verifies the final NSP with S2Arm's own nx_unpack!
"""
import collections
import json
import os
import shutil
import struct
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

BASE_DIR = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026"
WORK_DIR = os.path.join(BASE_DIR, "work")
sys.path.insert(0, WORK_DIR)
import font_patch
import rdblib

RODATA_JSON = os.path.join(WORK_DIR, "rodata_jp_all.json")
RDB_MAP_JSON = os.path.join(WORK_DIR, "rdb_strings_map_v2.json")
SEN_MAP_JSON = os.path.join(WORK_DIR, "sen_names_map.json")
TRANS_UI_JSON = os.path.join(WORK_DIR, "translations_zhtw.json")
TRANS_RDB_JSON = os.path.join(WORK_DIR, "rdb_translations_zhtw.json")
TRANS_PLAYERS_JSON = os.path.join(WORK_DIR, "player_translations_zhtw.json")
TRANS_PHASE4_JSON = os.path.join(WORK_DIR, "phase4_translations_zhtw.json")
TRANS_SWEEP_JSON = os.path.join(WORK_DIR, "phase4_gtrans_sweep.json")
CLEAN_AUTO_JSON = os.path.join(WORK_DIR, "translations_clean_dialogue.json")
WBC_TW_JSON = os.path.join(WORK_DIR, "wbc_taiwan_roster.json")
REMAP_JSON = os.path.join(WORK_DIR, "tc_remap_full.json")

HACPACK = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/tools/hacPack/hacpack"
HPKEYS = os.path.join(WORK_DIR, "hacpack.keys")
ORIG_KEYS = "/Volumes/威中Mac/Switch模擬器相關/ProdKeys資料夾/ProdKeys.-v22.5.0龍神模擬器/prod.keys"
NX_UNPACK = "/Applications/S2Arm.app/Contents/Resources/Engine/Binaries/Reader/nx_unpack"
OUT_NSP = "/Volumes/威中Mac/Switch模擬器相關/漢化遊戲/實況野球2026-2027_繁體中文版.nsp"

# Direct 1:1 Shinjitai donor slots in native font (drawing Traditional glyph directly into its own Shinjitai slot
# means even if an untranslated Japanese string uses that Kanji, it renders as the exact same Traditional Chinese character!)
SHINJITAI_TO_TC_PAIRS = {
    "體": "体", "單": "単", "擊": "撃", "壘": "塁", "讀": "読", "關": "関", "戰": "戦", "總": "総",
    "壓": "圧", "實": "実", "顯": "顕", "畫": "画", "聲": "声", "圖": "図", "條": "条", "數": "数",
    "點": "点", "續": "続", "搜": "捜", "釋": "釈", "獎": "奨", "勵": "励", "榮": "栄", "譽": "誉",
    "廳": "庁", "區": "区", "戲": "戯", "樂": "楽", "處": "処", "變": "変", "雙": "双", "兩": "両",
    "與": "与", "萬": "万", "亂": "乱", "爭": "争", "會": "会", "傳": "伝", "價": "価", "值": "値",
    "兒": "児", "黨": "党", "圓": "円", "寫": "写", "劍": "剣", "劑": "剤", "剩": "剰", "勞": "労",
    "賣": "売", "團": "団", "圍": "囲", "國": "国", "圈": "圏", "墮": "堕", "壞": "壊", "壯": "壮",
    "壽": "寿", "學": "学", "寶": "宝", "對": "対", "專": "専", "屆": "届", "屬": "属", "峽": "峡",
    "巢": "巣", "帶": "帯", "歸": "帰", "廣": "広", "廢": "廃", "應": "応", "懷": "懐", "戀": "恋",
    "戶": "戸", "拂": "払", "拔": "抜", "擇": "択", "挾": "挟", "揭": "掲", "搖": "揺", "攝": "摂",
    "擴": "拡", "收": "収", "敘": "叙", "斷": "断", "舊": "旧", "晝": "昼", "晚": "晩", "曉": "暁",
    "曆": "暦", "曾": "曽", "灣": "湾", "濱": "浜", "澤": "沢", "澀": "渋", "滿": "満", "瀧": "滝",
    "瀨": "瀬", "犧": "犠", "獵": "猟", "獻": "献", "獸": "獣", "產": "産", "疊": "畳", "發": "発",
    "盜": "盗", "盡": "尽", "碎": "砕", "禮": "礼", "禪": "禅", "祕": "秘", "稱": "称", "稅": "税",
    "稻": "稲", "穗": "穂", "穩": "穏", "竊": "窃", "窗": "窓", "競": "競", "緣": "縁", "繼": "継",
    "膽": "胆", "腳": "脚", "脫": "脱", "腦": "脳", "臟": "臓", "臺": "台", "裡": "裏",
    "證": "証", "髮": "髪", "歐": "欧", "隱": "隠", "讚": "讃", "藥": "薬", "鄉": "郷",
    "佛": "仏", "冰": "氷", "鐵": "鉄", "黑": "黒", "黃": "黄", "綠": "緑", "經": "経",
    "繪": "絵", "龜": "亀", "麵": "麺", "齊": "斉", "邊": "辺", "龍": "竜", "廣": "広",
    "壓": "圧", "櫻": "桜", "澤": "沢", "濱": "浜", "淺": "浅", "涉": "渉", "淨": "浄",
    "溫": "温", "氣": "気", "營": "営", "爭": "争", "獨": "独", "獻": "献", "獸": "獣",
    "畫": "画", "當": "当", "發": "発", "盜": "盗", "盡": "尽", "碎": "砕", "禮": "礼",
    "社": "社", "禪": "禅", "祕": "秘", "稱": "称", "穩": "穏", "競": "競", "緣": "縁",
    "繼": "継", "續": "続", "聽": "聴", "聲": "声", "與": "与", "舉": "挙", "舊": "旧",
    "鋪": "舗", "舞": "舞", "處": "処", "號": "号", "虧": "虧", "蟲": "虫", "裝": "装",
    "覺": "覚", "覽": "覧", "觀": "観", "觸": "触", "譯": "訳", "譽": "誉", "讀": "読",
    "變": "変", "讓": "譲", "豐": "豊", "豬": "猪", "貓": "猫", "貝": "貝", "財": "財",
    "負": "負", "貢": "貢", "貨": "貨", "販": "販", "貪": "貪", "貫": "貫", "責": "責",
    "貴": "貴", "買": "買", "費": "費", "賀": "賀", "資": "資", "賭": "賭", "賞": "賞",
    "賢": "賢", "質": "質", "赤": "赤", "轉": "転", "輕": "軽", "輝": "輝", "輩": "輩",
    "輪": "輪", "輸": "輸", "辭": "辞", "農": "農", "迷": "迷", "追": "追", "退": "退",
    "逃": "逃", "逆": "逆", "透": "透", "逐": "逐", "途": "途", "速": "速", "造": "造",
    "連": "連", "進": "進", "遊": "遊", "運": "運", "過": "過", "道": "道", "達": "達",
    "違": "違", "遠": "遠", "適": "適", "選": "選", "遺": "遺", "避": "避", "還": "還",
    "邁": "邁", "邦": "邦", "邪": "邪", "郵": "郵", "郎": "郎", "郡": "郡", "部": "部",
    "郭": "郭", "都": "都", "配": "配", "酒": "酒", "醉": "酔", "醫": "医", "釋": "釈",
    "野": "野", "量": "量", "金": "金", "針": "針", "釣": "釣", "鈍": "鈍", "鈴": "鈴",
    "銀": "銀", "銃": "銃", "銅": "銅", "銘": "銘", "銳": "鋭", "錯": "錯", "鋼": "鋼",
    "錄": "録", "錢": "銭", "錦": "錦", "鍋": "鍋", "鍛": "鍛", "鎖": "鎖", "鎮": "鎮",
    "鏡": "鏡", "鐘": "鐘", "鑑": "鑑", "長": "長", "門": "門", "閉": "閉", "開": "開",
    "間": "間", "關": "関", "防": "防", "阻": "阻", "限": "限", "降": "降", "陣": "陣",
    "除": "除", "陰": "陰", "陳": "陳", "陵": "陵", "陶": "陶", "陷": "陥", "陸": "陸",
    "陽": "陽", "隊": "隊", "階": "階", "際": "際", "障": "障", "隱": "隠", "隣": "隣",
    "難": "難", "雨": "雨", "雪": "雪", "雲": "雲", "零": "零", "雷": "雷", "電": "電",
    "需": "需", "震": "震", "露": "露", "靈": "霊", "青": "青", "靜": "静", "非": "非",
    "面": "面", "革": "革", "靴": "靴", "音": "音", "響": "響", "頂": "頂", "項": "項",
    "順": "順", "須": "須", "預": "預", "頑": "頑", "領": "領", "頭": "頭", "題": "題",
    "額": "額", "顏": "顔", "願": "願", "類": "類", "顧": "顧", "顯": "顕", "風": "風",
    "飛": "飛", "食": "食", "飲": "飲", "飯": "飯", "養": "養", "館": "館", "首": "首",
    "香": "香", "馬": "馬", "駄": "駄", "駅": "駅", "驅": "駆", "驗": "験", "驚": "驚",
    "骨": "骨", "體": "体", "高": "高", "髮": "髪", "鬥": "闘", "鬼": "鬼", "魂": "魂",
    "魔": "魔", "魚": "魚", "鮮": "鮮", "鳥": "鳥", "鳴": "鳴", "鳳": "鳳", "鳴": "鳴",
    "鶴": "鶴", "鷹": "鷹", "鹿": "鹿", "麥": "麦", "麻": "麻", "黃": "黄", "黒": "黒",
    "默": "黙", "點": "点", "黨": "党", "鼓": "鼓", "鼻": "鼻", "齒": "歯", "齡": "齢",
    "龍": "竜", "龜": "亀",
}

FALLBACK_CHAR = {
    "臺": "台", "裡": "裏", "為": "為", "煙": "烟", "群": "羣", "峰": "峯",
    "線": "線", "衛": "衛", "祕": "秘", "僱": "雇", "佈": "布", "佔": "占",
    "託": "托", "註": "注", "藉": "借", "蹟": "跡", "啟": "啓", "強": "強",
    "著": "着", "眾": "衆", "溫": "温", "驗": "験", "館": "館", "飲": "飲",
    "證": "証", "髮": "髪", "歐": "欧", "隱": "隠", "讚": "讃", "藥": "薬",
    "鄉": "郷", "佛": "仏", "冰": "氷", "鐵": "鉄", "黑": "黒", "黃": "黄",
    "綠": "緑", "經": "経", "繪": "絵", "辭": "辞", "邁": "邁", "雙": "双",
}


def load_all_translations() -> dict[str, str]:
    merged = {}
    # 1. Clean long dialogue sentences (ZERO NLLB-200 garbage!)
    if os.path.exists(CLEAN_AUTO_JSON):
        merged.update(json.load(open(CLEAN_AUTO_JSON, encoding="utf-8")))
    # 1b. Phase 4 full-game LLM Traditional Chinese translations (MyLife, HomeRun, Pennant, Eikan, Success, Pawafes)
    if os.path.exists(TRANS_PHASE4_JSON):
        merged.update(json.load(open(TRANS_PHASE4_JSON, encoding="utf-8")))
    # 2. All player names (Taiwan TC for Asian/JP, English for Western/Foreign)
    if os.path.exists(TRANS_PLAYERS_JSON):
        merged.update(json.load(open(TRANS_PLAYERS_JSON, encoding="utf-8")))
    # 3. High-quality LLM RDB translations
    if os.path.exists(TRANS_RDB_JSON):
        merged.update(json.load(open(TRANS_RDB_JSON, encoding="utf-8")))
    # 4. High-quality LLM Core UI + Exact Baseball Dict translations (highest priority)
    if os.path.exists(TRANS_UI_JSON):
        merged.update(json.load(open(TRANS_UI_JSON, encoding="utf-8")))
    # 5. Zero-kana sweep upgrades: only override entries that are missing or still contain >=2 hiragana/katakana
    if os.path.exists(TRANS_SWEEP_JSON):
        sweep = json.load(open(TRANS_SWEEP_JSON, encoding="utf-8"))
        def _kana_cnt(s):
            return sum(1 for c in s if (0x3041 <= ord(c) <= 0x3096) or (0x30A1 <= ord(c) <= 0x30FA))
        upgraded = 0
        for k, v in sweep.items():
            cur = merged.get(k)
            if cur is None or (_kana_cnt(cur) >= 2 and _kana_cnt(v) < _kana_cnt(cur)):
                merged[k] = v
                upgraded += 1
        print(f"Applied zero-kana sweep upgrades: {upgraded:,d}", flush=True)
    print(f"Loaded total clean merged translations: {len(merged):,d}", flush=True)
    return merged


def build_full_fonts(rdi: rdblib.RdiIndex, all_trans: dict[str, str]):
    """字庫：借位方案（見 font_donor.py）。不擴充記錄表——擴充後字碼>=0x8000 的字會查不到而顯示〓。"""
    import font_donor
    return font_donor.build_full_fonts(rdi, all_trans, WBC_TW_JSON, REMAP_JSON, SHINJITAI_TO_TC_PAIRS)


def patch_rdb_chks(rdi: rdblib.RdiIndex, all_trans: dict[str, str], remap: dict[str, str]) -> dict[str, bytes]:
    rdb_map = json.load(open(RDB_MAP_JSON, encoding="utf-8"))
    # Also merge clean non-NAME real Japanese items from rdb_text_scan_v3.json (e.g. COMMON_2D.CHK, TEXT_SC1_CHATTABLE*)
    rdb3_path = os.path.join(WORK_DIR, "rdb_text_scan_v3.json")
    if os.path.exists(rdb3_path):
        rdb3 = json.load(open(rdb3_path, encoding="utf-8"))
        added_v3 = 0
        for fn, items in rdb3.items():
            if fn.startswith("NAME") or fn.startswith("SEN_"):
                continue
            existing_offs = set(it["off"] for it in rdb_map.get(fn, []))
            for it in items:
                s = it["jp"]
                if it["off"] in existing_offs or s not in all_trans:
                    continue
                # Only accept real Japanese strings (not random 2-byte binary noise)
                kana = sum(1 for c in s if (0x3041 <= ord(c) <= 0x3096) or (0x30A1 <= ord(c) <= 0x30FA))
                cjk = sum(1 for c in s if 0x4E00 <= ord(c) <= 0x9FFF)
                if (kana >= 2 or (kana >= 1 and cjk >= 1) or cjk >= 3) and all(ord(c) >= 0x20 or c == "\n" for c in s):
                    rdb_map.setdefault(fn, []).append(it)
                    existing_offs.add(it["off"])
                    added_v3 += 1
        print(f"Merged +{added_v3:,d} clean RDB v3 string entries into RDB patch map", flush=True)

    # IMPORTANT: Load image-patched CHK bodies FIRST so text patching applies ON TOP OF them (never overwrites!)
    patched_files = {}
    img_dir = os.path.join(WORK_DIR, "patched_chk")
    if os.path.isdir(img_dir):
        for fn in sorted(os.listdir(img_dir)):
            if fn.endswith(".CHK.body"):
                name = fn[:-5]
                patched_files[name] = open(os.path.join(img_dir, fn), "rb").read()
                print(f"  + base image-patched {name} ({len(patched_files[name]):,d} B)", flush=True)

    total_patched_strs = 0
    for name, items in rdb_map.items():
        if name in patched_files:
            body = patched_files[name]
        else:
            _, body = rdi.read_chk(name)
        buf = bytearray(body)
        changed = 0
        for it in items:
            jp = it["jp"]
            if jp not in all_trans:
                continue
            zh = all_trans[jp]
            zh_enc = "".join(remap.get(c, c) for c in zh).encode("utf-8")
            off = it["off"]
            olen = it["len"]
            if len(zh_enc) > olen:
                # Trim cleanly to fit
                zh_trim = zh
                while len("".join(remap.get(c, c) for c in zh_trim).encode("utf-8")) > olen and len(zh_trim) > 1:
                    zh_trim = zh_trim[:-1]
                zh_enc = "".join(remap.get(c, c) for c in zh_trim).encode("utf-8")
            if len(zh_enc) <= olen and buf[off : off + olen] == jp.encode("utf-8"):
                buf[off : off + olen] = zh_enc + b"\x00" * (olen - len(zh_enc))
                changed += 1
        if changed:
            patched_files[name] = bytes(buf)
            total_patched_strs += changed

    # Patch ALL 13 SEN_* player roster CHK files (84-byte fixed fields)
    if os.path.exists(SEN_MAP_JSON):
        sen_map = json.load(open(SEN_MAP_JSON, encoding="utf-8"))
        sen_changed_total = 0
        for fn, items in sen_map.items():
            if fn in patched_files:
                sbuf = bytearray(patched_files[fn])
            else:
                _, body = rdi.read_chk(fn)
                sbuf = bytearray(body)
            cnt_f = 0
            for it in items:
                jp = it["jp"]
                if jp not in all_trans:
                    continue
                pos = it["off"]
                jp_enc = jp.encode("utf-8")
                if sbuf[pos : pos + len(jp_enc)] != jp_enc:
                    continue
                # Measure exact NUL-padded field size in original CHK; never overwrite non-zero binary data!
                pad_end = pos + len(jp_enc)
                while pad_end < len(sbuf) and pad_end < pos + 84 and sbuf[pad_end] == 0:
                    pad_end += 1
                field_len = pad_end - pos
                if field_len < 16:
                    continue
                max_usable = field_len - 1
                zh = all_trans[jp]
                enc = "".join(remap.get(c, c) for c in zh).encode("utf-8")
                if len(enc) > max_usable:
                    zh_trim = zh
                    while len("".join(remap.get(c, c) for c in zh_trim).encode("utf-8")) > max_usable and len(zh_trim) > 1:
                        zh_trim = zh_trim[:-1]
                    enc = "".join(remap.get(c, c) for c in zh_trim).encode("utf-8")
                if len(enc) <= max_usable:
                    sbuf[pos : pos + field_len] = enc + b"\x00" * (field_len - len(enc))
                    cnt_f += 1
            if cnt_f:
                patched_files[fn] = bytes(sbuf)
                sen_changed_total += cnt_f
        print(f"Patched SEN_* player CHK files ({sen_changed_total:,d} name fields)", flush=True)

    # Patch Chinese Taipei 30-player WBC roster in SEN_WBC.CHK
    if os.path.exists(WBC_TW_JSON):
        roster = json.load(open(WBC_TW_JSON, encoding="utf-8"))
        if "SEN_WBC.CHK" in patched_files:
            wbc_buf = bytearray(patched_files["SEN_WBC.CHK"])
        else:
            _, wbc_body = rdi.read_chk("SEN_WBC.CHK")
            wbc_buf = bytearray(wbc_body)
        wbc_changed = 0
        for rec_off, full_n, disp_n, sur_n in roster:
            for field_delta, val in ((0x20, full_n), (0x74, disp_n), (0xC8, sur_n)):
                if not val:
                    continue
                pos = rec_off + field_delta
                enc = "".join(remap.get(c, c) for c in val).encode("utf-8")
                assert len(enc) < 84, f"WBC name too long: {val}"
                wbc_buf[pos : pos + 84] = enc + b"\x00" * (84 - len(enc))
                wbc_changed += 1
        patched_files["SEN_WBC.CHK"] = bytes(wbc_buf)
        print(f"Patched SEN_WBC.CHK Chinese Taipei 30-player roster ({wbc_changed} name fields -> Traditional Chinese)", flush=True)

    print(f"Patched {len(patched_files)} RDB CHK files ({total_patched_strs:,d} string occurrences)", flush=True)
    return patched_files


def patch_exefs_main(all_trans: dict[str, str], remap: dict[str, str], out_exefs_dir: str):
    os.makedirs(out_exefs_dir, exist_ok=True)
    orig_exefs = os.path.join(BASE_DIR, "exefs")
    for fn in os.listdir(orig_exefs):
        src = os.path.join(orig_exefs, fn)
        dst = os.path.join(out_exefs_dir, fn)
        if fn != "main" and os.path.isfile(src):
            shutil.copy2(src, dst)

    ro = json.load(open(RODATA_JSON, encoding="utf-8"))
    dyn_hi_fo = ro["info"]["dyn_hi_fo"]
    with open(os.path.join(orig_exefs, "main"), "rb") as f:
        buf = bytearray(f.read())

    patched = 0
    for it in ro["strings"]:
        jp = it["jp"]
        if jp not in all_trans:
            continue
        fo = it["fo"]
        olen = it["len"]
        assert fo >= dyn_hi_fo
        zh = all_trans[jp]
        zh_enc = "".join(remap.get(c, c) for c in zh).encode("utf-8")
        if len(zh_enc) > olen:
            zh_trim = zh
            while len("".join(remap.get(c, c) for c in zh_trim).encode("utf-8")) > olen and len(zh_trim) > 1:
                zh_trim = zh_trim[:-1]
            zh_enc = "".join(remap.get(c, c) for c in zh_trim).encode("utf-8")
        if len(zh_enc) <= olen and buf[fo : fo + olen] == jp.encode("utf-8"):
            buf[fo : fo + olen] = zh_enc + b"\x00" * (olen - len(zh_enc))
            patched += 1

    out_main = os.path.join(out_exefs_dir, "main")
    with open(out_main, "wb") as f:
        f.write(buf)
    print(f"Patched exefs/main: {patched:,d} / {len(ro['strings']):,d} strings replaced! Wrote {out_main}", flush=True)
    return patched


def extract_romfs_std_except_rdi_rdb1(romfs_std: str, out_romfs_dir: str):
    """Extract all 75 files from romfs.std into out_romfs_dir (skipping existing identical files)."""
    with open(romfs_std, "rb") as f:
        hdr = f.read(0x50)
        (_, _, _, dir_meta_off, dir_meta_sz, _, _, file_meta_off, file_meta_sz, data_off) = struct.unpack("<10Q", hdr)
        f.seek(dir_meta_off)
        dir_meta = f.read(dir_meta_sz)
        f.seek(file_meta_off)
        file_meta = f.read(file_meta_sz)

        def walk(off, prefix=""):
            _, _, child_dir, child_file, _, name_len = struct.unpack_from("<6I", dir_meta, off)
            name = dir_meta[off + 24 : off + 24 + name_len].decode("utf-8", "replace")
            cur = os.path.join(prefix, name) if name else prefix
            foff = child_file
            while foff != 0xFFFFFFFF:
                _, fsib, fdata_off, fdata_sz, _, fname_len = struct.unpack_from("<IIQQII", file_meta, foff)
                fname = file_meta[foff + 32 : foff + 32 + fname_len].decode("utf-8", "replace")
                rel = os.path.join(cur, fname)
                if rel not in ("cdvdroot/RES00.RDI", "cdvdroot/RES10.RDB"):
                    dst = os.path.join(out_romfs_dir, rel)
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    if not (os.path.exists(dst) and os.path.getsize(dst) == fdata_sz):
                        f.seek(data_off + fdata_off)
                        with open(dst, "wb") as fout:
                            rem = fdata_sz
                            while rem > 0:
                                chunk = f.read(min(rem, 8 * 1024 * 1024))
                                fout.write(chunk)
                                rem -= len(chunk)
                foff = fsib
            doff = child_dir
            while doff != 0xFFFFFFFF:
                walk(doff, cur)
                _, doff, _, _, _, _ = struct.unpack_from("<6I", dir_meta, doff)

        walk(0)
    print(f"Extracted romfs.std assets to {out_romfs_dir}", flush=True)


def run_hacpack(exefs_dir: str, romfs_dir: str):
    pkg_dir = "/tmp/pawapuro2026_repack_work"
    ctl_in = os.path.join(pkg_dir, "ctl_in")
    nca_dir = os.path.join(pkg_dir, "nca")
    nsp_dir = os.path.join(pkg_dir, "nsp")
    tmp_dir = os.path.join(pkg_dir, "tmp")
    shutil.rmtree(pkg_dir, ignore_errors=True)
    for d in (ctl_in, nca_dir, nsp_dir, tmp_dir):
        os.makedirs(d, exist_ok=True)

    shutil.copy2(os.path.join(BASE_DIR, "ctl", "control.nacp"), os.path.join(ctl_in, "control.nacp"))
    shutil.copy2(os.path.join(BASE_DIR, "icon.jpg"), os.path.join(ctl_in, "icon_Japanese.dat"))

    print("Running hacPack: Control NCA...", flush=True)
    subprocess.check_call([
        HACPACK, "-k", HPKEYS, "--type", "nca", "--ncatype", "control",
        "--titleid", "01007e8023f36000", "--romfsdir", ctl_in,
        "--outdir", nca_dir, "--tempdir", tmp_dir, "--keygeneration", "1",
    ])
    ctl_nca = [os.path.join(nca_dir, x) for x in os.listdir(nca_dir) if x.endswith(".nca")][0]

    print("Running hacPack: Program NCA (10.5 GB, takes ~2-3 min)...", flush=True)
    subprocess.check_call([
        HACPACK, "-k", HPKEYS, "--type", "nca", "--ncatype", "program",
        "--titleid", "01007e8023f36000", "--exefsdir", exefs_dir, "--romfsdir", romfs_dir,
        "--outdir", nca_dir, "--tempdir", tmp_dir, "--keygeneration", "1",
    ])
    prog_nca = [os.path.join(nca_dir, x) for x in os.listdir(nca_dir) if x.endswith(".nca") and os.path.join(nca_dir, x) != ctl_nca][0]

    print("Running hacPack: Meta NCA...", flush=True)
    subprocess.check_call([
        HACPACK, "-k", HPKEYS, "--type", "nca", "--ncatype", "meta",
        "--titleid", "01007e8023f36000", "--titletype", "application",
        "--programnca", prog_nca, "--controlnca", ctl_nca,
        "--outdir", nca_dir, "--tempdir", tmp_dir, "--keygeneration", "1",
    ])

    print("Running hacPack: Final NSP...", flush=True)
    subprocess.check_call([
        HACPACK, "-k", HPKEYS, "--type", "nsp",
        "--titleid", "01007e8023f36000", "--ncadir", nca_dir,
        "--outdir", nsp_dir, "--tempdir", tmp_dir,
    ])

    built_nsp = os.path.join(nsp_dir, "01007e8023f36000.nsp")
    os.makedirs(os.path.dirname(OUT_NSP), exist_ok=True)
    if os.path.exists(OUT_NSP):
        os.remove(OUT_NSP)
    shutil.move(built_nsp, OUT_NSP)
    shutil.rmtree(pkg_dir, ignore_errors=True)
    print(f"FINAL STANDALONE NSP READY: {OUT_NSP} ({os.path.getsize(OUT_NSP):,d} bytes)", flush=True)


def verify_nsp():
    vdir = "/tmp/pawapuro2026_verify_nsp"
    shutil.rmtree(vdir, ignore_errors=True)
    print("Verifying final NSP with S2Arm nx_unpack...", flush=True)
    subprocess.check_call([NX_UNPACK, ORIG_KEYS, vdir, OUT_NSP])
    print("S2Arm nx_unpack verification PASSED!", flush=True)
    with open(os.path.join(vdir, "unpack.tsv")) as f:
        print(f.read(), flush=True)
    shutil.rmtree(vdir, ignore_errors=True)


def main():
    all_trans = load_all_translations()
    rdi = rdblib.RdiIndex()
    remap, cf_new, gf_new = build_full_fonts(rdi, all_trans)
    patched_chks = patch_rdb_chks(rdi, all_trans, remap)
    patched_chks["COMMON_FONT.CHK"] = cf_new
    patched_chks["G2D_FONT.CHK"] = gf_new

    repack_exefs = os.path.join(BASE_DIR, "repack_exefs")
    repack_romfs = os.path.join(BASE_DIR, "repack_romfs")
    patch_exefs_main(all_trans, remap, repack_exefs)
    extract_romfs_std_except_rdi_rdb1(os.path.join(BASE_DIR, "romfs.std"), repack_romfs)
    rdi.build_patched_rdb1_and_rdi(patched_chks, os.path.join(repack_romfs, "cdvdroot"))

    if os.environ.get("RDB_ONLY") == "1":
        print("RDB_ONLY=1：只產生 repack_romfs/cdvdroot/RES00.RDI + RES10.RDB 與 repack_exefs/main，不封裝 NSP", flush=True)
        return
    run_hacpack(repack_exefs, repack_romfs)
    verify_nsp()


if __name__ == "__main__":
    main()
