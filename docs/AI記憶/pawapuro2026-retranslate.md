---
name: pawapuro2026-retranslate
description: 實況野球2026 譯文重做：87,242 條全部翻完，2026-12-23 以 1223e 裝進主程式，尚未進遊戲確認
metadata:
  type: project
---

2026-12-23 使用者要求譯文通順、像台灣棒球遊戲。只重翻 Google 機翻的 87,242 條（其餘約 14 萬條 AI 譯文沿用），已裝進 main.patched.bin（新 MD5 2c1a9919…）。工具與改單句的方法在交接檔第 14 節，資料夾 `重做實況野球/翻譯重做/`。
**Why:** 舊譯文大量不知所云；使用者要快（Time is money）。
**How to apply:** 使用者回報哪句怪 → `改2.py` 改該編號再重裝。Gemini 用同一分頁開多個對話、每份 2,000 句最快；遇到 Google 異常流量頁就停下等。見 [[delegate-to-gemini]]、[[pawapuro-title-version-stamp]]、[[pawapuro2026-image-text-pipeline]]。
