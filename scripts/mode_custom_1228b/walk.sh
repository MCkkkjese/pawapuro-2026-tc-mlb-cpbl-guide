#!/bin/zsh
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
for r in $(seq $1); do for c in 1 2 3 4 5 6; do ./k.sh RIGHT w550 || { echo 停在 列$r 右$c; exit; }; ./s.sh w_last 420; done; ./k.sh DOWN w550 || { echo 停在 列$r 下; exit; }; ./s.sh w_last 420; done; echo 走完
