#!/bin/zsh
# cmpteams.sh 隊數-2 → 從隊數頁一路自動選到對戰表
for ((i=0;i<$1;i++)); do ./k.sh DOWN w200; done; ./s.sh n0; ./k.sh A w4000; ./s.sh n1; ./k.sh A w3000; ./k.sh A w4500; ./s.sh n2; ./k.sh A w2000 LEFT w400 A w7000; ./s.sh n3
