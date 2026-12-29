#!/bin/zsh
# 重開測試遊戲→載入自動存檔的季賽→賽程表
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
kill $(cat host.pid) 2>/dev/null; sleep 1; ./nav.sh "$@"; ./k.sh RIGHT w500 RIGHT w500 A w5500 A w2000 A w1200 LEFT w500 A w9000; ./s.sh p0
./k.sh DOWN w600 A w3000 MINUS w1500 MINUS w1500; ./s.sh p1; echo 完
