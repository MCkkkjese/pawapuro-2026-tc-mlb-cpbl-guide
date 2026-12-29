#!/bin/zsh
# 重開並讀自動存檔
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b; kill $(cat host.pid) 2>/dev/null; sleep 1; ./nav.sh; ./k.sh RIGHT w500 RIGHT w500 A w5500 A w6000 A w3000 LEFT w300 A w9000; ./s.sh ${1:-g1} 640
