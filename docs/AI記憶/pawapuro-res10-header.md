---
name: pawapuro-res10-header
description: 實況野球2026 一開就閃退（2002-3005，約 1.8 秒）的原因：RES10.RDB 開頭被蓋掉；檢查與修法
metadata:
  type: project
---

RES10.RDB 最前 32 位元組被遊戲拿來解出每格大小（次方值必須是 9）。任何檔都不可寫進檔案開頭。1224d 把 LIVE_COMM.CHK 寫在位置 0，造成一開就閃退；1224f（2026-12-24）已還原。

**Why:** 當時先後誤判成「太靠近檔尾」「模擬器更新」，讓使用者白測一次。
**How to apply:** 遇到開機閃退先跑 `TheShow球場/空位.py` 的 `shift()`，不是 9 就跑 `還原檔頭.py apply`。只放回舊 RDI 沒有用。相關：[[pawapuro2026-image-text-pipeline]]。
