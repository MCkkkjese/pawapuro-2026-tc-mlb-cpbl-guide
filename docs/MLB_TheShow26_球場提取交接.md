# MLB The Show 26（Switch）球場資產提取交接說明

> **產出日期**：2026-12-23  
> **目標**：從已解包的 *MLB The Show 26*（Switch v1.0.9）`romfs.std` 提取 3D 球場模型、貼圖與牆面碰撞資料，評估並轉為 `.obj` + `.png` 導入《實況野球 2026-2027》`球場工具v2/inject_v2.py`。

---

## 1. 已完成的解包資訊（不用重拆）

- **遊戲來源 NSP**：`/Volumes/威中Mac/Switch模擬器相關/遊戲庫/[NS]美国职业棒球大联盟 26/`
  - 本體：`[APP][0100AA7024094000][1.0.1][US][21.2.0].nsp`（3.9 GB）
  - 更新：`[UPD][0100AA7024094800][1.0.9][US][22.1.0].nsp`（26 GB）
  - DLC：`1DLC/[DLC][0100AA7024095001][1.0.0].nsp`（119 KB）
- **Title ID / 版本**：`0100aa7024094000` / `v1.0.9`（`update 589824`）
- **解包工具**：`/Applications/S2Arm.app/Contents/Resources/Engine/Binaries/Reader/nx_unpack`
- **使用金鑰**：`/Volumes/威中Mac/Switch模擬器相關/ProdKeys資料夾/ProdKeys.-v22.5.0龍神模擬器/prod.keys`
- **已解包完整 RomFS 映像**：
  - `/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/mlb26_unpack/romfs.std`
  - **規模**：**82,782 個檔案，35,126 MB（約 34 GiB）**，已完整解包（另註：`/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/mlb26/work/` 內保留先前中文化翻譯檔，勿覆蓋）。
- **專用 Python 環境**：`/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python`（含 `etcpak`, `texture2ddecoder`, `PIL`, `numpy`）

---

## 2. `romfs.std` 讀取方式（標準 Switch RomFS header）

不建議把 35 GB 全部展開到硬碟，建議用 Python 直接讀 RomFS 索引按需抽檔：
```python
hdr = f.read(0x50)
_, _, _, dir_off, dir_sz, _, _, file_off, file_sz, data_off = struct.unpack("<10Q", hdr)
```
- Directory entry：`<6I` = `(parent, sibling, child_dir, child_file, hash_next, name_len)` + `name`
- File entry：`<IIQQII` = `(parent, sibling, data_off_rel, size, hash_next, name_len)` + `name`
- 實際資料位置：`data_off + data_off_rel`

---

## 3. `romfs.std` 結構與球場檔案分布

### 3.1 頂層資料夾
| 資料夾 | 檔案數 | 總大小 |
|---|---|---|
| `NSW` | 64,437 | 27,180.6 MB |
| `PS4` | 2,760 | 5,220.6 MB |
| `CROSS` | 7,184 | 1,909.9 MB |
| `PS5` | 10 | 429.6 MB |
| `AND` | 7,947 | 189.6 MB |
| `FLUX` | 297 | 153.3 MB |
| `FRONTEND` | 145 | 43.2 MB |

### 3.2 主要副檔名（全遊戲）
- `.tex`：37,328 檔（8,226.3 MB）
- `.mod`：25,007 檔（1,779.6 MB）
- `.xml`：5,858 檔（43.0 MB）
- `.json`：1,094 檔（241.3 MB）
- `.bin`：816 檔（54.0 MB）
- `.cb`：球場相關碰撞／牆面／鏡頭 binary

### 3.3 球場資料夾（已確認非常輕量、Switch 已減面！）
- 共匹配到 **40,373 個球場相關檔案（4,864.0 MB）**。
- 共同資產：`NSW/STADIUMS/PROPS`（476.1 MB）、`NSW/STADIUMS/COMMON`（432.0 MB）。
- 各隊球場獨立存放在 `NSW/STADIUMS/<隊伍代碼>/`（每座約 **30–46 MB**）：
  - 例：`CHC` 46.6 MB、`HOU` 39.6 MB、`TEX` 38.4 MB、`PIT` 36.7 MB、`BOS` 36.4 MB、`STL` 35.7 MB、`CLE` 35.5 MB 等。
- 跨平台碰撞／牆面／鏡頭放在 `CROSS/STADIUMS/<隊伍代碼>/`。

---

## 4. 樣本解剖：Fenway Park (`BOS`)

`NSW/STADIUMS/BOS/` 共 **382 個檔案、36.4 MB**；頂層核心檔案如下：

| 路徑 | 大小 | Magic / 檔頭 | 推測用途 |
|---|---|---|---|
| `NSW/STADIUMS/BOS/SCENE.0.MOD` | **4.27 MB** | `IFF0MODL` | 球場主要 3D 幾何網格（vertices / indices） |
| `NSW/STADIUMS/BOS/SCENE.MOD` | **0.27 MB** | `IFF0MODL` | 場景層級／材質與網格索引 |
| `NSW/STADIUMS/BOS/CROWD_NIGHT.MOD` | 0.48 MB | `IFF0IFF0` | 夜間觀眾網格 |
| `NSW/STADIUMS/BOS/TEXTURES_COLOR.TEX` | **11.33 MB** | `TX12NSW\x00` | Switch 貼圖包（底色貼圖） |
| `NSW/STADIUMS/BOS/GRASSPATTERNORTHO.TEX` | 0.94 MB | `TX12NSW\x00` | 俯視草皮割紋貼圖 |
| `NSW/STADIUMS/BOS/FLUX_LIGHTMAPS.TEX` | 5.16 MB | `TX12NSW\x00` | 光照貼圖（可參考或忽略） |
| `NSW/STADIUMS/BOS/FLUX_LIGHTMAPS_BINDINGS.FBN` | 0.02 MB | `FluxBinaryFileV1` | 光照貼圖綁定資訊 |
| `NSW/STADIUMS/BOS/PROPS.XML` | 0.06 MB | `<?xml version="1` | 球場物件擺放設定（明文 XML） |
| `NSW/STADIUMS/BOS/LOCATOR.BIN` | 0.01 MB | binary | 場地定位點 |
| `NSW/STADIUMS/BOS/SCOREBOARD*.SCR` | 0.01 MB ×3 | binary | 計分板設定 |
| `CROSS/STADIUMS/BOS/WALLS.CB` | **0.02 MB** | binary | **全壘打牆幾何／距離／高度** |
| `CROSS/STADIUMS/BOS/STADIUM.CB` | **0.29 MB** | binary | 球場整體碰撞資料 |
| `CROSS/STADIUMS/BOS/CAMERA.CB` | 0.01 MB | binary | 鏡頭資料 |
| `CROSS/STADIUMS/PHYSMTL/BOS_PHYSMTL.FSO` | 0.01 MB | `CSOa` | 物理材質 |

子資料夾：`CROWD/`（206 檔, 6.4 MB）、`PROPS/`（152 檔, 6.4 MB）、`SCOREBOARD/`（12 檔, 1.1 MB）。

---

## 5. 建議下一位 AI 的執行步驟

1. **先以 `BOS`（芬威）做 PoC**，直接從 `romfs.std` 抽出上述 6–7 個核心檔案到暫存目錄。
2. **逆向並撰寫 `TX12NSW\x00` 貼圖解包腳本**（`.TEX` → `.png`）：
   - Switch 版高機率是 **Tegra X1 Block-Linear** 排列的 BC1/BC3/BC7（參考 `mlb26/work/build_mlb26_nsp.py` 裡已有的 `tegra_bc_off()` 實作）。
   - 解出 `TEXTURES_COLOR.TEX` 與 `GRASSPATTERNORTHO.TEX` 即可立刻驗證顏色、廣告看板、綠色怪物真實色調與草皮圖樣！
3. **逆向並撰寫 `IFF0MODL` 幾何解析腳本**（`SCENE.MOD` + `SCENE.0.MOD` → `.obj` + `.mtl`）：
   - `IFF0MODL` 是典型 chunk-based IFF 容器，找出 submesh、vertex buffer（position/normal/UV）、index buffer 與材質名稱。
4. **逆向 `CROSS/STADIUMS/BOS/WALLS.CB`**：取得官方精確的全壘打牆折線座標與牆高，對齊實況野球 `C*.CHK`。
5. **PoC 成功後**：
   - 先評估頂點數／貼圖數是否能塞進 `球場工具v2/inject_v2.py` 的 `D*.CHK`／`N*.CHK` 槽位（必要時減面或合併 atlas）。
   - 嚴格遵守 `AI_HANDOFF_2026_1222.md` 的鐵律：不改 `C*.CHK` 內野 40 格（`iz>=6`）、`RES10.RDB < 5 GiB`、`RDI overflow = 0`、不動受保護的應援曲與主程式。

---

## 6. 相關參考檔案
- 實況野球專案交接檔：`/Volumes/威中Mac/實況野球2026/AI_HANDOFF_2026_1222.md`
- 實況野球球場注入工具：`/Volumes/威中Mac/實況野球2026/球場工具v2/inject_v2.py`
- 既有 Tegra BC 函式參考：`/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/mlb26/work/build_mlb26_nsp.py`

---

## 進度更新（2026-12-23，Claude）：格式已全部解開，八座球場已匯出，**尚未安裝進實況**

工具在 `重做實況野球/TheShow球場/`（romfs.std 只讀，不展開）：
- `romfs.py` 檔案索引；`tex26.py` 貼圖；`model26.py` 模型；`座椅.py` 座位；`場景26.py` 組成整座球場；`匯出.py BOS NYY …` 產生 `匯出/<碼>/` 的 OBJ＋MTL＋PNG 和 `預覽/*.jpg`；`比較.py` 和現行芬威並排。
- **TX12NSW**：每筆 0x140 位元組；解壓大小看 +0xC0（不是 +0x50）、壓縮大小 +0xC4、位移 +0x124、格式 +0x12C：13=BC1、7=BC3、22=BC7、**89=ASTC 6×6**。資料是 LZ4，大圖分成多塊且後塊會引用前塊。
- **IFF0MODL**：SCENE.MOD 放描述、SCENE.0.MOD 放頂點和索引。單位英呎，**原點在投手板**，本壘在 z=+63.64；中外野 −z、右外野 +x。圖層名在 STRGLAYR、零件對圖層在 INT0DGRP。`none` 材質、occlusion、PHDepthOnly、PHGrassshadow、PHpattern 不畫。
- **座位**：CROWD_NIGHT.MOD 的 VOIDCWDS（區）、VOIDCWDR（排：起點、步長、座位數＝+12 的低 8 位元）；椅子顏色在 CROWD/CHAIRS。
- **WALLS.CB**：0x48 起是頂點（float32×3，英呎），芬威 167 點，已存 `牆_BOS.npy`；三角形索引尚未解。

評估（三角形／材質）：芬威 7.0萬/188、洋基 8.9萬/201、天使 6.6萬/265、大通 5.4萬/97、市民銀行 9.1萬/280、信託 7.6萬/151、T-Mobile 12.4萬/198、道奇 8.0萬/124（已去掉開特力水桶等小道具）。現行芬威約 4.0 萬。
實況槽位（外野＋內野＋天空）：KOBE 233、KURASHIKI 139、MATSUYAMA 185、PFONE4 51、BLUE 29、PFONE2 54、PFONE1 60、DECK 95 → 芬威、道奇最好裝；其他要把小貼圖拼成大圖（不縮小），或換到槽位較多的檔。
待做：大螢幕藍底「2x1」和跑馬燈是佔位圖，要換成真畫面；PHI/ATL/ARZ 本壘後方護網要改半透明；夜間版、觀眾、碰撞；RES10 只剩約 82 MB。

## 注入遊戲（2026-12-23，現行 1223i）
- 已安裝：芬威（The Show 26 模型 → KOBE 槽）、洲際棒球場（台灣球場第四版 → AZUMA 槽，取代庫爾斯；球場名稱、縮圖、主場綁定還沒改）。
- 重建：`TheShow球場/芬威.py`、`TheShow球場/台灣注入.py 洲際 AZUMA`，成品在 `TheShow球場/輸出/`；共用程式 `注入.py`。
- 離線出圖：`檢查圖.py KOBE|AZUMA 輸出.jpg D|N 遠|近`（庫爾斯槽的本壘線有缺口是預覽程式的誤差，原廠檔也一樣）。
- 安裝：`裝球場.py`（只試算）、`裝球場.py apply`（要先關模擬器）。寫進 RES10 空位，檔案不變大（5,285,956,608）。之後一定要跑 `libs/stamp_version.py`。
- 還原：放回 `TheShow球場/備份_1223_202504/RES00.RDI`（1223f；不要還原成 1223h，會閃退）或 `備份_1223_203909`（1223g）。
- 碰撞：內野 40 格與原廠一致；芬威左外野 94.3 m、綠色怪物 11.2 m。
- 注意：草皮網格不能用長條三角形（最長 8 m）；AZUMA 的草、土是半透明材質，草下面不能再墊紅土；地面比白線低 1.2 cm。
- 1223g 日間已進遊戲看過：兩座都能開賽，觀眾、白線、看板正常。發現的問題在 1223h 修正，**1223h 的洲際載入時會閃退，已由 1223i 取代；1223i 還沒進遊戲確認**。
- 透明規則（遊戲實測）：只有 p06/p07 的透明槽正確；p00 最先畫，透明處會露出天空色（只能放背後是天空的東西）；p02/p03 就算把旗標改成透明也無效，會變成整片深藍。`注入.py` 的 `assign`、`tight` 照這個規則分槽；天際線用 `skyline` 切成實體面。
- 庫爾斯槽的本壘圈、投手丘材質要 7 張貼圖，內野紅土只有 6 張。1223h 直接複製材質 → 遊戲讀到空貼圖閃退（SIGSEGV）。1223i 改成把形狀併進紅土網格（`ground(merge=)`），材質不動；`check()` 會擋下貼圖數或場地著色器和原廠不同的檔。
- 原廠透明槽（p07 joint）放貼牆標誌，1223h 夜間實測變黑色方塊 → 1223i 用 `bake()` 把標誌和牆面合成不透明貼圖。貼牆的東西一律這樣做，不要靠透明槽。

## 現行 1224b（2026-12-24；1224a＋洛磯螢幕字修正）：15 座 MLB 全部重建（離線檢查通過，未進遊戲確認）
- 重建：`造球場.py 代碼`（芬威另用 `芬威.py`，之後跑 `清投影.py`）；T 檔 `清觀眾檔.py`；檢查 `檢查球場.py D|N 底檔名`（裝前必過）；安裝 `KEEPN=10 裝球場.py apply 全部代碼`；再 stamp_version。
- 1223k 看起來壞掉的原因：
  1. `_L_stairs`／`_S_stairs` 帶特殊旗標的槽，有觀眾時遊戲不畫 → 螢幕、黑牆、看台消失。現在 `_dead()` 不用這些槽。
  2. 地面大圖（_lym）遊戲讀頂點 @40 的座標，不是 @32 → 草皮、紅土、烘進去的陰影全部錯位、和舊球場重疊。現在兩組都寫。
  3. 舊球場護網和 `shadow_obj` 投影網格沒清 → 奇怪陰影。只能清「還是原樣」的，教士、大都會有新零件放在名字帶 kanaami 的槽。
  4. T 檔的舊觀眾沒清（舊工具寫死神戶的長度）。
  5. 預覽程式犯了同樣的錯（讀 @32、照畫死槽、跳過步距 64），所以以前檢查不出來；`球場預覽/scene.py` 已修。
- SPECT 的 HS（高校）、NM 變體也換成同一套座位。DBLUEB、DSHIMINB、DSCHOOLB/C 是祭典版，保留原廠。
- 佔位圖（ALOOTS、OOTS、TEX_B、BatterName…）在 `screen()` 換成隊名看板。
- 已知：道奇夜間外野燈沒有光暈（槽裡沒有可用的光暈網格）；開頂球場（響尾蛇、水手、太空人）刻意做成開頂。
- 還原 1223k：放回 `TheShow球場/備份_1224_002058/RES00.RDI`（要先關模擬器）。比對圖在 `TheShow球場/比對圖_1224a/`。
