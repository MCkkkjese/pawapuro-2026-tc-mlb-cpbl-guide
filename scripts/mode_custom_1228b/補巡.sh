#!/bin/zsh
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b; P="/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python"; TD="/Volumes/威中Mac/實況野球2026/模式測試/mods/S2Arm_Stadium_Mod/romfs/cdvdroot"
until [ $(cat g_*.log | grep -c 平均受光) = 5 ] && ! pgrep -f 全巡.sh >/dev/null; do sleep 2; done
kill $(cat host.pid) 2>/dev/null; sleep 1; "$P" mkput.py
FREE=1 "$P" put.py "$TD" 球場裝 'N(KOBE|KASENJIKI|SHIMIN|AZUMA|MATSUYAMA)\.CHK' apply > put.log 2>&1; FREE=1 "$P" put.py "$TD" scn2 'SCN_(06|16)N.*' apply >> put.log 2>&1
rm -f k{NYY,SF,NYM,BOS,SD,BAL,COL,LAD}_*.jpg; export SH=20 GAP=.8 NOB=
printf 'kNYY N DOWN*1\nkSF N DOWN*2 LEFT*2\nkNYM N DOWN*2 LEFT*1\nkBOS N RIGHT*0\nkSD N DOWN*2 LEFT*3\nkBAL N DOWN*2 LEFT*5\nkCOL N RIGHT*1\nkLAD N DOWN*1 RIGHT*1\n' | ./巡.sh
