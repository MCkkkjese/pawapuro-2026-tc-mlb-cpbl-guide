#!/bin/zsh
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b; P="/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python"; S="/Volumes/威中Mac/實況野球2026/打包暫存_1228b"; O="/Volumes/威中Mac/Switch模擬器相關/其他電腦用"
"$P" packnsp.py && rm -rf "$S/nca" "$S/tmp" && "$P" vnsp.py && echo 包好 || echo 失敗
