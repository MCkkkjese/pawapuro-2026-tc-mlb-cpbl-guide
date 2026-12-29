#!/bin/zsh
# adv.sh 目標日(YYYYDDD) 次數：推到指定日就停
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
for i in $(seq $2); do ./k.sh PLUS w900 LEFT w300 A w1900 || exit 1; d=$("/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python" dt1.py); [ "$d" -ge $1 ] && break; done; echo $d
