#!/bin/zsh
# newa.sh 模式 （第二參數已不用）：重開→（有自動存檔）重新開始→模式選單→預設球隊→開季
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
kill $(cat host.pid) 2>/dev/null; sleep 1; ./nav.sh; ./k.sh RIGHT w500 RIGHT w500 A w5500 UP w500 A w3500; ./s.sh g0 500
[ "$1" = 9 ] && exit
./k.sh "DOWN*$1" w400 A w3500 A w1200 A w5500 A w4000 A w4000 A w4500; ./s.sh g1 500; ./k.sh A w3500 LEFT w400 A w7000; ./s.sh g2 500; echo 開季
