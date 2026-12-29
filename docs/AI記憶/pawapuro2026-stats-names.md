---
name: pawapuro2026-stats-names
description: 球員有 2026 成績、英文名顯示 J.Soto 格式；用全名查人的舊工具會對不到
metadata:
  type: project
---
使用者 2026-12-23 要求：大聯盟／中職／中華隊放 2026 成績、英文名顯示「J.Soto」格式（1223d，先試過只顯示姓後改要這種；全名仍記錄）、陳威中用虛構的超強投打成績。已裝 1223c，格式與工具見交接檔 §15（`libs/apply_stats_names_2026.py`）。
**Why:** 使用者想看到真實成績和短名字。
**How to apply:** 重建名單後要重跑此工具；舊工具以 +0x00 全名找人會失敗，要用 +0x54＋+0xA8。最後照 [[pawapuro-title-version-stamp]] 換版本號。
