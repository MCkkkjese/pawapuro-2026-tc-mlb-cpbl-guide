# 實況野球 2026-2027（Switch / S2Arm Mac）重做計畫 — AI 交接記憶檔

> **給接手 AI 的第一句話**：
> 本檔案整理了使用者與前任 AI 的完整討論脈絡、所有已完成成果、Konami 球場二進位逆向筆記、踩過的坑，以及目前卡點與下一步方向。**動手寫程式前請先完整讀完本檔，避免重複踩雷。**

---

## 〇、最新狀態（2026-12-18 更新，優先於下方舊內容）

**目前實機已部署、並已進遊戲驗證可用的是 `球場工具v2/inject_v2.py` 產出的芬威球場（取代 KOBE）。** 下方第三～六節的「26 槽位／10 槽位」做法已被取代，僅供參考。

### 已整合進本資料夾的東西
- `球場工具v2/`：新版芬威注入工具（主程式 `inject_v2.py`；舊版備份 `inject_v2_bak_0138.py`；`probe.py` 槽位探測；`verify/` 實機截圖，`verify/ingame_v3_batter.png` 為最新打者視角）；`backup_mod_*` 為每次安裝前的 mod 索引備份。
- `應援曲/`：中華隊 35 首、中職 179 位球員、各隊團體應援 MP3（`MP3/`，`_0` 官方版、`_1`～`_3` 現場版；剪掉前奏的版本在 `MP3/中華隊用曲/已剪開頭/`），以及候選清單 .md 與 `給其他AI的任務說明.md`。
- 原位置 `Switch模擬器相關/球場工具v2`、`Switch模擬器相關/應援曲` 留有捷徑（symlink），舊路徑仍可用。

### 執行方式
```
/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/tools/tex_venv/bin/python3 球場工具v2/inject_v2.py
```
會自動備份 mod 的 RES00.RDI 後安裝到 `S2Arm_Stadium_Mod`。

### 兩個關鍵發現（舊版破圖的真正原因）
1. **鏡頭依 part 分組決定畫哪些槽位，與 GEOX bbox 無關**：打者視角只畫 `p00_soto`、`p01`、`p03_outfield`、`p07_alpha_outfield`；`p02_infield`、`p06_alpha_infield` 只有面向本壘的鏡頭才畫。
   → 做法：每個三角形以本壘為原點算角度 `atan2(x, -z)`，中外野線左右 45° 內（且 r>25）放外野槽，其餘放內野槽（`split_regions` / `assign_regions`）。
2. **絕不可覆寫名稱含 `dmy` 的貼圖**（`sb_filter_dmy`、`sb_info0_dmy`、`sb_info1_dmy`，8×8 計分板執行期貼圖）。覆寫會讓模擬器讀到亂碼貼圖／sampler ID → 閃退或「每次開都不同破圖」。
   - 模擬器紀錄：`~/Library/Application Support/S2Arm/logs/*-game.log`，關鍵字 `outside the pool`、`not registered`。

### 其他要點
- flags 160 = alpha-test 材質；flags 128/176/177 = 半透明。可用槽位條件：nsub=1、stride 60、單一 VTX。
- DKOBE 可用槽數：flags 32 → p02 31 / p03 10 / p06 67 / p07 35 / p00 8；flags 160 → p00 30 / p07 8 / p02 7 / p06 14。
- `PDINFO` 的 `shadow_obj_*_hpf` 只是陰影代理，不是剔除來源。

### 尚未解決
- **3D Q 版觀眾仍在神戶原座位**（部分浮在芬威座椅上方）。**更正下方第四節**：把 `DKOBET.CHK` `0x70/0x74` 歸零**並不能**消除觀眾，實測仍會出現，真正來源未找到。
- 其餘 29 座 MLB 球場、中職球場尚未做；最終需封裝為單一 .nsp（不可覆蓋現有 .nsp）。

---

## 一、使用者溝通規則與紅線（務必嚴守）

1. **語言**：一律使用**繁體中文（台灣常用用語）**，回報精簡條列重點，所有檔案附上可點擊連結。
2. **絕對不要碰存檔**：`/Volumes/威中Mac/本地switch/games/2026-2027/SaveData/` 內有使用者遊戲存檔，禁止刪除或覆寫。
3. **不要盲目自動點擊模擬器**：本機 Mac 的 `screencapture -x` 因螢幕錄製權限會報錯，嚴禁盲目送鍵盤指令操作 `s2arm-host`。驗證請改用**磁碟讀回檢查（`txlib.locate`、`geox_tool.parse_geox_meshes`、二進位索引檢查）**或 **Blender 離線渲染**，實機畫面由使用者重開遊戲截圖回報。
4. **每次改完必做自檢**：回報前務必先從磁碟讀回實際寫入的 `RES00.RDI` + `RES10.RDB` 驗證無誤，並誠實列出「已驗證 OK」與「尚未解決／技術限制」。
5. **容量不設限**：使用者明確表示**不用怕檔案太大**，畫質、準確度、完整性優先。

---

## 二、專案總目標與目前完成度

### ✅ 第一階段：已完成並封裝進完整本體 NSP
- **成品路徑**：`/Volumes/威中Mac/Switch模擬器相關/漢化遊戲/實況野球2026-2027_繁中_中職MLB30隊_真應援最終版.nsp`（14 GB）
- **已完成內容**：
  1. **繁體中文漢化**：介面、模式、球員與球隊文字繁中化。
  2. **球隊與陣容**：中職六隊、中華隊（陳威中取代胡智為＋蔣智賢現場實錄應援曲；Fairchild 用陳子豪應援曲；鄭宗哲用彭政閔應援曲）、MLB 30 隊、全數官方隊徽。
  3. **完整應援曲系統（已突破原容量限制）**：
     - 中華隊：制霸天下、誰與爭鋒、遍地開花、藍色風暴、賽前開場與局間（職棒元年主題曲 0:12 起）、上壘／出局／得分／全壘打（兄弟戰歌）／勝利（挺台灣）。
     - 中信兄弟與中職其餘五隊：全體球員應援曲、9 首得分嗆司曲、6 種情境曲（賽前／上壘／出局／得分／全壘打／勝利）皆已對齊正確欄位。

### 🚧 第二階段：3D 球場全面重做（目前進行中）
- **最終目標**：做出 **MLB 30 座真實 3D 球場** ＋ **台灣中職六隊主場＋台北大巨蛋**，並可自由部署於 S2Arm（最終可封裝回完整遊戲檔）。
- **目前進度**：
  - ✅ 已下載全部 **MLB 30 座 OOTP 3D 球場模型＋貼圖**。
  - ✅ 已將 **30 座 MLB 球場繁中顯示名稱** 寫入 S2Arm 主程式 `main.patched.bin`。
  - ✅ 已完全逆向剖析 Konami 球場 `.CHK` 格式（`GEOX`、`STRP`、`NX  SUR ` BC7 擴容、`_nrm`/`_spe` 壓平、`GDS*.CHK` 去霧去旗幟、`D*T.CHK` 清空 3D 浮空觀眾）。
  - 🚧 目前正以 **波士頓紅襪芬威球場（取代 `KOBE` / ほっともっとフィールド神戸）** 作為第一個標竿樣本打磨；尚未批次套用至其餘 29 座 MLB 球場與中職球場。

---

## 三、所有檔案與工具路徑總覽

### 本資料夾（已搬移整合）
- **本記憶檔**：`/Volumes/威中Mac/Switch模擬器相關/重做實況野球/ai.md`
- **3D 球場工具與 30 座 MLB 原始模型**：`/Volumes/威中Mac/Switch模擬器相關/重做實況野球/實況野球3D球場工具/`
  - MLB 30 隊模型庫：`實況野球3D球場工具/mlb_3d_models/`（芬威原始檔在 `Fenway_Park/Fenway_Park_2003/Fenway_Park_2003.obj`）
  - **26 槽位主球場版（最新實驗版）**：
    - `mlb_3d_models/build_fenway_26slot.py`（Blender 編譯 16 組主角＋10 組次要）
    - `mlb_3d_models/inject_fenway_26slot.py`（寫入 13 個 `p02_infield`/`p03_outfield` 單／雙 `STRP` 槽位＋10 個 `p00_soto` 槽位）
  - **10 槽位純淨穩定版（已驗證不會大破圖）**：
    - `mlb_3d_models/build_fenway_perfect.py`
    - `mlb_3d_models/inject_fenway_perfect.py`
  - **核心共用腳本**：
    - `geox_tool.py`（`GEOX` 網格解析）
    - `mlb_3d_models/inject_obj_into_chk.py`（退化三角帶 `STRP` 頂點緩衝建構、隱藏 `*T.CHK`）
    - `mlb_3d_models/inject_ultra_stadium.py`（`GDS*.CHK` XOR `0x5F` 補丁、`1024×1024 BC7` Mip 表）
    - `mlb_3d_models/direct_obj_to_chk.py`（30 隊 MLB 專屬座椅配色表 `TEAM_SEAT_COLORS`、高解析座椅紋理產生器 `make_crisp_seat_im`）
    - `mlb_3d_models/inject_hd_stadium.py`（Blender Z-up → Konami Y-up 座標轉換）
- **底層 Konami 逆向函式庫備份**：`/Volumes/威中Mac/Switch模擬器相關/重做實況野球/libs/`
  - 含 `rdblib.py`、`chklib.py`、`txlib.py`、`cpbl_assets.py`、`build_cpbl_mod.py`、`expand_stadiums_100.py`、`build_full_nsp.py` 等全部腳本。

### 系統執行環境與實機遊戲路徑（請保持原地勿移動）
- **Python 虛擬環境**（含 `numpy`、`PIL`、BC7 編碼器）：
  `/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/tools/tex_venv/bin/python3`
- **Blender 5.2.3 LTS（Metal GPU）**：
  `/Applications/Blender.app/Contents/MacOS/Blender`
- **原始拆包工作區**（`build_cpbl_mod.RepackRdiIndex()` 讀取原版 `.CHK` 來源）：
  `/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/work/`
- **S2Arm 實機遊戲目錄**：`/Volumes/威中Mac/本地switch/games/2026-2027/`
  - **實機 Mod 目標**：`/Volumes/威中Mac/本地switch/games/2026-2027/mods/S2Arm_Stadium_Mod/romfs/cdvdroot/`（`RES00.RDI` + `RES10.RDB`）
  - **已漢化球場名稱主程式**：`/Volumes/威中Mac/本地switch/games/2026-2027/image/mac/main.patched.bin`（備份：`main.patched.bin.stadium_names.bak`）
  - **存檔（勿動）**：`/Volumes/威中Mac/本地switch/games/2026-2027/SaveData/`

---

## 四、Konami 實況野球 3D 球場二進位逆向聖經（必讀！）

### 1. 檔案架構（以神戶 `KOBE` 為例，實機打包在 `RES00.RDI` + `RES10.RDB`）
- **`DKOBE.CHK` / `NKOBE.CHK`**：白天／夜間主球場 3D 檔案（約 724 個 `GEOX` 網格、616 張 `NX  SUR ` 貼圖、3 個 `SINF` 區塊）。
  - 保留 `sky` / `kumo` / `cloud` / `sora`（天空球）與 **`p01_ground`**（原生深淺草皮、紅土、壘包、本壘板、白線、球員陰影——保留原生草皮最穩定且最漂亮！）。
  - 其餘舊日職建築頂點 Y 全部設 `-500.0` 即可徹底隱藏。
- **`GDSKOBE.CHK`**：球場設定檔。`0x10` 為 `GDS` 區塊，`0x20` 起全部位元組與 **`0x5F` 做 XOR** 即為 ASCII 明文設定！（後面 `0xcc0` 為 `GLI` 定位點，**務必使用純位元組等長替換，不可改變總長度！**）
  - **關鍵陷阱**：不可用 `.decode("ascii", errors="ignore")` 再編碼，否則會丟掉補零位元組造成長度不符而靜默失效！必須做純 `bytes.replace`。
  - 實用參數：`F_FOG_DAY_ENABLE 0`、`F_FOG_DAY_DENSITY 0.000000`、`F_FOG_DAY_MAXOPACITY 0.000000`（以及 `DAYCLOUD`/`NIGHT`/`NIGHTCLOUD` 同理）、`F_SMDV_SPECULARRATE 0.150000`、`I_STADIUMKIND_MAJOR 1`、`I_STADIUMKIND_CHEERFLAG 0`、`I_STADIUMKIND_CHEERINGCURTAIN 0`、`I_STADIUMKIND_SCOREBOARDFLAG 0`（關閉空中飄浮日本旗幟）。
- **`DKOBET.CHK` / `NKOBET.CHK`**：1F 舊椅子網格＋**3D 浮空觀眾座位座標表**！
  - `0x60` 為 `000\x00` 區塊（58,656 bytes），`0x70` 存觀眾看台區塊數（原 51）。把 `0x70` 與 `0x74` 寫成 `0, 0` 即可 **100% 消除全部浮空舊 3D 觀眾**！
  - 未來若要在新球場擺放新 3D 觀眾，就是改寫這個 `0x60` 區塊的看台四邊形 `(X, Y, Z)` 座標。
- **`DKOBEM.CHK` / `NKOBEM.CHK`**：舊球場彩帶網格（`colortape`），將頂點 Y 設 `-500.0` 隱藏。
- **`CKOBE.CHK`**：`ATARI` 全壘打牆與場地物理碰撞檔，**絕不可清空**（否則球會穿牆掉出界外）。

### 2. `GEOX` 網格與 `STRP` 索引格式
- **頂點格式**：使用 `PN8A`（`stride = 60` bytes：pos `3f` + norm `3f` + uv `2f16` + lm `2f16` + uv2 `2f16` + tan `3f` + bitan `3f`）。避免使用 `PN0A`（68 bytes，地板專用著色器會過度泛白）。
- **退化三角帶（Degenerate Triangle Strip）**：Konami `STRP` **不支援 `0xFFFF` primitive restart**！每面三角形必須寫成 6 個 `uint16` 索引：`[a_k, b_k, c_k, c_k, c_k, a_{k+1}]`，徹底杜絕拉絲破圖。
- **多子材質 `GEOX`（`MAT0/VTX0/STRP0`、`MAT1/VTX1/STRP1`）**：
  - 頂點緩衝直接串接：`v_blob_0 + v_blob_1`，`GADR` 的 `i_off` = `(v_cnt_0 + v_cnt_1) * 60`。
  - **關鍵陷阱**：`STRP1` 的索引是**全域頂點偏移（必須 `+ v_cnt_0`）**，且 `STRP0` 與 `STRP1` 之間**嚴禁夾帶 16B 補零**（必須精確切 `ic * 2` bytes）！
- **單面背面剔除**：Konami 引擎會嚴格剔除背面三角面。SketchUp/OOTP 模型常有翻轉法線，建議將 `tris` 追加反向繞序 `np.concatenate([tris, tris[:, ::-1]], axis=0)` 強制雙面渲染。

### 3. `NX  SUR ` 貼圖擴容與法線／反光壓平
- **強制擴容至 `1024×1024 BC7`（已驗證 100% 穩定）**：
  - 任何 `fmt=75`（BC7 sRGB）`_bsm` 貼圖（原本 `64`/`128`/`256`/`512`）皆可動態擴容至 `1024×1024`（`mips=11, blob=0x155E00, bh=4`），寫入 `c+0x40, +0x70, +0x7C, +0x90, +0x98..+0xC0, +0xDC` 並更新 `sizes[t_si]`。
  - 進階可實驗升級 `2048×2048 BC7`（`mips=12, blob=0x555E00`）以大幅拉高清晰度。
- **必須同步壓平 `_nrm` 與 `_spe`（重大發現！）**：
  - 每個槽位除了 `_bsm`（`fmt=75`），還綁著舊球場的 `_nrm`（法線凹凸貼圖，`fmt=71`）與 `_spe`（反光貼圖，`fmt=71`）。
  - 如果只換 `_bsm` 沒壓平 `_nrm`/`_spe`，會發生「本壘後方綠色護牆上印滿舊停車場汽車浮雕（`be_soto_car_nrm`）」或「全場樹皮／石牆凹凸與白光過曝」。
  - 解法：把同槽位綁定的 `_nrm` 全填 `(128, 128, 255, 255)`、`_spe` 全填 `(20, 20, 20, 255)`（透過 `cpbl_assets.encode_bc7_swizzle` 編碼）。
- **槽位匹配務必用 `tex_by_chunk[cp2]`**：不要用正規表達式抓貼圖名（部分貼圖名稱前有 ASCII 字元會被 regex 誤匹配），直接用 `chklib.textures` 的 chunk offset 精準對應，回溯掃描遇 `h8[:4] == b"GEOX"` 停止。

### 4. `DKOBE.CHK` 槽位安全性實測清單
- **10 個已驗證 100% 零彩虹、零偏移的純淨 `p00_soto` 槽位**：
  `03_forest_R (70)`、`02_forest_R (62)`、`03_foreground (66)`、`01_building_1 (53)`、`00_cars (5)`、`06_tree_R (77)`、`00_light (17)`、`00_road1 (21)`、`00_distant1 (9)`、`00_sotoGround (47)`。
- **黑名單（絕不可用）**：`00_road2 (43)`（多子材質會出彩虹條紋）、`14_fence (98)`、`00_grass1 (13)`。
- **關於 `p02_infield` / `p03_outfield` 槽位**：
  - 全部 159 個 `stride=60` 網格頂點皆在世界座標，但先前 26 槽位版首次測試破圖是因為「雙 `STRP` 的 `STRP1` 漏加 `+ VTX0` 且混入 16B 補零」。
  - 該 Bug 在 2026-12-18 00:20 已於 `inject_fenway_26slot.py` 修完並通過磁碟雙 `STRP` 索引讀回驗證，但**使用者尚未重測修正後的 26 槽位版**（若某些 `p02_infield` 槽位在特定鏡頭仍被遊戲視角剔除，建議優先保留 `p03_outfield`＋10 個 `p00_soto`，或逐一篩檢無剔除的 `p02_infield` 槽位）。

---

## 五、討論與迭代過程摘要（我們怎麼走到這裡的）

1. **自建球場階段（已放棄）**：最初嘗試用程式從零建模台北大巨蛋與中職球場，結果比例失真、四不像，使用者決定改為**直接拿現成高品質 3D 球場（OOTP 3D Ballparks）**來轉檔注入。
2. **取得 OOTP 30 座 MLB 3D 模型**：使用者透過內建瀏覽器登入論壇，我們下載並整理了全 30 座 MLB 3D 球場。
3. **芬威球場（`KOBE`）迭代歷程**：
   - **v1（單一圖集注入）**：出現 `0xFFFF` 拉絲破圖 → 改 6 索引退化三角帶解決；出現 `PN0A` 全白洗掉 → 改 `PN8A` 並保留原生 `p01_ground` 解決。
   - **v2（13 槽位）**：本壘上方屋頂擋住守備俯瞰鏡頭 → 濾除 `c.y < 14, c.z > 12, |c.x| < 60` 解決；`road2`/`fence`/`grass1` 導致開場彩虹條紋 → 嚴格縮回 10 個純淨 `p00_soto` 槽位解決；OOTP 原始內野殘留平面導致右外野延伸進本壘的巨型灰三角形與白色斜切片 → 在 `clean_geometry()` 硬性清空界內草皮與本壘周圍（`r < 85m` 界內＋`r < 14m` 本壘）解決；藍椅 → 改紅襪深紅 `1024×1024` 座椅解決。
   - **v3（10 槽位自檢版）**：自檢抓出大螢幕因細針三角面導致 Smart UV 壓扁成黑圖 → 濾除退化針狀面＋`scale_to_bounds=True` 解決，大螢幕 `BOGAERTS` / `MUSGROVE` / `NIKE` / `VOLVO` 清晰亮燈；自檢抓出 `GDSKOBE.CHK` 霧氣因 ASCII 轉碼失效 → 改純位元組替換解決。
   - **v4（抓出汽車浮雕＋外野白帶＋浮空觀眾）**：使用者回報本壘後方有奇怪圖案、外野牆下方整排白色、還有浮空小人與旗幟 → 查出元兇分別是 `be_soto_car_nrm` 未壓平、`Default_Material` 純白底牆＋原生草皮邊緣露白、以及 `DKOBET.CHK` `0x60` 觀眾座標表未歸零 → 全數修補完成。
   - **v5（26 槽位主球場版）**：為突破 10 槽位畫質與 `p00_soto` 色調限制，開啟 13 個 `p02_infield`/`p03_outfield` 單／雙 `STRP` 槽位（16 大主角 1:1 原圖零烘焙直塞＋10 組次要 `1024×1024`）。第一次忘加雙 `STRP` 全域頂點偏移導致破圖，隨後已修正並通過磁碟二進位索引自檢（目前就停在這個最新狀態）。

---

## 六、給下一位 AI 的建議下一步

1. **先請使用者重開遊戲確認目前 S2Arm 裡已部署的「修正版 26 槽位芬威球場」**：
   - 若畫面已正常、銳利且無破圖 → **直接以此為黃金範本**，把這套流程寫成批次腳本套用到其餘 29 座 MLB 球場。
   - 若發現部分 `p02_infield` 槽位在特定攝影機視角會被剔除消失 → 立刻跑 `inject_fenway_perfect.py` 切回 10 槽位純淨版，並在 10 個純淨 `p00_soto` 槽位上將貼圖從 `1024×1024` 升級到 **`2048×2048` BC7**（4 倍像素），兼顧 100% 穩定與超高畫質。
2. **進階收尾項目（等芬威定案後）**：
   - 批次生成全部 **MLB 30 座球場**（使用 `direct_obj_to_chk.py` 內建的 30 隊專屬座椅配色表）。
   - 若使用者需要，進一步研究 `DKOBET.CHK` `0x60` 觀眾座標表，將 3D 小人重新擺回新球場看台上；以及調整 `C*.CHK` 全壘打牆物理碰撞尺寸。
   - 最後如需「不掛 Mod 直接封裝成完整 NSP」，可用 `libs/build_full_nsp.py` / `libs/merge_mod_to_nsp.py` 整合輸出。
