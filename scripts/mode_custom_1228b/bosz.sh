#!/bin/zsh
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b; P="/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python"; W="import mem;print('模式字',hex(mem.u32(mem.b()+0x11333240)))"
./full.sh 0 ${1:-1} ${2:-0}; "$P" -c "$W"; [ -n "$PRE" ] && eval "$PRE"; ./k.sh A w2000 A w4000 A w2500 A w2500
"$P" -c "$W"; for i in {1..15}; do ./s.sh bo_$i 640; sleep .5; done; "$P" 抓人.py 14; "$P" -c "$W"; [ -n "$LOGID" ] && "$P" rdid.py; echo 錄完
