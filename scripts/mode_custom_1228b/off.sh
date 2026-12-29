#!/bin/zsh
# 休賽季盲推：off.sh 次數
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
for i in $(seq $1); do ./k.sh PLUS w1200 LEFT w300 A w2300 || exit 1; ./s.sh of_$((i%16)) 420; done
