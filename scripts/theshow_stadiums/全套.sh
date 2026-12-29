#!/bin/zsh
# 全套.sh 代碼…：重建→後段（城市景、觀眾）→外野漏球→休息室站位
cd "$(dirname "$0")"
for c in $@; do [[ $c = NYY || $c = TOR ]] && [ -z "$ALL" ] || zsh $Z/w3/one.sh $c; n=$("$PY" -c "from 裝球場 import ST;print(ST['$c'][0])"); [[ $c = LAA || $c = CHC ]] && "$PY" 清丘上小物.py $c > $Z/o_$c.txt 2>&1; "$PY" 看台碰撞.py 寫 $n 2>&1 | tail -1; "$PY" 休息室站位.py 寫 $n 2>&1 | tail -1; echo $c 全套完成; done
