---
name: pawapuro2026-1227a
description: 實況野球2026 現行 1227a；跟球鏡頭被看台擋、球員從錯的休息室跑出來的真正原因與補丁
metadata:
  type: project
---
2026-12-27 安裝 1227a，只改主程式（MD5 faad497e…），離線通過、未進遊戲確認。
- 跟球鏡頭有三支，比賽自動切換的那支（D）以前從沒處理；現在每一格都收內野看台：libs/patch_field_camera.py
- 球員進出點與板凳 11 人寫死在主程式，不讀 GDS：libs/patch_dugout.py，座標在 TheShow球場/反組譯/定點_*.json

**Why:** 休息室位置使用者講過很多次，之前都改到遊戲不讀的檔案，所以一直沒效。
**How to apply:** 再回報這兩項先讀交接檔 1227a 節；還原用 main.patched.bin.before-1227a。接續 [[pawapuro2026-1225b]] [[offline-check-no-game]]
