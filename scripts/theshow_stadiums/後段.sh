#!/bin/zsh
# 後段.sh 代碼：重建一座.sh 之後 → 城市景／黑底板 → 清斜椅 → 觀眾 → 輸出（一次最多兩座）
cd "$(dirname "$0")"; c=$1; L=$Z/p_$c.txt; n=$("$PY" -c "from 裝球場 import ST;print(ST['$c'][0])"); : > $L
mkdir -p 輸出_重建; F=""; for d in D N; do [ -f 輸出/$d$n.CHK ] && { F=$F$d; cp -c 輸出/$d$n.CHK 輸出_重建/ 2>/dev/null || cp 輸出/$d$n.CHK 輸出_重建/; }; done; cp 輸出/燈_$n.npy 輸出_重建/
"$PY" 清場調光.py $F $c >> $L 2>&1 && "$PY" 清斜椅.py $c 寫 >> $L 2>&1 && "$PY" 滿座.py S$F $c >> $L 2>&1; r=$?
echo $c 後段 $r "$(grep -v '^  ' $L | tail -3 | cut -c1-170 | tr '\n' '|')"
