#!/bin/zsh
# 全做.sh 代碼…：重建→後段→漏球→休息室→芬威城市景→底黑→去方塊樓→壓到 245MB（1225b 起用這支）
cd "$(dirname "$0")"
for c in $@; do s=$(date +%s); ALL=1 zsh 全套.sh $c; "$PY" 換城市.py $c && "$PY" 環景底黑.py $c >/dev/null || echo $c 城市景失敗; [[ $c = BOS || $c = NYY ]] && "$PY" 去方塊樓.py 拿 $c >/dev/null; [[ $c = BOS || $c = COL ]] && "$PY" 縮空貼圖.py 245 $c; "$PY" 單面地.py $(basename "$("$PY" -c "import sys;sys.argv=[1];from 裝球場 import ST;print(ST['$c'][0])" | tail -1)") 寫 >/dev/null && "$PY" 天空朝上.py $c >/dev/null || echo $c 地面或天空失敗; "$PY" 遠景圖.py $c; echo "$c 全做完成 $(( $(date +%s)-s )) 秒"; done
