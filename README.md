# 實況野球 2026-2027（Switch）繁體中文化＋四大聯盟季賽模式（MLB 30 隊 162 場／中職 6 隊／日職 12 隊／自由組隊）＋25 座 MLB 3D 球場製作教學（MOD 1228b）

> ⚠️ **法律與免責聲明**  
> 本倉庫**僅包含**自行開發的 Python / C / Shell / Swift 工具腳本、技術交接文件、翻譯對照表、2026 名單與選秀 CSV 與開發預覽圖，**不包含任何遊戲本體（NSP/XCI/RDB/RDI/CHK/BIN/IMG/S2ARM）、任天堂金鑰、官方音檔（MP3/WEM/PCK/BNK）或第三方付費素材**。請自行使用合法擁有的原版遊戲檔案進行研究與本機學習。

---

## 四大模式完整介紹（MOD 1228b）

在季賽開局前可直接選擇以下**四大聯盟模式**，每個聯盟皆有獨立的**主場對應、賽程、季後賽、頒獎典禮、月間 MVP、聯盟名稱／標誌／賽制說明／圖卡、二軍名單與真人選秀**；同時支援**大賽（2～8 隊、可選 30 隊）**、**生涯模式（含「憧憬現役選手篇」全隊可選）**與**對戰模式（預設玩家後攻＋採 DH 制）**：

| 模式 | 參賽隊伍與賽制 | 選秀與二軍 | 球場與專屬特色 |
|---|---|---|---|
| **1. 大聯盟 30 隊（MLB）** | **30 隊全季 162 場**（全季共 2,430 場）、分區與外卡、完整季後賽 | 含二軍名單、**199 位 MLB 真人新秀**（用完接同國籍虛構名，無日本轉生） | 25 座 The Show 26 自製球場＋官方馬林魚（26 隊專屬主場）、夜賽時鐘 20:00–22:00、開場曲走通用欄不誤播中職曲 |
| **2. 中華職棒 6 隊（CPBL）** | **中職 6 隊單一聯盟**完整賽制、專屬聯盟標誌與頒獎 | 含二軍名單、**146 位中職真人新秀**（無日本轉生） | 中職 6 隊＋中華隊完整應援曲（含 Team Taiwan）、2026 成績與補齊 29 人名單 |
| **3. 日本職棒 12 隊（NPB）** | **日職 12 隊**原版兩聯盟賽制 | 原版二軍與原版選秀名單 | **日職 12 座球場維持 100% 原廠檔案未更動** |
| **4. 自由組隊（Custom）** | 自由混編 MLB／CPBL／NPB 隊伍開季 | 原版選秀名單＋二軍支援 | 依各主場球隊自動帶出對應球場與觀眾主場色 |

- **大賽模式**：支援 **2～8 隊**，可自由挑選全部 **30 支大聯盟球隊**、中職 6 隊與日職 12 隊。
- **生涯模式**：可用大聯盟與中職球隊（每聯盟最少 2 隊）；「**憧憬現役選手篇**」開放挑選任意球隊現役球員，並修復國家隊原為空名單的問題。
- **對戰模式**：選隊後預設「**玩家後攻**」與「**採 DH 制**」，選主場隊自動帶出專屬球場，日／夜場全面解鎖。

### 🆕 MOD 1228b（2026-12-29）重大更新重點
詳見 [`docs/總整理_1222到1229.txt`](docs/總整理_1222到1229.txt)、[`docs/CLAUDE.md`](docs/CLAUDE.md) 與 [`docs/AI_HANDOFF_2026_1222.md`](docs/AI_HANDOFF_2026_1222.md)：
- **25 座 MLB 自製 3D 球場＋官方馬林魚（26/30 隊專屬主場）**：模型全面升級改用 *MLB The Show 26*（Switch 版）原始看台與貼圖（紅襪、洋基、道奇、太空人、教士、大都會、費城人、勇士、金鶯、小熊、水手、響尾蛇、巨人、天使、洛磯、守護者、釀酒人、海盜、老虎、藍鳥、遊騎兵、雙城、紅雀、紅人、皇家＋官方馬林魚）；日職 12 座維持 100% 原廠；全部球場解鎖、日夜全開、外野高畫質廣告、實拍大螢幕、靜態觀眾補滿。
- **夜間燈光全面重做（`打光.py`）**：依燈柱逐點重建 `lm_*_ngt` / `ls_*_ngt` 燈光圖與 UV2，草皮紅土整場均勻（亮度差 < 6%）、夜空真黑（20:00–22:00）。
- **全面重翻繁體中文**：87,242 句主程式譯文重翻（[`translations/retranslate_1223/`](translations/retranslate_1223/)）＋2,955 張日文貼圖圖卡中文化（[`scripts/texture_tc/`](scripts/texture_tc/)）。
- **球員資料與肖像 v2**：2026 真實成績（MLB 870＋CPBL 179＋中華隊 30）、`J.Soto` 英文名、真實年齡、中職補 29 人、1,048 人新版 `face20` 肖像重做、預設打線與 31 人名單上限檢查（`fix_roster31.py`）。
- **鏡頭、動線、聲音與操作**：跟球三支鏡頭不再被內野看台擋、23 轉播機位重算、275 個球場專屬演出檔修正休息室進出與板凳 11 人位置、主場觀眾顏色依球隊、標題右下角顯示版本號。
- **靜音／隱形背景測試管線（[`scripts/workspace_tools/`](scripts/workspace_tools/)）**：`ghost.m` + `vpadt.swift` + `memsrv` + `nav.sh` / `vs.sh` / `s.sh`，背景實機操作截圖不搶滑鼠鍵盤、不改系統音量。
- **Mac 與 iPhone 同步出包**：主程式改動同步套用至手機版並可整合為單一獨立 `.nsp`。

| 四模式季賽／大聯盟 30 隊選單 | 標題畫面 MOD 版本號 |
|---|---|
| ![模式選單](previews/畫面_模式選單_大聯盟30隊.jpg) | ![標題版本號](previews/標題版本號_預覽.png) |

---

## 目錄
1. [四大模式完整介紹（MOD 1228b）](#四大模式完整介紹mod-1228b)
2. [專案成果預覽](#專案成果預覽)
3. [環境需求](#環境需求)
4. [目錄結構](#目錄結構)
5. [完整製作步驟](#完整製作步驟)
   - [Step 1：遊戲解包與字型／繁體中文化](#step-1遊戲解包與字型繁體中文化)
   - [Step 2：中職 6 隊＋MLB 30 隊 2026 名單與戰力分級](#step-2中職-6-隊mlb-30-隊-2026-名單與戰力分級)
   - [Step 3：36 隊實寫 3D 球衣、胸前隊名與球帽隊徽](#step-336-隊實寫-3d-球衣胸前隊名與球帽隊徽)
   - [Step 4：25 座 MLB 3D 球場重建與選場 UI](#step-415-座-mlb-3d-球場重建與選場-ui)
   - [Step 5：白天藍天白雲＋外野城市天際線＋統一淺暖紅土](#step-5白天藍天白雲外野城市天際線統一淺暖紅土)
   - [Step 6：應援曲系統與常見 Bug 修復](#step-6應援曲系統與常見-bug-修復)
6. [關鍵技術發現與踩雷紀錄](#關鍵技術發現與踩雷紀錄)

---

## 專案成果預覽

### 1. 實機驗證畫面（芬威球場 `KOBE` 槽）
關閉會導致 S2Arm GPU 出現巨大灰色拉伸三角與彩虹天空的 `shadow_obj` 寫入、隱藏舊草皮字樣後，實機打擊與特寫畫面乾淨無破圖：

| 芬威球場打擊視角（無大三角／無白霧） | 芬威球場特寫視角（無斜向半邊白霧） |
|---|---|
| ![芬威打擊視角](previews/fenway_live_bat.jpg) | ![芬威特寫視角](previews/fenway_live_closeup.jpg) |

### 2. 選場介面 UI 替換（`VERSUS_ST.CHK`＋`ORG_STD.CHK`＋`ST_NAME_*.CHK`）
直接替換對戰選場頁面的縮圖與繁體中文球場名稱：

| 選場 UI：芬威球場 | 選場 UI：道奇球場 |
|---|---|
| ![選場UI芬威](previews/ui_select_fenway.jpg) | ![選場UI道奇](previews/ui_select_dodger.jpg) |

### 3. MLB 30 隊官方主客場球衣參考圖（共 60 張棚拍原圖規格）

| MLB (1/3) 美聯東區 & 中區 | MLB (2/3) 美聯西區 & 國聯東區 | MLB (3/3) 國聯中區 & 西區 |
|---|---|---|
| ![MLB球衣1](previews/mlb_jerseys_1.png) | ![MLB球衣2](previews/mlb_jerseys_2.png) | ![MLB球衣3](previews/mlb_jerseys_3.png) |

### 4. 中華職棒 CPBL 6 隊官方主客場球衣參考圖
![CPBL 6隊主客場球衣](previews/cpbl_jerseys.png)

### 5. 36 隊實寫 3D 球衣貼圖總覽（`PU_D_*.CHK`）
將官方棚拍主客場布料／條紋／滾邊套入 `512×256` BC7 UV，並 1:1 對齊 Konami 原版 `PU_D_01516_08`（BlueWave）比例放大球帽隊徽與水平雙色描邊胸前隊名（完成 35/36 隊；樂天桃猿 `PU_D_03034.CHK` 因基底 `flag 0x60` 加密暫時略過）：
![36隊3D球衣貼圖總覽](previews/uniforms_3d_uv_sheet.png)

### 6. 球場草皮 & 紅土配色選擇表（`G1～G6`／`D1～D6`）
本壘打者圈 `00_bbox.geo`＋投手丘 `08_mound_pawa.geo`＋內野弧 `00_soil.geo` 全部統一指向同一張紅土貼圖，並針對 15 座球場隨機套用淺色 **`G1～G3` 草皮 ＋ `D1／D2／D4` 紅土**：
![草皮與紅土配色選擇表](previews/turf_dirt_picker.png)

### 7. 白天藍天白雲＋清晰抬高城市天際線（`skybox.py`）
修正原本白天模式建築偏低被綠色怪物與外野看台遮蔽、且被遊戲 `×2.1` 日光沖白的問題（抬高天際線至 `y=340..852`、白天建築對比 `BLD_GAIN=0.30`、保留 OOTP 原始真實白雲，無專屬天際線之球場自動沿用芬威波士頓天際線）：
![芬威白天藍天白雲城市景預覽](previews/fenway_day_skybox.png)

### 8. 15 座 MLB 3D 球場離線 4 視角建模預覽（含 `models/` OBJ/MTL）
全部 15 座球場 3D 模型（`*_game.obj` / `*_game.mtl`＋高清貼圖）皆已收錄於本倉庫 [`models/`](models/) 目錄，以下為 Blender 1:1 離線 4 視角（打者、外野回望、鳥瞰、內野）預覽：

| 芬威球場 Fenway Park（紅襪） | 洋基球場 Yankee Stadium（洋基） | 道奇球場 Dodger Stadium（道奇） |
|---|---|---|
| ![Fenway](previews/stadiums/fenway_offline_4view.jpg) | ![Yankee](previews/stadiums/yankee_offline_4view.jpg) | ![Dodger](previews/stadiums/dodger_offline_4view.jpg) |

| 瑞格利球場 Wrigley Field（小熊） | 甲骨文球場 Oracle Park（巨人） | 信託球場 Truist Park（勇士） |
|---|---|---|
| ![Wrigley](previews/stadiums/wrigley_offline_4view.jpg) | ![Oracle](previews/stadiums/oracle_offline_4view.jpg) | ![Truist](previews/stadiums/truist_offline_4view.jpg) |

| 市民銀行球場 Citizens Bank Park（費城人） | 花旗球場 Citi Field（大都會） | 沛可球場 Petco Park（教士） |
|---|---|---|
| ![Citizens](previews/stadiums/citizens_offline_4view.jpg) | ![Citi](previews/stadiums/citi_offline_4view.jpg) | ![Petco](previews/stadiums/petco_offline_4view.jpg) |

| T-Mobile 球場 T-Mobile Park（水手） | 美粒果球場 Minute Maid Park（太空人） | 天使球場 Angel Stadium（天使） |
|---|---|---|
| ![Tmobile](previews/stadiums/tmobile_offline_4view.jpg) | ![Minutemaid](previews/stadiums/minutemaid_offline_4view.jpg) | ![Angel](previews/stadiums/angel_offline_4view.jpg) |

| 坎登園球場 Camden Yards（金鶯） | 庫爾斯球場 Coors Field（洛磯） | 大通球場 Chase Field（響尾蛇） |
|---|---|---|
| ![Camden](previews/stadiums/camden_offline_4view.jpg) | ![Coors](previews/stadiums/coors_offline_4view.jpg) | ![Chase](previews/stadiums/chase_offline_4view.jpg) |

---

## 環境需求
- **macOS**（Apple Silicon 建議，已實測於 S2Arm 模擬器）
- **Python 3.10+**（建議獨立 venv，安裝 `numpy`、`Pillow`、`scipy`）
- **BC7 壓縮工具**（見 `scripts/core/cpbl_assets.py`、`txlib.py`）
- **Blender**（離線 1:1 `.CHK` 4 視角驗證 `offline_chk_verify.py` 使用）
- **Xcode Command Line Tools**（`xcrun objdump` 反組譯檢查 ARM64 路由器使用）
- **合法自備的 Switch 原版遊戲檔案**（`RES00.RDI`、`RES10.RDB`、`exefs/main`）

---

## 目錄結構
```text
.
├── README.md
├── docs/                       # 技術交接、版本總整理、外觀反組譯規格書、AI 記憶與應援曲清單
│   ├── CLAUDE.md
│   ├── 總整理_1222到1229.txt
│   ├── AI_HANDOFF_2026_1222.md
│   ├── MLB_TheShow26_球場提取交接.md
│   ├── 球員外觀編碼規格書_Code1_Code2.md
│   ├── 球員外觀ID對照圖鑑_給AI用.md
│   ├── 中職補人定案名單_1222.txt
│   ├── 版本紀錄.txt
│   ├── AI記憶/                 # 各版本與主題的踩坑／規範記憶檔
│   └── cheers/                 # 中職 6 隊應援曲／嗆司曲整理文件（不含音檔）
├── data/
│   ├── 2026_cpbl_mlb_rosters.csv
│   ├── data_2026/              # v2 名單／肖像／球種／成績／二軍／MLB+CPBL 真人選秀 CSV 與 JSON
│   └── cheer_scores/           # 35 首應援曲樂譜 JSON 結構資料
├── translations/
│   └── retranslate_1223/       # 87,242 句重翻合格譯文、後修與翻譯規則
├── assets/
│   ├── jerseys/
│   │   ├── MLB/                # MLB 30 隊官方主客場球衣原圖（60 張）
│   │   └── CPBL/               # 中職 6 隊官方主客場球衣原圖（12 張）
│   └── team_logos/             # 36 隊透明去背官方隊徽 PNG
├── models/                     # 15 座 MLB 3D 球場模型（*_game.obj / *_game.mtl + hd_tex）
├── scripts/
│   ├── core/                   # RDI/RDB/CHK/BC7 工具、名單、肖像、能力、打線、應援曲、版本號腳本
│   ├── mode_custom_1228b/      # MOD 1228b 主程式 ARM64 補丁、30 隊季賽（t30）、手機版同步腳本（不含二進位底檔）
│   ├── theshow_stadiums/       # The Show 26 球場提取、25 座重建與驗證腳本
│   ├── stadium_v2/             # 舊版 OOTP 3D 球場注入、ATARI 碰撞最佳化、選場 UI 工具
│   ├── workspace_tools/        # 夜間打光、鏡頭／演出、靜音隱形背景測試工具（ghost.m / vpadt.swift）
│   ├── retranslate/            # 8.7 萬句譯文檢查與寫入工具
│   ├── texture_tc/             # 2,955 張貼圖圖卡繁中化工具
│   └── cheers/                 # 應援曲編譯與樂譜提取腳本
└── previews/
    ├── *.jpg / *.png           # 實機截圖、球衣總覽、草皮紅土配色表、白天藍天預覽
    └── stadiums/               # 15 座 MLB 3D 球場 4 視角離線渲染預覽圖
```

---

## 完整製作步驟

### Step 1：遊戲解包與字型／繁體中文化
1. 使用 `scripts/core/rdblib.py`、`chklib.py`、`txlib.py` 解析 Switch 版 `RES00.RDI`／`RES10.RDB` 加密容器與 Tegra X1 Swizzled BC7 貼圖。
2. 利用 `translations/` 內已整理好的繁體中文翻譯對照表與下列腳本進行文字與介面中文化：
   - `batch_translate_all.py` / `local_translate_all.py`
   - `translate_modes_ui.py` / `translate_modeselect.py`
   - `gtrans_remaining_baseball.py` / `gtrans_sweep_zero_kana.py`
3. 使用 `font_donor.py`、`font_expand.py`、`font_patch.py` 補齊繁體中文缺字（寫入 `COMMON_FONT.CHK`、`G2D_FONT.CHK`）。

### Step 2：中職 6 隊＋MLB 30 隊 2026 名單與戰力分級
將 `data/2026_cpbl_mlb_rosters.csv`（1,534 筆，含背號、守位、`投手定位(先發/後援)`、投打習慣、國籍與真實球種）透過 `scripts/core/apply_2026_csv_rosters.py` 寫入 `SEN_SCS.CHK`、`SEN_OB.CHK`、`SEN_JPN.CHK`：
- **MLB 30 隊（870 個槽位）**：整體比日職強 1～2 級且維持對戰平衡，替補與先發相近（投手均速 `156.2 km/h`／最低 `153`、控球均 `72.9`、巧打均 `75.6`、力量均 `76.2`）。
- **中職 6 隊（179 個槽位）**：整體對齊日職水準，大幅拉高替補能力地板（投手均速 `149.7 km/h`、控球均 `57.9`、巧打均 `64.2`、力量均 `62.2`），並完整套用 Rebas 2026 實戰球種（3～5 球種）。
- **出生地膚色推論**：依球員出生地／國籍對應 4 種實況野球膚色（台日韓 `0`、歐美 `1`、拉丁 `3`、黑人 `2`）。
- **杜絕 `NoKind` 球種**：嚴格遵守 Konami 原版方向槽（`0x154` 滑球系、`0x156` 曲球系、`0x158` 指叉／變速系、`0x15A` 伸卡系、`0x160` 第二直球／卡特、`0x162` 雙球種），**空槽一律填 `(27, 0)` 而非 `0`**。

```bash
python3 scripts/core/apply_2026_csv_rosters.py
```

### Step 3：36 隊實寫 3D 球衣、胸前隊名與球帽隊徽
1. 依 `scripts/core/pro_uniforms.py` 與 `scripts/core/build_photo_uniforms.py` 將官方棚拍主客場球衣貼圖寫入各隊 `PU_D_*.CHK`：
   - `UNIFORM_uni_*.tsr`（`512×256` BC7）：官方主場球衣真實布料、條紋與滾邊。
   - `UNIFORM_jersey_*.tsr`（`512×256` BC7）：若該槽支援客場貼圖（富邦／統一／兄弟／味全／台鋼／勇士），同步套用官方客場布料。
   - `UNIFORM_logo_*.tsr`（`128×128` BC7）：上半為放大 `86%` 寬度的官方隊徽（球帽／頭盔正面），下半為水平置中粗雙色描邊隊名（胸前字樣）。
   - `UNIFORM_cap_*.tsr`／`UNIFORM_catcher_*.tsr`（`256×256` BC7）：保留原版光影皺褶並轉染球隊主色。
2. **特別提醒**：記得將 **全部 35 隊 `PU_D_*.CHK`**（尤其是常漏掉的紅襪 `PU_D_03112.CHK`）打包進 mod 的 `RES00.RDI`／`RES10.RDB`。

```bash
python3 scripts/core/build_photo_uniforms.py
```

### Step 4：15 座 MLB 3D 球場重建與選場 UI
1. 保留 **15 座熱門 MLB 3D 球場＋內建馬林魚球場（共 16 座）**，不影響日職 12 座主場（僅 `KOBE` 備用槽放芬威球場）。
2. 使用 `scripts/stadium_v2/inject_v2.py` 進行轉模與注入（詳細步驟見 `docs/MLB球場製作流程.txt`）：
   - **觀眾滿座**：統一升級至全遊戲原生最大範本 `SPECTTK.CHK`（**9,580 席／818 區塊**）。
   - **本後／兩側護網**：`KEEP` 保留 `backnet`、`backfence`、`kanaami0_1st_long_pawa`、`kanaami0_3rd_long_pawa`。
   - **停用 `shadow_obj`**：預設關閉（`USE_SHADOW=1` 才啟用），徹底消除 S2Arm GPU 巨大灰色拉伸三角形與彩虹天空破圖。
3. 使用 `scripts/stadium_v2/optimize_all_atari.py` 反向解析 14 座可編輯 `C<STEM>.CHK`（`ATARI` 碰撞檔），依真實 OBJ `-54°～+54°` 外野牆距離與高度調整後，**完整重算 `10×1×10` 均勻空間網格分箱（Re-binning）並強制每格 32-byte 對齊**（徹底通過 Konami 開賽 19 角度射線檢測 `0 misses`、不卡死、不閃退、不穿牆）。
4. 使用 `scripts/stadium_v2/patch_stadium_ui.py` 與 `patch_versus_st.py` 替換 `ORG_STD.CHK`、`CMP_BG_ST/SN*.CHK`、`ST_NAME_*.CHK` 與對戰選場頁 **`VERSUS_ST.CHK`**。
5. 使用 `scripts/stadium_v2/offline_chk_verify.py` 可直接在 Blender EEVEE 離線 1:1 渲染 4 視角檢查，不用每次重開遊戲。

```bash
cd scripts/stadium_v2
STADIUM=fenway python3 inject_v2.py build
STADIUM=fenway python3 inject_v2.py install
python3 optimize_all_atari.py
python3 compact_rdb.py   # 壓縮並校驗 RES10.RDB，確保 bad 0
```

### Step 5：白天藍天白雲＋全 15 座芬威 360° 城市天際線＋統一淺暖紅土與柔和草皮
- `scripts/stadium_v2/skybox.py`：全部 15 座球場統一以芬威波士頓 360° 藍天＋清晰城市天際線緊貼外野包圍（沒有 `p00` 天空槽的球場如大通球場亦會自動借外野槽繪製）。
- `scripts/stadium_v2/inject_v2.py`：剔除 OOTP 原檔泛白的 `Groundcover_Sand_Smooth`，改用 **360° 朝上（`+Y`）暖紅土補地裙邊**（`r=65m～190m`、經 `albedo_gain` 壓暗對齊內野紅土）徹底補滿外野不規則角落與界外區黑洞。
- `scripts/stadium_v2/unify_turf_dirt.py`：將本壘打者圈 `00_bbox.geo`、內野弧 `00_soil.geo`、投手丘 `08_mound_pawa.geo` 全部統一指向同一張紅土貼圖，並針對各球場隨機套用降飽和、不螢光的柔和淺草綠 **`G1～G3` ＋ `D1／D2／D4` 紅土**（日夜成對同色）。

### Step 6：應援曲系統與 2026 名單同步重建
- `scripts/core/build_cheers_v2.py`、`expand_table_b.py`：將 `TABLE_B` 擴充為 24 欄（7 隊各自獨立情境曲表）並實作 ARM64 路由器。
- `scripts/core/rebuild_cheers_2026.py`：直接讀取活體 2026 `SEN_SCS.CHK` 依真實姓名同步重建 `Music_Ouen.bnk`、`Music_Ouen.pck`（`1,613/1,613` 全數 48kHz 立體聲 PCM）與 `main.patched.bin`：
  - **114 / 116 位**中華隊＋中職 6 隊打者皆 1:1 擁有專屬個人應援曲（94 原生槽＋20 位獨立複製 E1；中信兄弟、統一獅、味全龍、台鋼雄鷹、中華隊皆全員補齊），已被取代的舊球員自動清除。
  - **`col 0..16`（日職 12 隊＋MLB 30 隊）100% 還原 Konami 原廠音效**，徹底根除對手（紅襪／MLB）上壘、出局、得分誤播中職情境曲的問題；`col 17..23`（中職 6 隊＋中華隊）各自獨立 56 組專屬情境曲。

---

## 關鍵技術發現與踩雷紀錄
- **不要再寫入 `shadow_obj`**：實機證實寫入 `shadow_obj` 會讓 S2Arm GPU 產生巨大灰色拉伸三角形、彩虹黑天與斜切白霧。
- **隱藏舊場地地面字樣**：務必將 `ad_soil`、`gohanbench` 加入排除清單，才能消除 `Hotto Motto Field KOBE` 等舊字樣。
- **對戰選場 UI 真正讀取的是 `VERSUS_ST.CHK`**：只改 `ORG_STD.CHK` 不會影響對戰模式選場按鈕。
- **`RES10.RDB` 容量控制**：每次批次安裝後記得執行 `compact_rdb.py` 壓縮舊覆寫區塊並驗證 `verify bad 0`。
- **更新模組前先關閉模擬器**：寫入 `RES00.RDI`／`RES10.RDB` 前務必 `pkill -f s2arm-host`，並絕不觸碰 `SaveData/`。
