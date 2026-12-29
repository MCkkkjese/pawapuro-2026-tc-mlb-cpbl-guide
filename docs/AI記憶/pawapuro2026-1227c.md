---
name: pawapuro2026-1227c
description: 實況野球2026 現行版本 1227e（含 1227c 基礎）：季賽四模式選單、中職單一聯盟、真人選秀；安裝檔、還原法、限制
metadata:
  type: project
---

1227c 已於 2026-12-27 安裝，取代 [[pawapuro2026-1227b]]。30 隊季賽：開季賽時 8+8 全選大聯盟即觸發。細節、還原法、未解清單在 重做實況野球/AI_HANDOFF_2026_1222.md 的「1227c」節；工具在 libs/模式自訂/。

**Why:** 他真正要的三件事：30 隊季賽、各模式自由選隊、生涯從任何隊挑球員。
**How to apply:** 主程式要改就從 main.patched.bin.before-1227b 用 bake.py 重做，不要在現行檔上疊改。未解：生涯劇情畫面大聯盟球員穿阪神球衣（已試過的三處無效，別重試）。他要我用程式在背景測、不要搶電腦。

## 1227e（2026-12-28，已安裝，現行版）
- 主程式 MD5 0544c5a0d42832fc16b30bacd2b17e93（1462 處，從 main.patched.bin.before-1227b 用 libs/模式自訂/bake.py 重做）。資料檔 158 個，成品全在 libs/模式自訂/inst/（put.py <cdvdroot> inst '.*' apply；diffout.py check 可比對）。
- 還原 1227c：關模擬器，把 備份_安裝1227d前/ 的 main.patched.bin、RES00.RDI、RES10.RDB 三個一起放回。
- 內容：季賽模式選單（大聯盟30／日職12／中職6 單一聯盟／自由）＋難度、分區與外卡、二軍、主場對應日職球場、季中可改難度、賽程與季後賽、選秀真人名單、31 個缺字、跨聯盟橫幅用語。
- 選秀：日職／自由＝原版名單；美職＝選秀新秀_美職_gemini.csv 199 人；中職＝選秀新秀_中職_gemini.csv 146 人，用完接虛構同國籍名字。程式 t30/proI.c（挑人）、proP.c（蓋能力、經歷）、hdr.c、rzA/rzB.c（美職中職不出日本轉生選手）；資料 pros.py→SEN_DRFT.CHK。名單每年 3/1 重建，2027 梯次第二年才出現。
- 坑：判斷「沒用到的程式區」要把 0x2e83740 之後的擴充區跳入點也算進去（dead.py），漏算會卡在開季載入畫面。setsave.sh 放的是自動存檔欄，lda.sh 讀游標所在欄，要先 UP*2。
- 已實測：中職跑到 2026/12、美職跑完 2027 整季進季後賽、自由跑到 7 月、生涯舊存檔可讀。測試版 模式測試/ 保留。
- 已知限制：賽果頁只列 7–8 場、生涯劇情穿阪神球衣、30 隊模式沒有二軍比賽與雨天延賽、選秀出身地仍是日本縣市、2027 梯次美國新秀能力多為依排名估算。

## 手機版（2026-12-28）
- iPhone 跑的是另一份主程式：從 tool-cache/cache/programs/01007E8023F36000/kit 的 main.* 組成，跟 image/mac/main.patched.bin 無關。只改 Mac 那份，手機看不到（只有 mod 資料檔會同步）。
- 做法（libs/模式自訂/手機版/）：mk.py 把 Mac 主程式的全部改動套回原始 NSO（text 段延長到 0x2e84000，因為程式放在 0x2e83740 之後的空隙）→ S2A_TARGET=ios S2A_REWRITE_SPIN=1 s2a-rewrite <nso> <出> main kit/widen_sites.tsv → 換掉 kit 的 main.* 六檔、exefs/main、.programs 的 exefs.tar.zst → s2armctl selfsign 重出 .s2arm → chk.py 核對。
- iOS 與 macOS 轉換結果逐位元組相同，所以把 i1/main.* 換進測試副本就能在 Mac 上測手機那份；ro.py 查有沒有寫到唯讀區（手機會閃退，Mac 不會）。
- 備份：備份_手機版換程式前/。以後主程式每次改版，手機也要重做這套並重新推送。
