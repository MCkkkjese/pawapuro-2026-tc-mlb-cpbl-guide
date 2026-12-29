#!/bin/zsh
# 中職開新季 → 主選單 → 快轉到選單第 N 項
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
P="/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python"
./newa.sh ${1:-2} 1; ./k.sh PLUS w1500 PLUS w2500 A w3000 A w3000 A w3000 PLUS w3000 PLUS w2500 A w2500 PLUS w2500 PLUS w2500 PLUS w2500 A w2000 PLUS w2500 B w1500 B w1500
./s.sh c1 480; ./k.sh DOWN w400 A w4000 PLUS w2500; ./s.sh c2 480; ./k.sh PLUS w1000 Y w2000 "DOWN*5" w300 A w1500; ./s.sh c3 480;  ./k.sh LEFT w500 A w3000 LEFT w500 A w3000; ./s.sh c4 480; "$P" mont.py m 2 c1 c2 c3 c4
