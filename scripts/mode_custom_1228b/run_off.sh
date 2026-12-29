#!/bin/zsh
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b; P="/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python"
for i in $(seq $1); do ./k.sh PLUS w1200 LEFT w300 A w2300 || exit 1; ./s.sh of_$((i%16)) 420; "$P" pool.py || { echo 壞; exit 2; }; done; echo end
