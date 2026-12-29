#!/bin/zsh
# 開機→季賽→繼續遊玩→讀第 $1 格（0=自動存檔）
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
./nav.sh; ./k.sh RIGHT w600 RIGHT w600 A w5000 A w3000; for ((i=0;i<${1:-0};i++)); do ./k.sh DOWN w500; done
./k.sh A w3000 LEFT w400 A w9000
