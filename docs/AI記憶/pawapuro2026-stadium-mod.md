---
name: pawapuro2026-stadium-mod
description: 實況野球2026 MLB 球場 3D mod（芬威塞 ほっと神戸 槽）— 已破解的關鍵規則與工具位置
metadata:
  node_type: memory
  type: project
  originSessionId: ae888967-c092-4d49-9fa5-999dfac76151
  modified: 2026-12-17T17:43:05.280Z
---

工具：/Volumes/威中Mac/Switch模擬器相關/重做實況野球/球場工具v2/inject_v2.py（build / install；install 會先備份 mod 的 RES00.RDI）。探針 probe.py（PA/PB 環境變數選槽位範圍）。

2026-12-18 實測確定的規則：
- 遊戲依「part 群組」決定鏡頭畫哪些槽：打者視角只畫 p00/p01/p03/p07；p02/p06 只在面向本壘的鏡頭畫。跟你寫進 GEOX 的 bbox 無關。所以 OOTP 三角形要依位置分區：本壘看出去 ±45°（界內）→ p03/p07/p00 槽，其餘 → p02/p06 槽。
- 貼圖池絕不能覆寫名稱含「dmy」的貼圖（sb_filter_dmy / sb_info0_dmy / sb_info1_dmy，比分板執行期動態貼圖）— 覆寫會讓模擬器讀到垃圾 texture/sampler ID → 閃退或每次不同的破圖。
- flags 160 = 透明測試槽（p00 有 30、p07 有 8），可放透明群組。
- 模擬器日誌在 ~/Library/Application Support/S2Arm/logs/*-game.log，搜 "outside the pool" / "CRASH" 判斷。

**Why:** 用戶反覆遇到牆/外野消失、每次開都不同破圖，以上兩條就是根因。
**How to apply:** 換其他 MLB 球場時沿用 split_regions + pick_region_slots；剩下待解：看台上的 Q 版觀眾仍在神戶原位置（DKOBET 的 000 chunk 清零無效，來源未明）。
相關：[[switch-tc-translation-requirements]]

整合資料夾：/Volumes/威中Mac/Switch模擬器相關/重做實況野球/（ai.md 為交接檔，第〇節是最新狀態）；舊路徑留 symlink。

2026-12-19 實測結論：
- 泛白主因：遊戲光照把貼圖乘 2~3 倍（朝上面最亮）；黑色測試貼圖畫面仍近黑 (23,37,72) → 是倍乘不是加霧。解法 inject_v2 的 albedo_gain（朝上 0.30、其他 0.55）。高光 SPE_CONST、光照模式（SINF +0x2c8 outside/lightmap）都不是主因。
- SINF 記錄尾端是字串表偏移：+0x2c8 光照模式、+0x2cc 材質類型、+0x2d0 著色器；只用 lmap_basic_nrmuv 槽（排除 led/constant）。
- 休息區：KEEP 加 bench/dugout 保留神戶原版，馬賽克消失。
- 觀眾：D/NKOBET "000" 區塊歸零或角點沉地底、隱藏網格包圍盒沉地底都無效 → 來源另找（候選 AUDCOMMON/AUDIECON 等全域檔、GDS I_STADIUMKIND_AUDIENCESTAND）。
- 2026-12-19 v9（已安裝）：觀眾用 GDSKOBE 的 I_STADIUMKIND_AUDIENCESTAND=3（牛棚模式、無觀眾）解決；計分板/大螢幕改用 hd_textures.py 重繪（hd_tex/ 優先）；wall_ads.py 在最前排圍牆（含繞序反向的 padding2）貼 24 塊 8m×1m 廣告。
- 2026-12-19 v11（已安裝）：fold.py 把寬看板切列塞正方形貼圖（解決遠看模糊）；skybox.py 加芬威專用天空盒（遊戲天空是全球場共用）；怪物牆下半原本是 OOTP 內部照片 Photo_Texture1491 → 改貼 HD 手動計分板；看台改用 OOTP seating_attendance 畫好觀眾的貼圖（hd_tex/seating_popularity*.png）。下一步：真正 3D 觀眾分布到芬威座位（研究 T 檔 "000" 區塊與 AUDIENCESTAND=0）。
- 2026-12-19 觀眾來源實驗：T 檔 "000" 區塊其實是 kobe_G2_stairsgridsinfo.bin（階梯格線），把角點 x+1000、觀眾開回 0 → 觀眾位置完全不變 → 觀眾不是從 T 檔來。每球場檔案組只有 C/D/DM/DT/GDS/N/NM/NT；下一個嫌疑是 CKOBE（ATARI 碰撞，單位公寸，從未改過）。D 檔 SINF 第三塊 SCINFO=計分板資訊。
- 「修一個少一個」根因：沒有新增網格，是搶神戶既有 ~100 個材質槽（各屬 p00/p02/p06/p07 區、遊戲依鏡頭剔除），每次群組數變就重新分配；透明槽只有 8 個，超出的被丟進不透明槽。光影怪：光照圖全是 32×32 假圖、法線平、高光常數 → 沒有烘焙陰影。
- 2026-12-19 下午定論：觀眾位置「固定」——整座芬威抬高 20m 觀眾不動（verify/exp_lift20_crowd_fixed.jpg）；T 檔 "000"=走道階梯、CKOBE 抬看台、M 檔=彩帶，全都不是。正在全 RDB 掃座標陣列（可能在共用檔或執行檔）。
- 陰影：D 檔 shadow_obj_*_hpf（stride12 位置-only）就是即時陰影投射體，可寫自己的幾何（大板測試成功投影）。原版球場 lm/ls 也都是 dummy，沒有烘焙光照。
- 甲子園參考天空渲染 ≈(195,217,230)；遊戲把天空貼圖亮度 ×≈2.1。
- 槽位：p00 只給天空盒、其他排最後；透明槽不夠時借不透明槽並改旗標 160（v12 起 Bank of America 字牌恢復）。
- 綠色怪物計分板照實景照片（Commons Fenway_Scoreboard_02-May-2018.jpg）重畫：W.B.MASON / FENWAY PARK 1-10 RHE / AL 2欄 / NL 3欄 / F.W.WEBB。
- 2026-12-19 突破：觀眾座位資料在 SPECT<球場碼>.CHK（全 RDB 掃描找到）；神戶 = SPECTKB.CHK（508KB，另有 SPECTKBHS 高中版）。內含 LOCINFO / SPLD 區塊，記錄 x,y,z 座標（與 T 檔階梯資料相同的四角格式），並引用 OR_seat_kob_in_nmap 貼圖。下一步：解析 SPLD 記錄格式 → 改寫成芬威看台座位 → 重新打包並把 SPECTKB 加入 install 名單 → AUD=0 實機驗證。v14 已安裝（真實計分板、淡藍霧天空、芬威即時陰影、恢復霧、觀眾仍關閉）；v14 尚未進遊戲驗證。

## 2026-12-19 3D 觀眾成功（v15）
- 觀眾位置在 `SPECT<代碼>.CHK`（神戶=SPECTKB）LOCINFO：0x6c 起 380 個區塊×0x8c（四角+0x80 類型 ffffff00 +0x86 起始座位 +0x88 數量），0xd03c 起 7031 座位×28B（x,y,z,yaw=atan2(dx,dz) 面向方向，+12B 類型/動作保留），之後 ~80KB 未解析保留。只改區塊四角無效，改座位串流才有效。
- 工具 `球場工具v2/spect_seats.py`：在 OBJ seating_attendance* 斜面撒點、yaw=下坡方向；inject_v2.build() 已自動寫 SPECTKB，AUD 預設改 0。
- 看台貼圖的畫死觀眾已換空座位：`plain_seats.py`（原圖備份 hd_tex_bak_paintedcrowd/）。
- 驗證圖 verify/v15_*.jpg；目前安裝 out_v15。

## 2026-12-19 v18（天空/破圖/夜間）
- 遊戲沒有天空模型或天空檔，天空是遊戲自己畫在最後面；自製天空盒會整片蓋掉 → 改成只留波士頓天際線「細長條幾何」（skybox.py，不用透明：透明槽只有 8 個，溢出到不透明槽時 alpha 無效、會變大藍牆）。夜間 NKOBE 用 sky_box_night。
- 休息室旁白色破圖＝神戶原版 p01_ground__04_border（場地邊緣條）與 infield_dugout_*（外野邊設施）凸出到芬威界外區，已在 build_chk 隱藏。
- GDS：MAJOR 改回 0（42 座原版全是 0）；DIFFUSERATE_GROUND 0.45、DIFFUSERATE 0.9（實測草皮亮度幾乎沒變）。
- 夜間比賽：球場選擇畫面按 X（空白鍵）切換時間；比賽設定的分頁用 R＝g 鍵。
- 原始下載：OOTP Fenway_Park_2003（約 1.1 萬三角形、86 張貼圖多 ≤1024），預覽 verify/原始下載_*.jpg。
- v19（2026-12-19 已安裝）：使用者要建模淺一點、綠色淺一點 → ALBEDO_GAIN 0.34/0.62、default_material (92,140,112)；本壘後方破圖推定為芬威貼地平面與神戶地面 z-fighting → 貼地平面壓低 8cm（本壘後方尚未從面向本壘的鏡頭親眼確認）。
- 使用者要求：所有 MLB 球場都比照芬威做。槽位對照表在 球場工具v2/mlb_slot_map.txt（main.patched.bin 與 .stadium_names.bak 比對得出；部分檔案代碼待進遊戲確認）。

## 2026-12-19 洋基 v1（KURASHIKI 槽＝マスカット，遊戲內已確認顯示「紐約洋基球場」）
- inject_v2 已參數化：stadiums.py（STADIUM=fenway/yankee），芬威重建與 out_v19 逐位元相同。
- 舊版球場（倉敷）材質旗標不同：不透明 8、alpha 位元 16、p00 40/56；夜間檔全部 ×2 → detect_flags 自動判斷。
- SPECT 座位數在表頭 0x64（u16 區塊數、u16 座位數），倉敷 412/6691。
- 倉敷槽位/BC7 貼圖少 → merge_to_fit 把小群組併成圖集＋單色調色盤；沒人用的 BC5 改表頭 0x54=0x4B、0x8C=0x4D 當 BC7 用。
- 已知問題：中外野上方 Pepsi/Ford/at&t/DELTA 看板被併成單色塊；夜間未測；外接碟只剩 ~18GB（每次 install RDB +300MB）。

## 2026-12-20 本壘/投手丘「看板碎片」根因
- 貼圖池不可覆寫 tamp_parts_pawa（比賽中動態出現的耙痕/釘鞋印貼花，不屬任何網格材質）→ 覆寫後第一個打者後本壘、投手丘冒出看板碎片。inject_v2 的 NOTOUCH 名單已排除 tamp/mound/dirt/mark/foot/spike/dmy。
- 改 RDB 時模擬器正在跑會卡畫面；先 pkill 再 install。
