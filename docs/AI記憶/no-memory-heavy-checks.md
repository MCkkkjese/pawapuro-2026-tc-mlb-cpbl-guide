---
name: no-memory-heavy-checks
description: 這台 Mac 只有 16 GB；檢查程式不可多行程大量載入，曾害整台當機
metadata:
  type: feedback
---

檢查、解壓類程式用單一行程、串流讀取，讀進來的長度要設上限，並加記憶體上限。

**Why:** 2026-12-24 09:47 我用 6 個行程同時解壓檢查，5 個就吃掉約 23.6 GB，畫面服務當掉，使用者被登出。改成單一行程後同樣的檢查只要 10 秒。
**How to apply:** 平行處理前先估每個行程的記憶體；同時開著遊戲、Chrome、Gemini 時更要保守。
