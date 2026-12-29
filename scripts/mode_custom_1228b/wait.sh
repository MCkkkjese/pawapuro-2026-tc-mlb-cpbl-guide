#!/bin/zsh
# 等到日期停住 20 秒或跑掉
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
P="/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python"; o=x; n=0
for i in $(seq ${1:-60}); do kill -0 $(cat host.pid) || { echo 閃退; exit; }
 d=$("$P" -c "
import sys;sys.path[:0]=['t30','.']
import st,mem,struct
S,*_=st.load();print(struct.unpack('<H',mem.rd(S+0x69ff18,2))[0])" 2>&1 | tail -1)
 [ "$d" = "$o" ] && n=$((n+1)) || n=0; o=$d; [ $n -ge 4 ] && break; sleep 6; done; echo 日 $o; ./s.sh n1 800
