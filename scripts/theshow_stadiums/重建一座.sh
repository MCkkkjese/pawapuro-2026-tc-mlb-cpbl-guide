#!/bin/zsh
# 重建一座.sh 代碼：建模→單面→定位→檢查（一次最多兩座同時跑，每座約 3.3 GB）
cd "$(dirname "$0")"; c=$1; L=$Z/b_$c.txt
if [ $c = BOS ]; then "$PY" 芬威.py > $L 2>&1 && "$PY" 清投影.py >> $L 2>&1 && "$PY" 特殊座位.py 輸出/SPECT_KOBE.CHK >> $L 2>&1 && "$PY" 芬威白線.py >> $L 2>&1; else "$PY" 造球場.py $c > $L 2>&1; fi
r=$?; n=$("$PY" -c "from 裝球場 import ST;print(ST['$c'][0])"); F=(); for d in D N; do [ -f 輸出/$d$n.CHK ] && F+=($d$n); done
"$PY" 單面.py apply $F >> $L 2>&1; [ $n = BLUE ] && "$PY" 天使雲.py >> $L 2>&1
echo $c $n 結束碼 $r $F $(tail -1 $L | cut -c1-90)
