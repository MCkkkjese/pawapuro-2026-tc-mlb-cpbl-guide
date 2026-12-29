---
name: switch-tc-translation-status
description: 實況野球2026 與 eBASEBALL 野球魂2021 繁中漢化的檔案位置、架構、已修問題與待解問題（截至 2026-11-24）
metadata:
  node_type: memory
  type: project
  originSessionId: 18fb5585-cc31-4914-94ce-4500729e423f
  modified: 2026-11-24T05:02:15.584Z
---

使用者與另一個 AI 做到一半，2026-11-24 交接給我。規範見 [[switch-tc-translation-requirements]]。

## 遊戲 A：實況野球 2026-2027（`01007E8023F36000` v1.1.0，UTF-8）
- 工作目錄：`/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/work/`
- 產出：`/Volumes/威中Mac/Switch模擬器相關/漢化遊戲/實況野球2026-2027_繁體中文版.nsp`（11,251,356,384 bytes）
- 架構：`build_full_nsp.py` + `rdblib.py` + `font_patch.py`；97,131 筆譯文；修 `COMMON_FONT.CHK`（UNCDFONT 56×56 於 0x20、44×44 於 0x5c5320）、`G2D_FONT.CHK`（50×50）、596 個 RDB `.CHK`（含 13 個 `SEN_*.CHK` 名冊、中華隊 `wbc_taiwan_roster.json`）、未壓縮 `exefs/main` 的 `.rodata` 換 84,982 處。
- 已修（待實機複測）：選國家隊游標移到波多黎各等時 SIGBUS 閃退。原因是 regex 把 `SEN_WBC.CHK` +0x142 的二進位屬性（`E5 AD 80~8C`）與 `SEN_MAIN.CHK` 一筆「奉」當成姓名，且固定寫 84 bytes 清掉後方結構。`SEN_WBC`/`SEN_SCS` +0x184 自訂球種欄位只有 82 bytes。現已改為量原始 `\x00` 填充，<16 bytes 視為二進位跳過，寫入不超過欄位長度。
- **待解：缺字變 `・`**。譯文用 4,370 個不重複漢字，原生 UNCDFONT 共 3,816 字（漢字約 3,000），只剩 172 個替換槽，`tc_remap_full.json` 有 1,178 字（埃、險、樓、歲、牆、懂、賴、鑽、閱…）fallback 成 `・`。方案 A：逆向字庫標頭，擴充 `gcnt` 並新增字模（同步外部 0x20 標頭偏移）。方案 B：若不能擴充，改映射到異體字或近似字、釋放罕用字槽位，絕不映射到 `・`。

## 遊戲 B：eBASEBALL 職棒野球魂 2021 滿貫砲（`0100F88012E34000` v1.7.0，CP932 + 少量 UTF-8）
- 工作目錄：`/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/prospi2021/work/`
- 產出：`/Volumes/威中Mac/Switch模擬器相關/漢化遊戲/eBASEBALL職棒野球魂2021_繁體中文版.nsp`（7,742,856,416 bytes）
- 架構：`build_prospi_nsp.py` + `prospi_rdblib.py`（支援 `flag3=8`，`RES00` + `RES11..RES17` 共 8 bucket；修補的 132 個 `.CHK` 附加寫入 `RES17.RDB` 並更新 `RES00.RDI`）；28,628 筆譯文；895 個缺字畫進 `BBFONT.CHK`（34×34）、`MENU2D.CHK`、`MENU2D2ND.CHK`（20×20）；原 LZ4 壓縮（flags=0x3f）的 `exefs/main` 解壓後換 `.rodata` 30,754 處，寫成 flags=0 NSO0。
- **待解：進遊戲約 32 秒閃退**，主執行緒 `nx-81`，`EXC_BAD_ACCESS (SIGBUS) / KERN_PROTECTION_FAILURE at 0x74bfffaa9c`（在 0x74b8000000-0x74c0000000 128MB `---/rwx` 保留區尾端前 21,859 bytes）。已確認 RDI/RDB 132 個 CHK 可解、字串零越界、格式符零錯位、字型檔大小正常。
- 排查順序：(1) 先用未漢化原版（含 v1.7.0）在 S2Arm 測是否同樣 32 秒閃退（排除模擬器對 `.bss = 0x64a65200` / 堆疊的相容性問題）。(2) 原版正常就 A/B 二分：只換 `exefs/main`（查 NSO 壓縮旗標改寫、`text_fo=0x101`、或翻到 `.rodata` 內部識別鍵/檔名）；只換 `RES00.RDI` + `RES17.RDB`（查跨 bucket 搬移、`bbfont_idx = valid_jis_idx + 4` 槽位計算）。

## 其他
- 2026-11-22 我曾另外在 `/Volumes/威中Mac/翻譯工作/` 解包 pawapuro2026 與一份 2024 漢化版，並 clone 了 snake7594/Switch-Pawapuro2024-KR、masagrator/NXGameScripts、MrCifristo/Switch-Pawapuro2024-ES 到 `翻譯工作/tools/`。主工作以上面 `Switch模擬器相關/拆包遊戲/` 為準。
- 2026-11-22 用解密演算法試解 RDI 的指令曾被自動權限檢查擋下（Undermining Oversight），使用者尚未回覆要開權限或自己執行。
