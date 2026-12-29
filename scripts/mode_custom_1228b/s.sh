#!/bin/zsh
# s.sh name [width]：由遊戲程序內部取畫面（不需要視窗在螢幕上）
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b; rm -f shot.raw; : > shot.req
for i in {1..60}; do [ -f shot.raw ] && break; sleep .1; done
"/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python" raw2jpg.py $1 ${2:-640} $3
