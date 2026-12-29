#!/bin/zsh
# 重開→重新開始→停在「選擇遊玩球隊」
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
kill $(cat host.pid) 2>/dev/null; sleep 1; ./nav.sh "$@"; ./k.sh RIGHT w500 RIGHT w500 A w5500 A w3500; echo 完
