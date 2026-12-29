#!/bin/zsh
# ONLY=N 夜間重做.sh 代碼…：重做→收尾檢查→選單圖
cd "$(dirname "$0")"
for c in $@; do
 "$PY" 造球場.py $c > $Z/b_$c.txt 2>&1; r=$?; s=$("$PY" -c "from 裝球場 import ST;print(ST['$c'][0])"); echo "== $c $s 結束碼 $r $(tail -1 $Z/b_$c.txt | cut -c1-80)"
 ./收尾.sh $s 2>&1 | grep -v 換過 | cut -c1-230; "$PY" 選單圖.py 畫 $c
done
