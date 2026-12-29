---
name: pawapuro2026-camera-dugout
description: 實況野球2026 1224g：邊線球被看台擋、休息室位置的真正原因與離線檢查方法
metadata:
  type: project
---
2026-12-24 安裝 1224g（離線通過，未進遊戲確認）。守備時遊戲會自動收起「內野側」看台與觀眾，球被擋是因為我們把界外看台分到外野組；原廠分界是從 (0,z=−25) 看 ±58°。（更正：GDS 的 BENCH_POS 遊戲不讀，球員進出點寫死在主程式，見 [[pawapuro2026-1227a]]。）

**Why:** 使用者講過很多次休息室位置與鏡頭被擋，先前檢查漏了守備跟球鏡頭。
**How to apply:** 改球場後跑 `全部重做.sh`→`收尾.sh`，看 守備圖／休息室圖 再裝；細節在交接檔 1224g 段。不改看台形狀。相關：[[pawapuro2026-1224c-pending]] [[pawapuro-title-version-stamp]] [[offline-check-no-game]]
