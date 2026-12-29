#!/bin/zsh
# 中職整季：開季→選單第 $2 項（預設 5＝季後系列賽開幕，前兩項停用所以少按）→停下
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
P="/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python"
./newa.sh ${1:-2} 1; ./k.sh PLUS w1500 PLUS w2500 A w3000 A w3000 A w3000 PLUS w3000 PLUS w2500 A w2500 PLUS w2500 PLUS w2500 PLUS w2500 A w2000 PLUS w2500 B w1500 B w1500 DOWN w400 A w4000 PLUS w2500 PLUS w1000 Y w2000 "DOWN*${2:-5}" w300 A w1500; ./s.sh c4 480; ./k.sh LEFT w500 A w3000 LEFT w500 A w3000
p=0; for i in {1..90}; do sleep 7; d=$("$P" dt1.py 2>/dev/null) || { echo 停; break; }; [ $d = $p ] && break; p=$d; done
echo 到 $d; ./s.sh c5 480; "$P" csx.py | head -12
