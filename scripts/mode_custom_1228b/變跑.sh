#!/bin/zsh
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b; P="/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python"; TD="/Volumes/威中Mac/實況野球2026/模式測試/mods/S2Arm_Stadium_Mod/romfs/cdvdroot"
while IFS='|' read -r c k p; do kill $(cat host.pid) 2>/dev/null; sleep 1; rm -f 變/*; "$P" 變光.py $k ${=p}; FREE=1 "$P" put.py "$TD" 變 'SCN.*' apply | tail -1; SH=6 GAP=1 NOB= ./vsb.sh $c N "DOWN*2" "LEFT*4" | tail -2 | tr '\n' ' '; done; echo 變完
