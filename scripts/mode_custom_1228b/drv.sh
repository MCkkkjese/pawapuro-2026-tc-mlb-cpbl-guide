#!/bin/zsh
# 往頒獎典禮推：drv.sh 目標日
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
P="/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python"
for i in $(seq 30); do ./k.sh PLUS w900 A w1500 || exit; done
"$P" -c "
import sys;sys.path[:0]=['t30','.']
import st,mem,struct
S,*_=st.load();print('日',struct.unpack('<H',mem.rd(S+0x69ff18,2))[0])"; ./s.sh n1 800
