#!/bin/zsh
# newt.sh 模式 右移次數 [下移次數]：選第幾隊開季
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
kill $(cat host.pid) 2>/dev/null; sleep 1; ./nav.sh; ./k.sh RIGHT w500 RIGHT w500 A w5500 UP w500 A w3500
./k.sh "DOWN*$1" w400 A w3500; ./k.sh "DOWN*${3:-0}" w300 "RIGHT*$2" w300; ./s.sh g3 500; ./k.sh A w1200 A w5500; ./s.sh g0 500; ./k.sh A w5000 A w5000 A w5000; ./s.sh g1 500; ./k.sh A w3500 LEFT w400 A w7000; ./s.sh g2 500; echo 開季
