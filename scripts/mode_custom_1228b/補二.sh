#!/bin/zsh
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b; P="/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python"; TD="/Volumes/威中Mac/實況野球2026/模式測試/mods/S2Arm_Stadium_Mod/romfs/cdvdroot"
"$P" mkput.py; FREE=1 "$P" put.py "$TD" 球場裝 'N(SHIMIN|AZUMA)\.CHK' apply; FREE=1 "$P" put.py "$TD" scn2 'SCN_13N.*' apply; rm -f kBAL_*.jpg kCOL_*.jpg; export SH=20 GAP=.8 NOB=
printf 'kBAL N DOWN*2 LEFT*5\nkCOL N RIGHT*1\n' | ./巡.sh
