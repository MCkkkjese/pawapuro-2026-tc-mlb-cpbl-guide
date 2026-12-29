---
name: switch-tc-translation-requirements
description: 使用者對 Switch 職棒遊戲繁中漢化的不可妥協規範（交付形式、存放位置、譯文品質、選手名規則、驗證原則）
metadata:
  node_type: memory
  type: feedback
  originSessionId: 18fb5585-cc31-4914-94ce-4500729e423f
  modified: 2026-11-24T05:01:57.620Z
---

使用者要把兩款 Switch 職棒遊戲完整翻成繁體中文，在 Mac 上用 S2Arm 玩（人在外地，手邊沒有 Switch）。以下規範不可妥協：

1. **交付形式**：必須是**單一獨立可執行的 `.nsp`**，用 hacPack 打包，再用 S2Arm 的 `nx_unpack`（`/Applications/S2Arm.app/Contents/Resources/Engine/Binaries/Reader/nx_unpack`）驗證。**不接受外掛 mod**（S2Arm cpatch 有 64KB 單行限制、不穩定，已放棄）。
2. **存放位置**：所有工作目錄與檔案**嚴禁寫入本機 SSD**，一律放外接硬碟 `/Volumes/威中Mac/Switch模擬器相關/`（拆包在 `拆包遊戲/`，成品在 `漢化遊戲/`）。scratchpad 只放小型暫存腳本。
3. **譯文品質**：繁體中文、台灣職棒術語（直球、滑球、指叉球、曲球、變速球、卡特球、二縫線、伸卡球、先發輪值、中繼、終結者、盜壘、全壘打…）。**嚴禁**用低品質離線小模型機翻（曾把「曲球／變速球」翻成「我們現在要做的事情」）。範圍：主選單、模式、設定、特殊能力、道具、選手簡介、過場劇情。
4. **選手名**：台／日／韓等亞洲選手 → 繁中（含中華隊 30 人與所有 NPB、亞錦／經典賽選手）；歐美洋將（片假名）→ 還原**英文原名**（マーティン→Martin、ソト→Soto）。
5. **驗證原則**：不交半成品、不交未經 `nx_unpack` 驗證的檔案；問題要追到底層原因。

**Why:** 之前另一個 AI 的做法造成機翻錯誤、閃退、缺字，使用者明確列出這些底線。

**How to apply:**
- 二進位檔（`.CHK` / `.rodata`）取字串**不可只靠** `(?<=\x00)...(?=\x00)` regex 猜長度。先解析結構 stride，或實測原始 `\x00` 填充長度；寫入時加斷言，絕不覆寫任何非零位元組，也不超過欄位實際長度。
- 字型映射完成後強制檢查 `mapped_to_dot == 0`，不准把字靜默丟進 `・`。
- 大型遊戲（NSO0 壓縮、多 bucket RDB）先出「純字型 + 少量測試字串」的最小驗證包，確認開機和進遊戲 1 分鐘穩定，再灌全量譯文。

進度與待解問題見 [[switch-tc-translation-status]]。
