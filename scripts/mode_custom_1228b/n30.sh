#!/bin/zsh
# 重開 → 建 30 隊球季 → 跳過說明，停在主畫面
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b; P="/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python"
./new.sh; "$P" t30/hott.py; ./k.sh A w900 RIGHT w300 A w5000 PLUS w1500; ./s.sh n1 640; echo 完成
