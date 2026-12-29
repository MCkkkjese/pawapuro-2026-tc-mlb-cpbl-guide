# 《實況野球 2026-2027》球員外觀編碼與編譯規格書（ARM64 反組譯完全驗證版）

> **驗證來源**：本文件所有欄位、位元偏移、寬度、閘控邏輯與數值範圍，皆直接反組譯自 live `/Volumes/威中Mac/本地switch/games/2026-2027/image/mac/main.patched.bin`（`UtlFaceEditProc` 核心函式 **`0x25c51e0`**、**`0x25c609c`**、**`0x25c6600..0x25c6a84`**、**`0x25c6a90`**、**`0x25d2600..0x25dc600`** 與靜態零件表 **`0x53bc998..0x53c1098`**），並交叉驗證於原版 `romfs.std` 的 `SEN_WBC.CHK`（990 名自由組合臉）與 `SEN_MAIN.CHK`（480 名自由組合臉）。
> *註：`main.patched.bin` 內 `file_offset == VA`（`delta = 0x0`）。*

---

## 1. 「代碼 1 / 代碼 2」完整對應結論

| 名稱 | 球員紀錄偏移量（相對於 `0x20`） | 型別 / 長度 | 驗證狀態 | 功能 |
| :--- | :--- | :--- | :--- | :--- |
| **代碼 1：膚色 (`skin`)** | **`+0x11E` 高 4 位元**（`+0x11C` `u64` bits `20..23`） | 4-bit unsigned | **✅ 反組譯驗證** (`0x25c6a28`) | 控制全身與臉部膚色（`0, 1, 2, 3, 5`；同 byte 低 4 bit 為投打）。 |
| **代碼 2：自由臉模 (`face20`)** | **`+0x1C0..+0x1D3`**（`w0` u64 + `w1` u64 + `w2` u32） | 20 bytes / 160 bits | **✅ 反組譯完全解析** (`0x25c6600`) | 控制臉型、眉眼、瞳色、髮型、髮色、鬍子、鬍色、眼鏡／飾品。 |
| **（前置）固定掃描頭模 ID** | **`+0x1C0..+0x1C1`**（`w0` bits `0..15`） | `u16` LE | **✅ 反組譯驗證** (`0x25c6628`) | **`0x0000`** = 自由組合 `face20`；**非零** = 強制套用 Konami 內建專用頭模（大谷 `248`、一朗 `590/591`），忽略其餘欄位。 |
| **（附帶）體型代碼** | **`+0x144` bits `19..24`** | 6-bit unsigned | **✅ 反組譯驗證** (`0x25c6a78`) | 與外觀編輯同時寫入的體型參數。 |

---

## 2. 代碼 1：膚色 (`+0x11E` 高 4 位元) 與投打習慣

反組譯證據：`0x25c6a20: add x9, x9, #0x11c` → `0x25c6a28: bfi x11, x10, #20, #4`（即 byte `+0x11E` 的 bits `4..7`）。

| `skin` 值 | hex 高 nibble | WBC (991) | NPB (480) | 代表球員與用途 |
| :---: | :---: | :---: | :---: | :--- |
| **`0`** | `0x0_` | 140 | 426 | **亞裔標準／黃皮膚**（台/日/韓；如大谷、陳傑憲、金慧成、李政厚） |
| **`1`** | `0x1_` | 383 | 13 | **歐美白人／淺膚色**（澳/義/捷克 100%；如 Jarren Duran、Shay Whitcomb） |
| **`2`** | `0x2_` | 111 | 16 | **黑人／深褐色**（如 Randy Arozarena、Livan Moinelo、R. Martinez） |
| **`3`** | `0x3_` | 277 | 15 | **拉丁美洲／古銅深棕**（如 Juan Soto、Yoan Moncada、Alfredo Despaigne） |
| **`4`** | `0x4_` | 0 | 3 | *幾乎不用（WBC 為 0），建議暫不使用* |
| **`5`** | `0x5_` | **80** | 7 | **小麥色／日曬褐／深黃褐混血**（如 **張奕、Jahmai Jones、Alejandro Kirk、Taijuan Walker、Josh/Bo Naylor**） |

> **低 4 位元投打習慣**：`bit 0 (0x01)`=左投、`bit 2 (0x04)`=左打、`bit 3 (0x08)`=兩打（`0x0`=右投右打、`0x1`=左投右打、`0x4`=右投左打、`0x5`=左投左打、`0x8`=右投兩打）。

---

## 3. 代碼 2：`face20` 完整 160-bit 位元結構表（`+0x1C0..+0x1D3`）

將 `+0x1C0..+0x1D3` 讀取為三個 little-endian 整數：
```python
w0, w1, w2 = struct.unpack_from("<QQI", rec, 0x1C0)
# w0: +0x1C0..+0x1C7 (bits 0..63)
# w1: +0x1C8..+0x1CF (bits 0..63)
# w2: +0x1D0..+0x1D3 (bits 0..31)
```

### 3.1 `w0`（`+0x1C0..+0x1C7`）：基礎頭模與五官位置微調

| 欄位 (word[bits]) | 寬度 / 型別 | 反組譯位置 | WBC 實測 | NPB 實測 | 語意與備註 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`w0[0..15]`** | 16b `u16` | `0x25c6628` | `0`（大谷 `248`） | `0` | **固定掃描頭模 ID**（`0`=自由組合；`SEN_SCS.CHK` 前 718 筆非零） |
| `w0[16..18]` | 3b `u` | `0x25c6a40` | 恆 `0` | 恆 `0` | 保留／基礎分類旗標 |
| **`w0[19..20]`** | 2b `u` | `0x25c670c` | `0..2`（nz=101） | `0..2`（nz=34） | **臉型大分類 (`face_cat`)**：由表 `0x37b4804` 推導 |
| `w0[21..31]` | 11b | — | 恆 `0` | 恆 `0` | 未使用（padding） |
| **`w0[32..37]`** | 6b **signed** | `0x25c68e8` | `0..63`（常用 `62,2,63`） | `0..63`（常用 `55..58`） | **五官位置/大小偏移 A**（2's complement：`>=32` 為負數，如 `56 = -8`） |
| **`w0[38..43]`** | 6b **signed** | `0x25c6908` | `0..63`（常用 `56..59`） | `0..63`（常用 `0,2,62,57`） | **五官位置/大小偏移 B** |
| **`w0[44..49]`** | 6b **signed** | `0x25c6800` | `0..63`（常用 `2,62,4`） | `0..63`（常用 `61..63`） | **五官位置/大小偏移 C** |
| **`w0[50..55]`** | 6b **signed** | `0x25c6820` | `0..63`（常用 `57..62`） | `0..63`（常用 `53..60`） | **五官位置/大小偏移 D** |
| `w0[56..58]` | 3b `u` | `0x25c6928` | 恆 `0` | 恆 `0` | 旗標 E（一般為 `0`） |
| `w0[59..61]` | 3b `u` | `0x25c6840` | 恆 `0` | 恆 `0` | 旗標 F（一般為 `0`） |
| `w0[62..63]` | 2b | — | 恆 `0` | 恆 `0` | 未使用 |

### 3.2 `w1`（`+0x1C8..+0x1CF`）與 `w2`（`+0x1D0..+0x1D3`）：眼、眉、髮、鬍、眼鏡核心區

| 欄位 (word[bits]) | 寬度 / 閘控 | 反組譯位置 | WBC 實測 (990) | NPB 實測 (480) | 語意（含代碼鐵證） |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`w1[0..5]`** | 6b `u`（`eye_shape!=0`） | `0x25c6750` | `0..17` (nz=395) | `0..5` (nz=18) | **左眼瞳色 (`eye_color_L`)**：NPB 96.2% 為 `0`（黑瞳），WBC 39.9% 非零 |
| **`w2[14..19]`** | 6b `u`（`eye_shape!=0`） | `0x25c6788` | `0..17` (nz=395) | `0..5` (nz=18) | **右眼瞳色 (`eye_color_R`)**：與 `w1[0..5]` 同由 `w1[32..39]` 閘控，分佈 100% 鏡像 |
| **`w1[32..39]`** | 8b `u`（必非零） | `0x25c6734` | **`1..64`** (nz=990) | **`1..30`** (nz=480) | **眼睛類型／形狀 (`eye_shape`)**：NPB 55.8% 為 `16`、29.2% 為 `15`；同時閘控左右瞳色 |
| **`w1[6..11]`** | 6b `u`（`beard_id!=0`） | `0x25c6968` | `0..17` (nz=277) | `0..2` (nz=5) | **鬍子顏色 (`beard_color`)**：由 `w1[40..46]` 閘控（無鬍子時強制清 `0`） |
| **`w1[40..46]`** | 7b `u` | `0x25c6948` | **`0..40`** (nz=**680**, **68.7%**) | **`0..31`** (nz=**48**, **10.0%**) | **鬍子／臉頰樣式 (`beard_id`)**：`0`=無；NPB 90% 無鬍子、WBC 68.7% 有鬍子；上限 `40` 與表 `0x53c1098`（`0, 25..40`）完全吻合！ |
| **`w1[12..17]`** | 6b `u` | `0x25c6884` | `0..17` (nz=656) | `0..13` (nz=478, 95%=`1`) | **髮色 1 (`hair_color_1`)**：與 `w2[20..25]` 在 WBC **990/990 (100.0%) 完全相等**！ |
| **`w2[20..25]`** | 6b `u` | `0x25c6888` | `0..17` (nz=656) | `0..13` (nz=478, 95%=`1`) | **髮色同步欄 (`hair_color_sync`)**：編譯時**必須寫入與 `w1[12..17]` 相同的值** |
| **`w1[47..54]`** | 8b `u` | `0x25c6860` | **`1..127`** (nz=990) | **`0..127`** (nz=478) | **主髮型 ID (`hair_style`)**：多樣性最高（89 種），覆蓋 8-bit 範圍 |
| **`w1[18..23]`** | 6b `u`（`brow_shape!=58`） | `0x25c67d4` | `0..17` (nz=364) | `0..8` (nz=14) | **眉毛顏色 (`brow_color`)**：由 **`0x25d47ac: cmp w8, #0x3a (58)`** 100% 鐵證（`0`=黑眉） |
| **`w1[55..61]`** | 7b `u` | `0x25c67b0` | **`0..57`** (nz=935) | **`0..69`** (nz=437) | **眉毛形狀 (`brow_shape`)**：**`58 (0x3A)`** 為不可調色特殊眉型 |
| **`w2[4..9]`** | 6b `u` | `0x25c69b4` | **`0..16`** (nz=**37**, 3.7%) | **`0..13`** (nz=**1**, 0.2%) | **眼鏡／飾品樣式 (`glasses_id`)**：`0`=無；同時閘控 `w1[24..29]` 與 `w2[26..31]` |
| **`w1[24..29]`** | 6b `u`（`glasses!=0`） | `0x25c69d8` | `0..7` (nz=38) | `0..7` (nz=318) | **眼鏡／飾品色 1（鏡片色）** |
| **`w2[26..31]`** | 6b `u`（`glasses!=0`） | `0x25c69fc` | `0..7` (nz=53) | `0..7` (nz=321) | **眼鏡／飾品色 2（鏡框色）** |
| `w2[0..3]` | 4b `u` | `0x25c6a54` | 恆 `0` | 恆 `0` | 保留欄位（寫 `0`） |

### 3.3 靜態零件表（`main.patched.bin` `0x53bc998..0x53c1098`）

| 表位置 (norm / alt) | 零件數 | ID 範圍 | 說明 |
| :--- | :---: | :---: | :--- |
| `0x53bc998` / `0x53bed28` | 25 | `0..24` | 基礎臉型／輪廓表 |
| `0x53c1098` / `0x53bee88` | 17 | `0, 25..40` | 特殊鬍子／副樣式表（`max = 40 = 0x28`） |
| `0x53bcb00` / `0x53bef90` | 52 | `0..51` | 中等數量零件表（眼型／鼻／口相關） |
| `0x53bcdb8` / `0x53bf248` | 5 | `0..4` | 5 階選單（如膚色/類型分類） |
| `0x53bce18` / `0x53bf2a8` | 184 | `0..695` | 擴充零件 ID 映射表 |
| `0x53bde98` / `0x53c0328` | 79 | `0..826` | 主髮型擴充表（對應 UI 提示「髮型形狀 74～78」） |
| `0x53be758` / `0x53c0be8` | 114 (alt 90) | `0..137` | 眉毛／大型零件表 |

---

## 4. 編譯器直接寫入公式（Python 範例）

```python
import struct

def s6(v: int) -> int:
    """Clamp signed offset to 6-bit two's complement (-32..31)."""
    return max(-32, min(31, int(v))) & 0x3F

def pack_face20(
    *,
    fixed_head_id: int = 0,
    face_cat: int = 0,       # w0[19..20]  0..2
    off_a: int = 0,          # w0[32..37]  signed -32..31
    off_b: int = 0,          # w0[38..43]  signed -32..31
    off_c: int = 0,          # w0[44..49]  signed -32..31
    off_d: int = 0,          # w0[50..55]  signed -32..31
    eye_shape: int = 16,     # w1[32..39]  1..64
    eye_color: int = 0,      # w1[0..5] & w2[14..19]  0..17 (0=黑瞳)
    hair_style: int = 21,    # w1[47..54]  1..127
    hair_color: int = 1,     # w1[12..17] & w2[20..25]  0..17 (1=深黑棕)
    brow_shape: int = 6,     # w1[55..61]  0..69 (58=特殊不可調色)
    brow_color: int = 0,     # w1[18..23]  0..17 (0=黑眉)
    beard_id: int = 0,       # w1[40..46]  0..40 (0=無鬍子)
    beard_color: int = 0,    # w1[6..11]   0..17 (beard_id==0 時自動清 0)
    glasses_id: int = 0,     # w2[4..9]    0..16 (0=無眼鏡)
    glasses_col1: int = 0,   # w1[24..29]  0..7  (glasses_id==0 時自動清 0)
    glasses_col2: int = 0,   # w2[26..31]  0..7  (glasses_id==0 時自動清 0)
) -> bytes:
    if fixed_head_id != 0:
        return struct.pack("<QQI", fixed_head_id & 0xFFFF, 0, 0)

    if eye_shape == 0:
        eye_color = 0
    if brow_shape == 58:
        brow_color = 0
    if beard_id == 0:
        beard_color = 0
    if glasses_id == 0:
        glasses_col1 = 0
        glasses_col2 = 0

    w0 = (
        ((face_cat & 0x3) << 19)
        | (s6(off_a) << 32)
        | (s6(off_b) << 38)
        | (s6(off_c) << 44)
        | (s6(off_d) << 50)
    )
    w1 = (
        (eye_color & 0x3F)
        | ((beard_color & 0x3F) << 6)
        | ((hair_color & 0x3F) << 12)
        | ((brow_color & 0x3F) << 18)
        | ((glasses_col1 & 0x3F) << 24)
        | ((eye_shape & 0xFF) << 32)
        | ((beard_id & 0x7F) << 40)
        | ((hair_style & 0xFF) << 47)
        | ((brow_shape & 0x7F) << 55)
    )
    w2 = (
        ((glasses_id & 0x3F) << 4)
        | ((eye_color & 0x3F) << 14)
        | ((hair_color & 0x3F) << 20)
        | ((glasses_col2 & 0x3F) << 26)
    )
    return struct.pack("<QQI", w0, w1, w2)

def set_skin_and_tb(rec: bytearray, tb: str, skin: int):
    low = (1 if tb[0] == "L" else 0) | (4 if len(tb) > 1 and tb[1] == "L" else (8 if len(tb) > 1 and tb[1] == "S" else 0))
    rec[0x11E] = ((skin & 0x0F) << 4) | (low & 0x0F)
```

---

## 5. 遊戲封裝與編譯寫入管線

```text
[CSV / JSON 外觀設定檔]
   │  讀取 skin_code + beard_id + beard_color + hair_style + hair_color + eye_shape/color + brow_shape/color + glasses_id
   ▼
[pack_face20() + set_skin_and_tb()]
   │  寫入 SEN_SCS.CHK (中職6+MLB11) / SEN_OB.CHK (MLB15) / SEN_JPN.CHK (MLB4)
   │  REC_HDR = 0x20, REC_SZ = 524, 外觀位於 +0x11E 與 +0x1C0..+0x1D3
   ▼
[zlib.compress(level=6) -> 更新 CHK hdr +0x18/+0x1C -> rdblib.crypt_bytes(RDI_KEY ^ generate_key(name))]
   │  0x200 sector 對齊追加至 RES10.RDB，更新 RES00.RDI 條目 (global_sector=0x1000000+local, dec_size, flg=0x20)
   ▼
[crypt_bytes(RDI_KEY) 原子寫回 RES00.RDI]  （若 RDB 膨脹則跑 compact_rdb.py 維持 < 6 GB）
```

---

## 6. 給其他 AI 的標準填寫模板（可直接輸出數值 ID！）

### 6.1 CSV 模板

```csv
league,team_abbr,player_name,en_name,skin_code,fixed_head_id,beard_id,beard_color,hair_style,hair_color,eye_shape,eye_color,brow_shape,brow_color,glasses_id,glasses_col1,glasses_col2
MLB,LAD,大谷翔平,Shohei Ohtani,0,248,0,0,0,0,0,0,0,0,0,0,0
MLB,NYY,Aaron Judge,Aaron Judge,5,0,28,1,21,1,16,0,6,0,0,0,0
MLB,PHI,Bryce Harper,Bryce Harper,1,0,31,3,97,3,16,4,13,3,0,0,0
CPBL,中信兄弟,陳俊秀,Chun-Hsiu Chen,0,0,19,0,16,1,16,0,20,0,0,0,0
CPBL,樂天桃猿,威能帝,Pedro Fernandez,3,0,28,0,93,0,9,0,6,0,0,0,0
```

### 6.2 JSON 模板

```json
{
  "schema_version": "2.0-decompiled",
  "players": [
    {
      "league": "MLB",
      "team_abbr": "PHI",
      "player_name": "Bryce Harper",
      "skin_code": 1,
      "fixed_head_id": 0,
      "beard_id": 31,
      "beard_color": 3,
      "hair_style": 97,
      "hair_color": 3,
      "eye_shape": 16,
      "eye_color": 4,
      "brow_shape": 13,
      "brow_color": 3,
      "glasses_id": 0,
      "glasses_col1": 0,
      "glasses_col2": 0
    }
  ]
}
```

> [!NOTE]
> **實務建議**：`beard_color`、`hair_color`、`brow_color`、`eye_color` 皆為 **0..17 的 6-bit 色盤索引**（`0`＝黑／預設深色，`1`＝深棕黑，較大值偏向淺棕／金／紅）；若外部 AI 只有文字描述（例如「濃密棕鬍、金髮、藍眼」），也請保留欄位以便我們的編譯腳本直接查色盤對照表轉換成數值。
