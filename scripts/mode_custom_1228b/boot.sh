#!/bin/zsh
# 開測試副本並進到季賽設定畫面（產生季賽資料）
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
[ -f host.pid ] && kill $(cat host.pid) 2>/dev/null; sleep 1.5; rm -f mem.sock
python3 go.py "$@"; for i in {1..60}; do sleep .5; [ -S mem.sock ] && break; done; sleep 13
./k.sh PLUS w2500 A w3000 A w3500 
