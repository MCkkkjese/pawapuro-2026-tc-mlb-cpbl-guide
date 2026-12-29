#!/bin/zsh
# 收尾.sh 球場…：單面 → 雲 → 定位 → 檢查 → 出圖
cd "$(dirname "$0")"
for n in $@; do
 F=(); for d in D N; do [ -f 輸出/$d$n.CHK ] && F+=($d$n); done
 "$PY" 單面.py apply $F; [ $n = BLUE ] && "$PY" 天使雲.py
 "$PY" 休息室定位.py $n | sed 's/｜其他.*｜坑/｜坑/' && "$PY" 寫定位.py $n
 for f in $F; do "$PY" 檢查球場.py ${f[1]} $n | tail -2; done
 "$PY" 坑蓋檢查.py $n
 "$PY" 試分界.py 58 $F[1] | grep 舊
 "$PY" 守備圖.py $F[1] $Z/g_$n.jpg; "$PY" 休息室圖.py $n $Z/d_$n.jpg
done
