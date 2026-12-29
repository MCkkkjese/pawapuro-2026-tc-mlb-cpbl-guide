#!/bin/zsh
# 夜全.sh CODE…：燈修→天空開→夜修
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b; P="/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python"
for c in $@; do "$P" 燈修.py $c && "$P" 天空開.py $c && "$P" 夜修.py $c || echo "$c 失敗"; done; echo 批次完
