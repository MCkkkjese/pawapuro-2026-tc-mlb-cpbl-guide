#!/bin/zsh
# 依序重建全部球場（一次一座）＋單面＋清投影
cd "$(dirname "$0")"
for c in ${@:-BOS SCHOOL}; do
 if [ $c = BOS ]; then "$PY" 芬威.py > $Z/b_BOS.txt 2>&1 && "$PY" 清投影.py >> $Z/b_BOS.txt 2>&1 && "$PY" 特殊座位.py 輸出/SPECT_KOBE.CHK >> $Z/b_BOS.txt 2>&1 && "$PY" 芬威白線.py >> $Z/b_BOS.txt 2>&1; else "$PY" 造球場.py $c > $Z/b_$c.txt 2>&1; fi
 echo $c 結束碼 $? $(tail -1 $Z/b_$c.txt | cut -c1-120)
done
