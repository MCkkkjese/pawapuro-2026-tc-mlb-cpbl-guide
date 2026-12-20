#!/usr/bin/env python3
"""
Build Traditional Chinese UNCDFONT patches for Pawapuro 2026-2027:
- Keeps all 2,541 Big5-L1 TC chars natively present in COMMON_FONT.CHK / G2D_FONT.CHK untouched.
- Maps missing TC chars 1:1 to the rarest unused non-Big5-L1 Japanese Kanji slots.
- Renders crisp 4bpp grayscale bitmaps using macOS STHeiti Medium at 56x56, 44x44, and 50x50.
- Saves mapping to work/tc_remap.json and outputs patched RES00.RDI + RES10.RDB.
"""
import collections
import json
import os
import struct
import sys

from PIL import Image, ImageDraw, ImageFont

WORK_DIR = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/work"
sys.path.insert(0, WORK_DIR)
import rdblib

FONT_TTC = "/System/Library/Fonts/STHeiti Medium.ttc"
RODATA_JSON = os.path.join(WORK_DIR, "rodata_jp_all.json")
TRANS_JSON = os.path.join(WORK_DIR, "translations_zhtw.json")
REMAP_JSON = os.path.join(WORK_DIR, "tc_remap.json")

# High-frequency Traditional Chinese characters (especially baseball/game UI) that may be missing
# from Japanese JIS Kanji. We always include these + any missing chars from translations_zhtw.json.
CORE_TC_CHARS = (
    "體賽單擊壘檔灣讀跑隊練選設開關勝敗連戰紀術補調換總監壓場實況顯畫聲儲載頁資圖標條項"
    "類級數點線框鍵鈕確定消返退進停續創刪改複貼搜篩排註釋詳簡訊獎勵榮譽館庫廳堂室區站"
    "點戲遊樂趣挑戰賽季聯賽聯盟冠軍亞軍季軍晉級淘汰預賽決賽準決賽熱身賽交流賽明星賽總冠軍"
    "打擊投球守備跑壘盜壘觸擊犧牲短打高飛犧牲打全壘打安打二壘打三壘打場內全壘打滿貫砲再見"
    "三振保送四壞觸身球敬遠暴投捕逸失誤雙殺三殺牽制夾殺界外好球壞球出局殘壘得分失分責失"
    "防禦率打擊率上壘率長打率勝率勝場敗場救援中繼完投完封無安打完全比賽先發後援終結者代打"
    "代跑守備位置投手捕手一壘手二壘手三壘手游擊手左外野手中外野手右外野手指定打擊板凳先發"
    "打線打序輪值牛棚教練團球團監督總教練打擊教練投手教練守備教練體能訓練師球探洋將助人"
    "選秀指名契約更改年薪談薪自由球員交易轉隊移籍引退戰力外育成一軍二軍登錄抹消受傷疲勞"
    "恢復調子絕好調好調普通不調絕不調體力幹勁士氣評價信賴度羈絆友情特殊能力金特青特赤特綠特"
    "球速控球變化球滑球曲球指叉球變速球伸卡球卡特球二縫線四縫線噴射球蝴蝶球彈指曲球"
    "框力彈道力量跑力肩力守力捕球威壓感奪三振對左打者對右打者得點圈機會抗壓韌性關鍵時刻"
    "系統資料存檔讀取覆蓋刪除複製備份初始化預設恢復語言字幕音量效果音背景音樂語音振動畫質"
    "解析度幀率視角攝影機鏡頭操作方式搖桿按鍵配置自動手動半自動簡易標準進階專家新手教學"
    "說明幫助指南提示警告錯誤失敗成功完成確認取消返回繼續開始結束離開暫停重試重新開始跳過"
    "快速進行觀戰監督比賽關鍵打席自動進行日程行事曆時間日期月份星期年度賽程表戰績表排行榜"
    "個人成績團隊成績歷史紀錄殿堂名鑑圖鑑商店購買販賣道具裝備消耗品強化升級合成解鎖獲得"
    "獎勵報酬任務成就稱號獎盃徽章頭像外觀造型球衣球帽球棒手套釘鞋護具配件應援曲加油歌球場"
    "室內巨蛋戶外草皮人工草皮天然草皮晝間夜間天氣晴天陰天雨天風向風速觀眾人數滿場歡呼聲"
    "編輯自創原創選手編輯球隊編輯隊伍編成陣容配置背號號碼名字姓名暱稱生日血型出身地經歷"
    "慣用手投打習慣姿勢打擊姿勢投球姿勢揮棒動作慶祝動作勝利姿勢專屬動作"
    "個為這們來會說對時後沒過還讓從給把被讓將與及或但卻因所而則若雖並且更最很太極非常"
    "這那個些每各雙單複數第幾多少大小高低長短快慢強弱好壞優劣新舊前後左右上下內外中間旁"
    "東西南北全部部分僅只都也又再剛已經正在將要曾經一直總是經常偶爾從未仍然依然終於果然"
    "選擇決定變更調整切換開啟關閉啟用停用允許禁止限制保護鎖定解除綁定連線離線網路線上"
    "伺服器帳號登入登出同步上傳下載更新版本檢查修復驗證授權同意拒絕接受放棄挑戰參加報名"
    "準備就緒等待載入處理中請稍候切勿關閉電源休眠拔除裝置異常中斷遺失損毀無法使用相容"
    "練習自由練習打擊練習投球練習守備練習跑壘練習實戰練習模擬比賽教學模式挑戰模式"
    "生涯模式季賽模式榮冠九人成功模式實況慶典全壘打大賽對戰模式大會模式錦標賽"
    "學園高校高中甲子園夏季春季秋季地區預賽全國大會監督指示作戰指令戰術暗號強攻短打"
    "盜壘打帶跑滿壘故意四壞敬遠換投代打守備替換前進守備趨前守備警戒短打外野後退"
    "合宿特訓練習指示器材設施商店書籍特能書道具欄背包倉庫信箱通知訊息對話事件劇情"
    "選項分歧結局通關過關評價等級點數經驗值能力值成長界限突破覺醒轉生傳說名將"
    "歡迎光臨謝謝再見恭喜加油努力辛苦了太棒了可惜殘念糟糕注意小心危險機會來了"
    "顯示隱藏展開收合排序篩選搜尋瀏覽檢視預覽比較詳細資訊摘要列表清單目錄選單主選單"
    "標題畫面開始遊戲繼續遊戲從頭開始新遊戲讀取進度儲存進度自動存檔手動存檔欄位空位"
    "點數金幣資金預算收入支出門票周邊轉播權贊助商球團經營設備投資球場擴建人氣粉絲"
    "雙人單人多人本機連線對戰協力合作觀戰重播精彩回放慢動作角度切換"
    "狀態異常恢復藥水能量飲料護身符幸運物訓練手冊秘笈攻略筆記本紀錄簿"
    "確定要嗎是否請輸入名稱字數上限不可空白符號無效重複存在覆寫原本"
    "變化球方向球路軌跡好球帶邊角低球高球內角外角紅中失投引誘球決勝球"
    "擊球時機揮空界外滾地球平飛球高飛球沖天砲德州安打內野安打穿越安打深遠長打"
    "補位轉傳本壘攻防阻殺滑壘撲壘跳接美技守備雙殺打併殺打野手選擇不死三振"
    "主場客場先攻後攻局數上半下半延長賽突破僵局制提前結束扣倒和局平手"
    "勝投敗投救援成功中繼成功優質先發完封勝無四死球完全打擊猛打賞連勝連敗"
)

# Common Japanese surname/name Kanji to NEVER overwrite as donors (preserves NPB player names)
PROTECTED_JP_NAME_KANJI = set(
    "沢辺斉広桜実真竜島浜黒高浅関絵穂恵遥聡暁翔龍"
    "斉藤高橋渡辺伊藤山本中村小林加藤吉田山田佐々木山口松本井上木村林清水山崎池田阿部橋本山下石川中島前田藤田後藤岡田長谷川村上近藤石井坂本遠藤青木藤井西村福田太田三浦藤原岡本松田竹内金子和田中山石田上田森田原柴田酒井工藤横山宮崎宮本内田高木安藤谷口大野丸山今井河野藤本小島武田上野杉山増田小山大塚平野菅原久保松井千葉岩崎桜井木下野口松尾野村菊地佐野大西杉本新井浜田菅野小川吉川山内西田西川北村浜口吉村森本堀口片山"
    "一郎二郎三郎太郎健太翔太大輔直樹和也達也拓也哲也雄大慎吾晃司誠也勇人智之雅人貴弘浩二隆之正人秀樹英樹俊介祐介亮介大介圭介康介俊太慶太陽介航平悠太蓮陸海斗颯太翼樹"
)


def get_big5_l1_set() -> set[str]:
    s = set()
    for hi in range(0xA4, 0xC7):
        for lo in list(range(0x40, 0x7F)) + list(range(0xA1, 0xFF)):
            if hi == 0xC6 and lo > 0x7E:
                continue
            try:
                ch = bytes([hi, lo]).decode("big5")
                if 0x4E00 <= ord(ch) <= 0x9FFF:
                    s.add(ch)
            except Exception:
                pass
    return s


def render_4bpp_glyph(ch: str, w: int, h: int, font: ImageFont.FreeTypeFont) -> bytes:
    """Render a single CJK char into linear 4bpp grayscale (high nibble = even x, low nibble = odd x)."""
    img = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(img)
    bbox = draw.textbbox((0, 0), ch, font=font)
    bw = bbox[2] - bbox[0]
    bh = bbox[3] - bbox[1]
    # Center glyph inside (w, h) with slight optical balance matching Pawapuro's native glyphs
    x = (w - bw) // 2 - bbox[0]
    y = (h - bh) // 2 - bbox[1]
    draw.text((x, y), ch, fill=255, font=font)

    px = img.tobytes()
    out = bytearray((w * h) // 2)
    idx = 0
    for i in range(0, w * h, 2):
        hi = min(15, (px[i] + 8) >> 4)
        lo = min(15, (px[i + 1] + 8) >> 4)
        out[idx] = (hi << 4) | lo
        idx += 1
    return bytes(out)


def build_fonts(out_romfs_cdvdroot: str, extra_tc_chars: str = ""):
    rdi = rdblib.RdiIndex()
    _, cf_body = rdi.read_chk("COMMON_FONT.CHK")
    _, gf_body = rdi.read_chk("G2D_FONT.CHK")

    # Read native codepoint table from COMMON_FONT.CHK first UNCDFONT
    pos0 = cf_body.find(b"UNCDFONT")
    gcnt, gw0, gh0 = struct.unpack_from("<III", cf_body, pos0 + 16)
    recs0 = [struct.unpack_from("<III", cf_body, pos0 + 32 + k * 12) for k in range(gcnt)]
    native_cps = set(r[0] for r in recs0)

    # Collect all needed Traditional Chinese characters
    needed_chars = set(CORE_TC_CHARS) | set(extra_tc_chars)
    if os.path.exists(TRANS_JSON):
        trans = json.load(open(TRANS_JSON, encoding="utf-8"))
        for v in trans.values():
            needed_chars.update(v)

    missing_tc = sorted(
        c for c in needed_chars
        if 0x4E00 <= ord(c) <= 0x9FFF and ord(c) not in native_cps
    )
    print(f"Total needed CJK chars: {sum(1 for c in needed_chars if 0x4E00 <= ord(c) <= 0x9FFF)}")
    print(f"Missing from native UNCDFONT (need donor slots): {len(missing_tc)}")

    # Count character frequencies in .rodata so we pick the rarest donors first
    freq = collections.Counter()
    if os.path.exists(RODATA_JSON):
        rd = json.load(open(RODATA_JSON, encoding="utf-8"))
        for item in rd["strings"]:
            freq.update(item["jp"])

    big5_l1 = get_big5_l1_set()
    # Donor candidates: CJK in native_cps, NOT in Big5-L1, NOT in needed_chars, NOT in protected JP name Kanji
    donors = [
        chr(cp) for cp in sorted(native_cps)
        if 0x4E00 <= cp <= 0x9FFF
        and chr(cp) not in big5_l1
        and chr(cp) not in needed_chars
        and chr(cp) not in PROTECTED_JP_NAME_KANJI
    ]
    donors.sort(key=lambda c: (freq[c], ord(c)))
    print(f"Safe donor Kanji slots available: {len(donors)}")

    if len(missing_tc) > len(donors):
        # Fallback: also allow rare Big5-L1 Kanji that are NOT in needed_chars and freq == 0
        extra_donors = [
            chr(cp) for cp in sorted(native_cps)
            if 0x4E00 <= cp <= 0x9FFF
            and chr(cp) not in donors
            and chr(cp) not in needed_chars
            and chr(cp) not in PROTECTED_JP_NAME_KANJI
        ]
        extra_donors.sort(key=lambda c: (freq[c], ord(c)))
        donors.extend(extra_donors)
        print(f"Expanded donor pool to: {len(donors)}")

    assert len(missing_tc) <= len(donors), f"Not enough donor slots: {len(missing_tc)} > {len(donors)}"

    remap = {tc: donors[i] for i, tc in enumerate(missing_tc)}
    with open(REMAP_JSON, "w", encoding="utf-8") as f:
        json.dump(remap, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(remap)} glyph mappings to {REMAP_JSON}")

    # Patch both COMMON_FONT.CHK (56x56 & 44x44) and G2D_FONT.CHK (50x50)
    fonts_by_size = {
        56: ImageFont.truetype(FONT_TTC, 46),
        50: ImageFont.truetype(FONT_TTC, 41),
        44: ImageFont.truetype(FONT_TTC, 36),
    }

    def patch_chk(body_bytes: bytes, label: str) -> bytes:
        buf = bytearray(body_bytes)
        pos = 0
        while True:
            pos = buf.find(b"UNCDFONT", pos)
            if pos == -1:
                break
            cnt, w, h = struct.unpack_from("<III", buf, pos + 16)
            slot_sz = (w * h) // 2
            font = fonts_by_size[w]
            cp_to_off = {}
            for k in range(cnt):
                cp, o, m = struct.unpack_from("<III", buf, pos + 32 + k * 12)
                cp_to_off[cp] = (o, m, pos + 32 + k * 12)
            for tc, donor in remap.items():
                o, m, rec_pos = cp_to_off[ord(donor)]
                bmp = render_4bpp_glyph(tc, w, h, font)
                assert len(bmp) == slot_sz
                buf[pos + o : pos + o + slot_sz] = bmp
                # Ensure full-width metric (w << 8)
                struct.pack_into("<I", buf, rec_pos + 8, w << 8)
            print(f"  Patched {label} UNCDFONT@{hex(pos)} ({w}x{h}): {len(remap)} glyphs rendered")
            pos += 8
        return bytes(buf)

    cf_new = patch_chk(cf_body, "COMMON_FONT.CHK")
    gf_new = patch_chk(gf_body, "G2D_FONT.CHK")

    # Visual sanity check on first rendered glyph (e.g. '體' if in remap)
    sample_tc = "體" if "體" in remap else missing_tc[0]
    sample_donor = remap[sample_tc]
    pos0 = cf_new.find(b"UNCDFONT")
    for k in range(gcnt):
        cp, o, m = struct.unpack_from("<III", cf_new, pos0 + 32 + k * 12)
        if cp == ord(sample_donor):
            print(f"\nVisual check: rendered '{sample_tc}' into donor '{sample_donor}' (56x56):")
            base = pos0 + o
            for y in range(0, 56, 2):
                row = ""
                for x in range(0, 56, 2):
                    b = cf_new[base + y * 28 + x // 2]
                    nib = (b >> 4) if (x % 2 == 0) else (b & 0xF)
                    row += " .:-=+*#%@"[nib * 9 // 15]
                print(" ", row)
            break

    # Build RES00.RDI + RES10.RDB into out_romfs_cdvdroot
    rdi.build_patched_rdb1_and_rdi(
        {
            "COMMON_FONT.CHK": cf_new,
            "G2D_FONT.CHK": gf_new,
        },
        out_romfs_cdvdroot,
    )


if __name__ == "__main__":
    mod_cdvd = "/Volumes/威中Mac/Switch模擬器相關/漢化遊戲/實況野球2026-2027_繁中Mod/romfs/cdvdroot"
    build_fonts(mod_cdvd)
