#!/bin/zsh
# 背景監看：每 8 秒記日期／記憶體／CRASH；日期停住 6 次或程式死掉就結束
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b; P="/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python"; p=0; n=0; : > watch.log
while :; do kill -0 $(cat host.pid) 2>/dev/null || { echo "停 閃退? 最後 $p" >> watch.log; break; }
 d=$("$P" dt1.py 2>/dev/null); echo "$d $(ps -o rss= -p $(cat host.pid)) crash=$(grep -c CRASH host.log)" >> watch.log
 [ "$d" = "$p" ] && n=$((n+1)) || n=0; p=$d; [ $n -ge ${1:-6} ] && { echo "停在 $d" >> watch.log; break; }; sleep 8; done
