---
name: pawapuro-roster-31-limit
description: 實況野球2026 現行 1224i；選DH制後閃退＝先發球員排在名單第32人以後；改名單或打線後要跑 fix_roster31.py
metadata:
  type: project
---

一軍格只有 31 個。打序裡的球員若排在名單表第 32 人以後，選 DH 制後會寫壞記憶體而閃退（SIGSEGV 0x10）。2026-12-24 在樂天桃猿發現（永田颯太郎排第 34），1224i 已修，離線檢查通過、未進遊戲確認。主程式 MD5 c2bc3376…。

**Why:** 是重排打線時造成，原廠資料沒有這問題，和球場無關。
**How to apply:** 改名單或打線後跑 `libs/fix_roster31.py`，越界必須是 0。細節在交接檔「MOD 1224i」。相關：[[pawapuro2026-1224h-stadiums]]、[[pawapuro2026-handoff-1222]]
