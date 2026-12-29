#!/bin/zsh
# 自由組隊換兩隊；停在變更頁
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
[ "$1" = again ] || { ./nav.sh; ./k.sh RIGHT w500 RIGHT w500 A w5500 UP w500 A w3500 "DOWN*3" w400 A w3500; }
./k.sh "DOWN*2" w400 A w3000 DOWN w400 A w2000 A w1500 "R*3" w900 A w2500 
./k.sh DOWN w400 A w1500 "L*2" w700 RIGHT w300 A w2500 B w1500 B w1500
