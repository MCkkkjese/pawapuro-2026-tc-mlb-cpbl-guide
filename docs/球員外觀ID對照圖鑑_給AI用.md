# 《實況野球 2026-2027》球員外觀 ID 實測對照圖鑑（給 AI 精準填表用）

> **資料來源**：直接抽樣自原版 `romfs.std` 的 `SEN_WBC.CHK`（990 名自由臉）與 `SEN_MAIN.CHK`（480 名日職球員）。
> **使用原則**：**請嚴格依照下方 Konami 實測代表球星的數值 ID 配對**，不要自行亂猜超出範圍的數字。

---

## 1. `skin_code`（膚色，寫入 `+0x11E` 高 4 位元）

| ID | 膚色分類 | WBC 人數 | NPB 人數 | Konami 原版代表球員 |
| :---: | :--- | :---: | :---: | :--- |
| **`0`** | 亞裔／黃皮膚標準 | 140 | 426 | 大谷翔平、山本由伸、菊池雄星、陳傑憲、張育成、林昱珉、江坤宇、金慧成、李政厚 |
| **`1`** | 歐美白人／淺膚色 | 383 | 13 | Cal Raleigh、Paul Skenes、Bobby Witt Jr.、Gunnar Henderson、Kyle Schwarber、Clayton Kershaw、Logan Webb |
| **`2`** | 黑人／深褐色 | 111 | 16 | Randy Arozarena、Byron Buxton、Vladimir Guerrero Jr.、Salvador Perez、Livan Moinelo、R. Martinez |
| **`3`** | 拉丁美洲／古銅深棕 | 277 | 15 | Juan Soto、Julio Rodriguez、Jackson Chourio、Sandy Alcantara、Yoan Moncada、Alfredo Despaigne |
| **`5`** | 小麥色／日曬褐／混血 | **80** | 7 | Fernando Tatis Jr.、Manny Machado、Alejandro Kirk、Taijuan Walker、Jahmai Jones、張奕 |

> **禁止事項**：`skin_code=4` 在 WBC 為 0 人，不要使用。中職本土球員只能用 `0`（少數深膚色可用 `5`）。

---

## 2. `beard_id`（鬍子樣式，範圍 `0..40`）

| `beard_id` | 外觀類型（依原版球星反推） | 使用比例 (WBC/NPB) | Konami 原版代表球員 |
| :---: | :--- | :---: | :--- |
| **`0`** | **無鬍子／刮乾淨** | 31% / **90%** | 大谷、山本、菊池、菅野、鈴木誠也、陳傑憲、張育成、林昱珉、金慧成、李政厚、Aaron Judge、Juan Soto、Salvador Perez |
| **`40`** | **濃密完整落腮鬍 (Full beard)** | 高 | Kyle Schwarber、Cal Raleigh、Randy Arozarena、Alejandro Kirk、Vladimir Guerrero Jr.、Fernando Tatis Jr.、Sandy Alcantara、Andres Munoz、Bobby Witt Jr. |
| **`28`** | **修短型絡腮鬍／短全鬍** | 高 | Byron Buxton、Clayton Kershaw、Jackson Chourio、Dante Bichette Jr.、Yoan Moncada |
| **`21`** | **八字鬍／明顯上唇鬍 (Mustache)** | 中 | **Paul Skenes**、Nolan Arenado |
| **`19`** | **短鬍渣／俐落短鬍 (Short stubble)** | 高 | Jarren Duran、Gunnar Henderson |
| **`17`** | **修邊短鬍** | 中 | Taijuan Walker |
| **`15`** | **淡短鬍／山羊鬍 (Light beard)** | 中 | Logan Webb、Andres Machado |
| **`12`** | **下巴小鬍／山羊鬍 (Goatee)** | 中 | Manny Machado |
| **`27`** | **拉丁俐落短絡腮鬍** | 中 | Julio Rodriguez |
| **`11`** | **拉丁俐落短鬍 (偏淡)** | 中 | Livan Moinelo |
| **`9`** | **淡短鬍** | 低 | Mason Miller |

---

## 3. 顏色色盤對照表（`hair_color`, `beard_color`, `brow_color`, `eye_color`）

> **重要規則**：
> - **`hair_color`** 幾乎所有亞裔/黑人/拉丁深髮都填 **`1`**（偶爾 `0`）；**白人/淺髮/棕髮**用 **`3, 4, 5, 6, 17`**！
> - **`beard_color` / `brow_color` / `eye_color`** 的黑/深色是 **`0`**（不是 `1`！）；**亞洲球員 (`skin_code=0`) 不要把 `beard_color` 或 `brow_color` 填成 `3`（淺棕）**！

| 色碼 | `hair_color` (`w1[12..17]`) | `beard_color` / `brow_color` / `eye_color` | Konami 原版代表球員 |
| :---: | :--- | :--- | :--- |
| **`0`** | 純黑（極少用） | **黑／深黑（預設，NPB 96%+）** | 亞裔、黑人、多數拉丁球員的眼/眉/鬍 |
| **`1`** | **黑／極深棕黑（台日韓/黑人/拉丁預設）** | 深棕／深褐黑 | `hair=1`: 所有台/日/韓/黑人/拉丁；`bc=1`: Cal Raleigh、Kyle Schwarber、Alejandro Kirk、Bobby Witt Jr. |
| **`2`** | 淺棕偏暖 | 棕褐色 | 澳洲／加拿大／英國白人球員（Travis Bazzana、Curtis Mead） |
| **`3`** | **金棕色／淺褐** | **中棕／栗棕色** | `hc=3`: Bobby Witt Jr.；`bc/brc/ec=3`: **Clayton Kershaw、Logan Webb、Gunnar Henderson** |
| **`4`** | **紅棕／淺金棕** | **偏紅棕／亮棕** | `hc=4`: Garrett Whitlock、Tarik Skubal；`ec=4`: Pete Crow-Armstrong (`brc=4`) |
| **`5`** | 亮金色（少數） | 亮金／淺色 | `ec=5`: **Pete Crow-Armstrong**、Nolan Arenado |
| **`6`** | **歐美白人標準棕／淺褐（US/AU 最常用）** | 特殊色（幾乎不用） | `hc=6`: **Paul Skenes、Cal Raleigh、Gunnar Henderson、Clayton Kershaw、Logan Webb、Pete Crow-Armstrong** |
| **`16`** | 深灰黑（韓/台少數） | 深褐灰 | Jarren Duran (`ec=16`)、多明尼加／古巴部分球員 |
| **`17`** | 白人淺棕褐（AU 常用） | 偏淺褐 | 澳洲白人球員 |

---

## 4. `hair_style`（主髮型 ID，範圍 `1..127`）

| `hair_style` | 髮型風格參考 | Konami 原版代表球員 |
| :---: | :--- | :--- |
| **`11`** | 極短寸頭／光頭系 | Aaron Judge、Travis Bazzana |
| **`2`** | 日式俐落短髮 | 山本由伸、林柏佑/陳柏昱系 |
| **`16`** | 日式經典短髮 | 菅野智之 |
| **`20`** | 日韓常見短髮 | 菊池雄星、金慧成、柳賢振、古林睿煬 |
| **`33`** | 短髮俐落（亞裔） | 江坤宇 |
| **`34`** | 短髮微蓬 | 張育成、Livan Moinelo |
| **`37`** | 日系短髮 | 小園海斗、大城卓三 |
| **`39`** | **中長／旁分經典（跨族裔最萬用）** | 李政厚、林安可、吳念庭、Cal Raleigh、Pete Crow-Armstrong、R. Martinez |
| **`46`** | 拉丁俐落短髮 | Alejandro Kirk |
| **`72`** | 俐落短髮 | 林昱珉、松本裕樹 |
| **`74`** | 歐美短髮微厚 | Kyle Schwarber |
| **`84`** | 拉丁微短捲 | Sandy Alcantara、Josh Naylor |
| **`88`** | 中長微捲（歐美） | Clayton Kershaw、Nolan Arenado |
| **`93`** | 拉丁短平／球帽下俐落 | Andres Munoz、陳晨威 |
| **`95`** | 厚實短捲／微長 | Vladimir Guerrero Jr.、鈴木誠也 |
| **`97`** | **通用經典短髮（出現次數最高, 148人）** | Julio Rodriguez、Byron Buxton、吉力吉撈・鞏冠、Alfredo Despaigne、Matthew Boyd、Jahmai Jones |
| **`103`** | 拉丁特色捲髮／編髮 | Fernando Tatis Jr.、Yoan Moncada |
| **`105`** | 拉丁短捲 | Salvador Perez、Jackson Chourio |
| **`113`** | 修邊短平頭 | Manny Machado |
| **`127`** | 歐美/拉丁俐落短髮旁分 | Paul Skenes、Juan Soto |

---

## 5. `eye_shape`（眼型）與 `brow_shape`（眉型）常用參考

- **`eye_shape`（必 `>= 1`）**：
  - **`16`**（最通用，488 人）：林昱珉、江坤宇、林安可、吳念庭、Paul Skenes、Cal Raleigh、Kyle Schwarber、Juan Soto、Jackson Chourio、菊池雄星、菅野智之、山本由伸、小園海斗
  - **`15`**（第二常用，190 人）：Randy Arozarena、Alejandro Kirk、Julio Rodriguez、Vladimir Guerrero Jr.、Sandy Alcantara、Stuart Fairchild
  - **`3`**（韓系細長眼）：金慧成、李政厚、柳賢振
  - **`18`**（深邃大眼／黑人＆拉丁）：Livan Moinelo、R. Martinez、Byron Buxton、Salvador Perez、Manny Machado、Aaron Judge
  - **`12`** / **`14`**：Jarren Duran (`12`)、Andres Munoz (`12`)、Fernando Tatis Jr. (`14`)、Taijuan Walker (`14`)、吉力吉撈・鞏冠 (`14`)
  - **`1`**（清秀眼）：陳傑憲
- **`brow_shape`（`0..69`，`58` 強制鎖色為 `0`）**：
  - 常用：`0` (張育成、江坤宇、Logan Webb), `3` (Bobby Witt Jr.、Nolan Arenado), `4` (菅野、Andres Munoz), `6` (陳傑憲、Jackson Chourio), `13` (Paul Skenes、吉力吉撈・鞏冠), `19` (李政厚), `20` (Juan Soto、Livan Moinelo), `34` (Pete Crow-Armstrong), `38` (Sandy Alcantara、Salvador Perez、Jahmai Jones), `40` (Cal Raleigh、Dante Bichette Jr.), `45` (金慧成、柳賢振、古林睿煬、R. Martinez), `51` (Julio Rodriguez、Vladimir Guerrero Jr.、Alejandro Kirk), `55` (Byron Buxton、林安可).

---

## 6. `glasses_id`（飾品／眼鏡欄位，`0..16`）

- 絕大多數球員填 **`0`**（NPB 479/480 為 `0`、WBC 953/990 為 `0`）。
- 只有確定戴眼鏡的球員才設非零（常見 `10`, `11`, `12`, `13`），且 **`glasses_id=0` 時 `glasses_col1` 與 `glasses_col2` 必須填 `0`**。

---

## 7. 直接可用的 5 筆標準範例（其他 AI 照此規格填全聯盟）

```csv
league,team_abbr,player_name,en_name,skin_code,fixed_head_id,beard_id,beard_color,hair_style,hair_color,eye_shape,eye_color,brow_shape,brow_color,glasses_id,glasses_col1,glasses_col2
MLB,LAD,大谷翔平,Shohei Ohtani,0,248,0,0,0,0,0,0,0,0,0,0,0
MLB,PHI,Bryce Harper,Bryce Harper,1,0,40,3,88,6,16,3,38,3,0,0,0
MLB,PIT,Paul Skenes,Paul Skenes,1,0,21,0,127,6,16,0,13,0,0,0,0
MLB,SEA,Cal Raleigh,Cal Raleigh,1,0,40,1,39,6,16,1,40,1,0,0,0
CPBL,中信兄弟,陳琥,Hu Chen,0,0,19,0,16,1,16,0,6,0,0,0,0
```
