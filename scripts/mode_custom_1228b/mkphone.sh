#!/bin/zsh
# bake → 手機版程式 → 放進測試版
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b; set -e
"/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python" bake.py; ./ios/build_t.sh | tail -1 | cut -c1-80
for f in patched.bin fixups.tsv gaps.tsv gates.tsv sites.tsv widen.tsv; do cp ios/i1/main.$f "/Volumes/威中Mac/實況野球2026/模式測試/mac/x.$f"; mv -f "/Volumes/威中Mac/實況野球2026/模式測試/mac/x.$f" "/Volumes/威中Mac/實況野球2026/模式測試/mac/main.$f"; done; md5 -q "/Volumes/威中Mac/實況野球2026/模式測試/mac/main.patched.bin"
