#!/bin/zsh
# 讀生涯自動存檔 → 走到比賽選單 → 快轉
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
P="/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python"
./nav.sh; ./k.sh RIGHT w500 RIGHT w500 DOWN w500 A w5000 A w3000 A w2500 LEFT w400 A w8000
"$P" mlgo.py $1 $2
