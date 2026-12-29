#!/bin/zsh
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b; export NOB=1 SH=5 GAP=1.2
while IFS='|' read -r c clk k; do CLK="$clk" ./vsk.sh $c N ${=k} 2>&1 | tail -3 | tr '\n' ' '; for i in 1 2 3 4 5 6; do ./s.sh ${c}_v$i 960; sleep 1; done; done; echo 巡完
