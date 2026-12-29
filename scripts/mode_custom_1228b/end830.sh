#!/bin/zsh
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
sleep $(( $(date -j -f "%Y-%m-%d %H:%M:%S" "2026-12-27 08:29:00" +%s) - $(date +%s) ))
true
./hide; ./ab on; osascript -e 'set volume output volume 50' -e 'set volume without output muted'
osascript -e 'get volume settings'; date; pgrep -fl s2arm-host
