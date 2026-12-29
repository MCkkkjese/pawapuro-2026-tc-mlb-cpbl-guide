---
name: pawapuro2026-image-text-pipeline
description: 實況野球2026 圖片日文改繁中的流程（貼圖中文化/ 資料夾）、安裝與還原方法、刻意沒翻的部分
metadata:
  type: project
---

主畫面等文字是烘焙在 CHK 貼圖裡，不是字串。2026-12-23 起用 `重做實況野球/貼圖中文化/` 全遊戲處理（舊的 `拆包遊戲/pawapuro2026/work/translate_modeselect.py` 只做過 59 張，已被取代）。細節見 `AI_HANDOFF_2026_1222.md` §16。

- 現行版 1224f（1224d／1224e 一開就閃退，原因與修法見 [[pawapuro-res10-header]]；等使用者確認）。順序與還原方法看交接檔「1224d 圖卡中文化重做」：補格.py → build.py → 人名.py → 手工.py～手工4.py → 編圖.py → `裝圖_空位.py apply`（取代裝圖.py）→ `libs/stamp_version.py`。
- 重做前要設 `LIVE_RDI` 指到 `TheShow球場/備份_1224_034121/RES00.RDI`，否則會把中文圖當日文原圖。
- 使用者要求：中文字不可比日文原字大（含外框、陰影）。
- `人名.py` 用 `ssc_ocr/` 裡的 OCR 結果。
- 數字字型條（0123456789 排在同一張圖）不可讓 build.py 重排，否則數字會錯位；用 `手工.py` 只換單位字。
- 刻意保留日文：COL_IMG（舊作封面截圖）、球場真實廣告與看板、純漢字人名原字形。

**Why:** 使用者目標是「全遊戲繁中」。**How to apply:** 他回報哪個畫面還有日文，就在對照檔補詞或 fix.txt 補格，重跑該組再裝。相關：[[pawapuro2026-retranslate]]、[[pawapuro-title-version-stamp]]、[[pawapuro-no-compress-multi-mod]]。
