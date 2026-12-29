#!/bin/zsh
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
while read -r c k; do echo "== $c"; ./vsm.sh mk_$c N ${=k} 2>&1 | grep -v "結束"; done
