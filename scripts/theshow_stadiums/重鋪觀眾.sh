#!/bin/zsh
# 重鋪觀眾.sh 代碼…：只重跑觀眾與其後的步驟（不重建球場）
cd "$(dirname "$0")"
for c in $@; do "$PY" 滿座.py SDN $c 2>&1 | grep 會動 | cut -c1-130; [[ $c = LAA || $c = CHC ]] && "$PY" 清丘上小物.py >/dev/null; "$PY" 換城市.py $c >/dev/null && "$PY" 環景底黑.py $c >/dev/null || echo $c 失敗; [[ $c = BOS || $c = NYY ]] && "$PY" 去方塊樓.py 拿 $c >/dev/null; [[ $c = BOS || $c = COL ]] && "$PY" 縮空貼圖.py 245 $c; "$PY" 遠景圖.py $c; echo $c 重鋪完成; done
