#!/bin/zsh
# park.sh 往下 往右 名稱 → 進該球場拍 3 張 名稱_1..3.jpg
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
./vs.sh; a=(); for ((i=0;i<$1;i++)); do a+=(DOWN w250); done; for ((i=0;i<$2;i++)); do a+=(RIGHT w250); done
./k.sh $a w900; ./s.sh $3_0; ./k.sh A w2000 UP w300 UP w300 UP w500 A w16000; ./s.sh $3_1; ./k.sh A w2500 A w2500; ./s.sh $3_2; ./k.sh A w3000 A w4000; ./s.sh $3_3
