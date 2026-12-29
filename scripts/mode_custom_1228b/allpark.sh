#!/bin/zsh
# allpark.sh N|D 名稱:下:右 …   每座：進場全景、打擊視角
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b; m=$1; shift
for s in "$@"; do n=${s%%:*}; r=${s#*:}; d=${r%%:*}; c=${r#*:}
 kill $(cat host.pid) 2>/dev/null; sleep 2; ./vs.sh; a=(); if ((d<0)); then a+=(UP w250); d=0; fi
 for ((i=0;i<d;i++)); do a+=(DOWN w250); done; for ((i=0;i<c;i++)); do a+=(RIGHT w250); done
 [ $m = N ] && a+=(X w500)
 ./k.sh $a w900; ./s.sh P$m${n}_0; ./k.sh A w2000 UP w300 UP w300 UP w500 A w16000; ./s.sh P$m${n}_1; ./k.sh A w2500 A w5000 A w4500; ./s.sh P$m${n}_2; echo $n
done
