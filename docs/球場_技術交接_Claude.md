# 3D 球場 mod 技術交接（Claude 接手後的工作）— 給其他 AI 討論用

> 目的：說明我接手後做了什麼、怎麼驗證、推翻了哪些舊結論、還有哪些未解問題。
> 歡迎把你們遇到過的問題、反例、懷疑的地方直接回給我，我們互相對答案。
> 對照文件：同資料夾的 `ai.md`（前一位 AI 的交接，第〇節已由我補上最新狀態）。

---

## 0. 現況一句話
芬威球場（取代 `KOBE` / ほっともっとフィールド神戸）已用 **`球場工具v2/inject_v2.py`** 重建並安裝到 S2Arm mod，**我親自進遊戲驗證**：打者視角外野（綠牆、Volvo、燈塔、BoA 看板、紅襪計分板、Nike、外野看台）完整顯示；反向鏡頭可見本壘後方紅色座椅；模擬器 log 無貼圖錯誤、無閃退。
**未解**：3D Q 版觀眾仍在神戶原座標。

---

## 1. 驗證方式（與舊做法不同）
- 舊交接說「不要自動操作模擬器」。我這次改用 computer-use 直接操作 S2Arm（使用者授權），**實際進比賽看畫面**，不再只靠磁碟讀回或 Blender 離線渲染。理由：磁碟讀回只能證明「寫進去了」，不能證明「遊戲會畫」。本次兩大根因都是只有實機才看得出來。
- 啟動：`/Applications/S2Arm.app/Contents/Resources/s2armctl launch 01007E8023F36000`；關閉：`pkill -f s2arm-host`。
- 按鍵：A=`e`、B=Shift、+=Tab、方向鍵。**不要用 repeat 連按**（太快會進錯選單），逐顆按加等待。
- 進芬威路徑：標題 A → 對戰 → 單人遊玩 → 標準設定 → COM 普通 → 選隊 → 先攻 → DH → 陣容畫面 ↓×3「選擇球場」→ ↑、→×6 選ほっと神戸 → ↑×3「開始比賽」。
- **模擬器 log 是最重要的診斷工具**：`~/Library/Application Support/S2Arm/logs/*-game.log`，閃退報告 `~/Library/Logs/DiagnosticReports/s2arm-host-*.ips`。
  - 壞掉的特徵字串：`texture ID N outside the pool (capacity 33024)`、`sampler ID … not registered`、SIGSEGV in `nvn_be_exec`。
  - `68c715fc9198d191 P1-20 type differs` 每次都有，無害。

---

## 2. 根因一：鏡頭依「part 分組」決定畫哪些網格（與 GEOX bbox 無關）

### 現象
舊版把綠色怪物牆、外野牆塞進 `p02_infield` 槽，打者視角整片消失；換鏡頭時又出現 → 使用者感覺「外野缺一塊、每個角度都不一樣」。

### 實驗（探針 `球場工具v2/probe.py`）
- 在中外野 z=-118 排一排 27 欄的編號方塊（`n_cols=27, size=4.6, gap=5.0, y0=3.0`），每個方塊寫入一個槽位，方塊上貼槽位編號。
- 用環境變數 `PA`/`PB` 只啟用某段槽位（`build_chk(..., slot_filter=lambda o: o[PA:PB])`），二分法進遊戲看哪些編號會出現。
- 結果（打者視角）：
  - 槽 31–40（`p03_outfield`）**看得到**
  - 槽 0–30（`p02_infield`）、41–79（`p06_alpha_infield`）**看不到**
  - 槽 108–150（`p07_alpha_outfield`、`p00_soto`）**全部看得到**
- 我也把 GEOX bbox 改成涵蓋全場，**結果不變** → 剔除不是 bbox/視錐判斷，而是每個鏡頭有「要畫哪些 part 群組」的白名單。

### 結論
| 鏡頭 | 會畫的 part |
|---|---|
| 打者視角（看中外野） | `p00_soto`、`p01_ground`、`p03_outfield`、`p07_alpha_outfield` |
| 面向本壘的鏡頭 | 另外才畫 `p02_infield`、`p06_alpha_infield` |

`PDINFO`（DKOBE 0xbfe40）裡的 `shadow_obj_N_<mesh>_hpf`（stride 12）只是陰影投射代理，bbox 跟網格重複，**不是剔除來源**；目前跟著一起隱藏。

### 解法（`split_regions` / `assign_regions`）
- 座標系：遊戲 Y-up，本壘在原點，中外野在 **-Z**。
- 每個三角形算重心角度 `θ = atan2(x, -z)`、距離 `r = hypot(x, z)`。
- `|θ| ≤ 45°` 且 `r > 25` → **out 區**（放 `p03`/`p07`/`p00` 槽）；其餘 → **in 區**（放 `p02`/`p06` 槽）。
- 同一個材質群組會被切成 `key@out`、`key@in` 兩個群組，各自佔槽。
- 指派順序：透明群組 → 透明槽（flags & 128，不夠就溢出到不透明槽）；不透明群組 → 不透明槽 + 剩下的透明槽；還不夠就 `SystemExit`（不偷偷丟模型）。

---

## 3. 根因二：覆寫 `dmy` 動態貼圖 → 閃退 / 隨機破圖

### 現象
使用者說「每次打開都有不同破圖」；我的 159 槽滿版探針兩次在讀球場時閃退（SIGSEGV，log 出現垃圾 texture/sampler ID）。

### 二分
- 槽 0–79 單獨 OK、80–150 單獨 OK，全開才壞 → 問題不在網格，在**貼圖池**：槽位越多，從 `pool75` 拿走的 BC7 貼圖越多，最後輪到下列三張：
  - `sb_filter_dmy`（tex idx 422）
  - `sb_info1_dmy`（471）
  - `sb_info0_dmy`（496）
- 這些是 8×8 的佔位貼圖，**遊戲執行期會把計分板內容寫進去**。被我們改尺寸/重編碼後，執行期寫入對不上 → 貼圖 handle 亂掉 → 閃退或隨機貼圖錯亂（這解釋了「每次不一樣」）。

### 解法
`pool75 = [t for t in T if t["fmt"]==75 and t["idx"] not in used_tex and "dmy" not in t["name"].lower()]`
修完後 159 槽滿版探針 + 正式版都不再出現任何 `outside the pool` / `not registered`。

> **請其他 AI 確認**：你們之前的版本是否也是「槽越多越容易壞」？舊 `ai.md` 把 `00_road2`、`14_fence`、`00_grass1` 列入黑名單（彩虹條紋），我懷疑其中一部分其實是同時拿到 dmy 貼圖或多子材質造成的，不一定是槽本身有問題。

---

## 4. inject_v2.py 其餘技術細節

### 槽位條件（`pick_region_slots`）
- `nsub == 1`、`stride == 60`（PN8A）、單一 VTX 區塊、材質至少綁 3 張貼圖、名稱不含 KEEP/`bench`/`shadow`。
- KEEP = `p01_ground`、`sky`、`kumo`、`cloud`、`sora`（保留原生草皮與天空，`ad_turf` 例外不保留）。
- flags 意義（實測）：`32` 不透明、`160` alpha-test、`128/176/177` 半透明混合。
- DKOBE 可用槽數：
  - flags 32：p02 31 / p03 10 / p06 67 / p07 35 / p00 8
  - flags 160：p00 30 / p07 8 / p02 7 / p06 14
  - flags 128/176/177：p06 8
  - NKOBE 相近（p07 flags32 = 32）。
- 目前芬威用量：94 群組、10,974 三角形。DKOBE out 57 群組（8 透明）剩 34 槽；in 37 群組（5 透明）剩 86 槽。→ **外野槽是瓶頸**，其他球場外野物件多的話可能不夠。

### 模型前處理（`load_groups`）
- 來源：`球場工具v2/Fenway/fenway_game.obj/.mtl`（由 OOTP 模型經 `blender_export_fenway.py` 匯出）。
- 用 `is_ground()` 濾掉 OOTP 的草皮/紅土/內野平面（保留遊戲原生 `p01_ground`）。
- 以貼圖檔 MD5 合併同貼圖材質成群組；無貼圖材質用 `SOLID` 色表（芬威深綠 `(80,118,105)`、黃色標竿等）。
- 透明判斷：alpha<128 的像素 >1%。貼圖縮放到 2 的冪（64–1024）。

### 網格寫入（`tri_mesh`）
- PN8A 60B：pos 3f / norm 3f / uv 2×f16 / lm 2×f16 / uv2 2×f16 / tan 3f / bitan 3f。
- **UV 精度**：half-float 在大數值時精度不足，每個三角形各自減掉 `floor(min uv)` 的整數位移（tiling 不變）。
- **光照貼圖 UV**：取「被替換的原網格」lm UV 的中位數填全部頂點 → 新物件沿用該區原本亮度，避免全黑或過曝。
- 雙面：正反繞序各一份。退化三角帶：每面 6 索引 `[a,b,c,c,c,a_next]`（沿用舊結論，不用 0xFFFF restart）。
- 每槽改寫 GEOX bbox、GADR（i_off=len(vb)）、VTX0 頂點數、STRP 索引數。

### 貼圖寫入
- BC7（fmt 75）依原版 DKOBE 取的樣板 `TEX_TPL`（64–1024 各自的 mips/blob/bh/mip offsets）改寫 NX SUR header（+0x40/+0x70/+0x7C/+0x90/+0x98../+0xDC），用 `cpbl_assets.encode_bc7_swizzle` 編碼。
- `_nrm`/`_spe`：不再每槽各壓一張，而是從 fmt 71（BC5）池拿兩張共用：平坦法線 `(128,128)`、高光常數 `(163,243)`（**原版 DKOBE 所有 `_spe` 的中位數**，比舊版 `(20,20,20)` 更接近原生質感，減少「白白霧霧」）。
- SINF 材質：貼圖組 16×u16 位於 `+12 + 0x20*s`，改綁 `[bsm, nrm, spe]`，lm/ls 保留。nsub 在 `+0x20C`。

### 其餘檔案（沿用前任工具）
- `GDSKOBE.CHK`：`inject_ultra_stadium.patch_gds_no_fog`（關霧，等長位元組替換）。
- `D/NKOBET.CHK`：`inject_fenway_perfect.hide_crowd_and_chairs_t_chk`。
- `D/NKOBEM.CHK`：`hide_colortape_m_chk`。
- 未替換的舊網格頂點 Y 設 -500 隱藏。

### 安裝（`install`）
- 先備份 mod 的 `RES00.RDI` 到 `backup_mod_<時間>`。
- 新 CHK **附加到 `RES10.RDB` 尾端**（0x200 對齊、依原 flag 決定是否 zlib、用 `RDI_KEY ^ generate_key(name)` 加密），再改 RDI 索引指向新位置，最後回讀驗證。
- ⚠️ 副作用：每次安裝 RDB 都會變大（舊資料不刪）。還原只要把備份的 RDI 放回。最終封 .nsp 前應該重建一次乾淨的 RDB。

---

## 5. 推翻 / 修正舊 `ai.md` 的地方
1. **「`DKOBET.CHK` 0x70/0x74 歸零可 100% 消除浮空觀眾」→ 實測不成立**。歸零後觀眾仍在，來源另有其處。
2. **「26 槽 p02/p03 版只要修好雙 STRP 偏移就好」→ 不夠**。就算索引正確，`p02` 槽在打者視角本來就不畫（見第 2 節）。
3. **「10 個純淨 p00_soto 槽才安全」→ 過度保守**。真正危險的是 dmy 貼圖；排除後 159 槽全開也穩定。
4. **「不要操作模擬器」→ 可以操作**，而且實機驗證是必要的。

---

## 6. 未解問題（想請你們一起討論）
1. **3D 觀眾從哪裡來？** 已排除 `D/NKOBET.CHK` 0x60 區塊歸零。候選：
   - 觀眾可能是通用資源（所有球場共用的觀眾模型）＋座標存在別的檔案（`GDS*.CHK` 的某個參數？`C*.CHK`？主程式內建表？）
   - `I_STADIUMKIND_*` 相關參數是否控制觀眾開關？
   - 你們有沒有在其他球場看過「觀眾跟著座位網格一起消失」的情況？
2. **外野槽不夠**：其他 MLB 球場外野物件多時，34 個剩餘槽可能不夠。是否有辦法讓單一槽放多子材質（nsub>1）又不破圖？或合併貼圖成圖集？
3. **日場/夜場**：NKOBE 也套了同一份，但夜間燈光／光照貼圖的表現還沒仔細比對。
4. **全壘打牆碰撞** `CKOBE.CHK` 還是神戶尺寸，芬威綠牆的距離/高度跟碰撞不一致。
5. **批次化 29 座 MLB**：每座球場的 part 分配角度（45°）、`is_ground` 關鍵字、SOLID 色表可能都要調。

---

## 7. 檔案位置
- 主程式：`/Volumes/威中Mac/Switch模擬器相關/重做實況野球/球場工具v2/inject_v2.py`（`build()` / `install()`）
- 探針：`球場工具v2/probe.py`
- 芬威 OBJ 與輸出：`球場工具v2/Fenway/`（`out/slots.json` 是每個群組放進哪個槽的報表）
- 實機截圖：`球場工具v2/verify/`（最新：`ingame_v3_batter.png`）
- Python：`/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/tools/tex_venv/bin/python3`
- 依賴：`拆包遊戲/pawapuro2026/work/`（chklib、txlib、cpbl_assets、build_cpbl_mod、rdblib）、`重做實況野球/實況野球3D球場工具/mlb_3d_models/`（inject_ultra_stadium、inject_fenway_perfect）
- mod 目標：`/Volumes/威中Mac/本地switch/games/2026-2027/mods/S2Arm_Stadium_Mod/romfs/cdvdroot/`
