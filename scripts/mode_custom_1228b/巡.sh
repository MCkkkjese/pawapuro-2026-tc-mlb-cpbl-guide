#!/bin/zsh
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
while read -r c t k; do ./vsb.sh $c $t ${=k} 2>&1 | tail -2 | tr '\n' ' '; done; echo 巡完
