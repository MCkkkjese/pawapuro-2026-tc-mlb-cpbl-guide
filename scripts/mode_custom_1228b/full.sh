#!/bin/zsh
# full.sh 模式 右移 下移：開季並走到季賽主選單
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
./newt.sh $1 $2 $3
for n in 1 2 3 4; do ./k.sh MINUS w1500 A w1200 A w1200 || break; done; ./k.sh MINUS w1500 MINUS w1500
./s.sh g4 900; echo 完成
