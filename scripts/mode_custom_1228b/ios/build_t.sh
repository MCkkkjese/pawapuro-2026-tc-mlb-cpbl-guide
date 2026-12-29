#!/bin/zsh
# 用測試版 main 做手機版程式 → ios/i1，並裝進測試版
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b; set -e
cp "/Volumes/威中Mac/實況野球2026/模式測試/mac/main.patched.bin" ios/Tbak/main.patched.bin.new
"/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python" ios/mk.py ios/Tbak/main.patched.bin.new
cd ios; S2A_TARGET=ios S2A_REWRITE_SPIN=1 /Applications/S2Arm.app/Contents/Resources/Runtime/bin/s2a-rewrite main i1 main "/Volumes/威中Mac/本地switch/tool-cache/cache/programs/01007E8023F36000/kit/widen_sites.tsv" > i1.log 2>&1; tail -3 i1.log
