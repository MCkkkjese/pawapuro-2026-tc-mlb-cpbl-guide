---
name: pawapuro2026-1224c-pending
description: 1224c 球場（15 座 MLB 用 The Show 原始模型）已安裝；鏡頭被擋的真正解法是材質單面位元
metadata:
  type: project
---
2026-12-24：1224c 已安裝，離線通過，未進遊戲確認。使用者決定「有 The Show 的模型就用它就好」：看台保持原始形狀，不後推、不加蓋頂或底板。

**Why:** 之前把本壘後方看台後推＋加蓋，他非常生氣。
**How to apply:** 鏡頭被看台擋住時不要改形狀；材質記錄 +0x0 的 0x200 位元＝不畫背面，用 `TheShow球場/單面.py` 設，每次重建球場都要重跑。細節在交接檔 1224c 段。
相關：[[theshow26-stadium-extract]] [[pawapuro-title-version-stamp]]
