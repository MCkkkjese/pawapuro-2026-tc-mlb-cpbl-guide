#!/bin/zsh
# dd.sh lo hi [字數] : 緊湊反組譯
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
/Users/wayne/NX2Apple/.venv/bin/python da.py $1 $2 | cut -c1-58 | grep -v "nop\|^$" | paste -sd'|' - | cut -c1-${3:-6000}
