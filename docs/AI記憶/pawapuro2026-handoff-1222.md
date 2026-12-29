---
name: pawapuro2026-handoff-1222
description: 實況野球2026 專案 2026-12-22 最新交接檔位置，及與舊球場記憶的差異（現行 15 座球場、鐵律）
metadata:
  type: project
---

最新交接檔：/Volumes/威中Mac/Switch模擬器相關/重做實況野球/AI_HANDOFF_2026_1222.md（另一個 AI 接手 12-20～12-22 後寫的；使用者 12-22 要我讀）。動工前先讀它，比 [[pawapuro2026-stadium-mod]] 新。

- 遊戲裡現在只有 15 座 MLB 球場（14 座自建＋馬林魚內建），不是先前的 25 座：國民、奧克蘭、匹茲堡、辛辛那提、Target、Tropicana、白襪、Progressive、Kauffman、AmFam、Busch、Globe Life 的槽已是日本原版模型（12-22 比對檔案確認）。
- 不可改 C*.CHK 內野格 iz>=6（會讓內野手不能動）；不可碰 main.patched.bin 與 Music_Ouen.*，除非任務就是改它們。
- 交接檔寫 sector 是 2048 bytes 是錯的，rdblib 實際是 0x200（512）。

**Why:** 舊記憶與 12-20 交接檔的球場清單、安裝版本已過時。
**How to apply:** 改檔前備份 RES00.RDI、改完跑交接檔第 7 節檢查清單。只做 15 座是使用者刻意決定的，見 [[stadium-goal-30-hd]]；修問題前先問，見 [[ask-before-fixing-pawapuro]]。
