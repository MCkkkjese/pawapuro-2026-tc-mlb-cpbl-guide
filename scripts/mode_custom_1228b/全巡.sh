#!/bin/zsh
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
P="/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python"; TD="/Volumes/威中Mac/實況野球2026/模式測試/mods/S2Arm_Stadium_Mod/romfs/cdvdroot"; FREE=1 "$P" put.py "$TD" 日 "D.*[.]CHK" apply > put.log 2>&1; FREE=1 "$P" put.py "$TD" 球場裝 "N.*[.]CHK" apply >> put.log 2>&1
export SH=20 GAP=.8 NOB=
printf 'kSEA N DOWN*3 LEFT*6\nkKC N DOWN*3 LEFT*1 DOWN*1\nkCIN N DOWN*3 LEFT*2 DOWN*1\nkMIN N DOWN*3 LEFT*3 DOWN*1\nkTEX N DOWN*3 LEFT*4 DOWN*1\nkTOR N DOWN*3 LEFT*5 DOWN*1\nkCHC N DOWN*3 LEFT*6 DOWN*1\nkBOS N RIGHT*0\nkCOL N RIGHT*1\nkNYY N DOWN*1\nkLAD N DOWN*1 RIGHT*1\nkBAL N DOWN*2 LEFT*5\nkCLE N DOWN*2 LEFT*4\nkSD N DOWN*2 LEFT*3\nkSF N DOWN*2 LEFT*2\nkNYM N DOWN*2 LEFT*1\nkLAA N DOWN*2\nkSTL N DOWN*2 RIGHT*1\nkHOU N DOWN*3 LEFT*5\nkMIL N DOWN*3 LEFT*4\nkATL N DOWN*3 LEFT*3\nkPHI N DOWN*3 LEFT*2\nkPIT N DOWN*3 LEFT*1\nkARZ N DOWN*3\nkDET N DOWN*3 RIGHT*1\n' | ./巡.sh
