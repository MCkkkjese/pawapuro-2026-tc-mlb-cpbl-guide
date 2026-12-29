---
name: pawapuro-no-compress-multi-mod
description: 實況野球2026：不要壓縮遊戲檔案，空間不夠就拆成多個 mod 資料夾
metadata:
  type: feedback
---

使用者 2026-12-22：根本不用壓縮，壓縮有時會讓遊戲內容跟著變；這個遊戲可以同時掛很多個 mod，檔案大就多分幾個 mod。

**Why:** 他遇過壓縮後遊戲又變了（日職球場檔案也有變小、變樣的）。
**How to apply:** 不縮小貼圖／模型，也不要主動跑 compact_rdb.py；RDB 8 GiB 上限改用拆 mod 處理，拆之前先確認模擬器怎麼合併同名檔。日職球場一律保持原版。見 [[pawapuro2026-changes-1222b]]。
