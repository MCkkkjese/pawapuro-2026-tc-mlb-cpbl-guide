#!/bin/zsh
# 開季測.sh 模式 右 下：開季後看畫面有沒有繼續動
cd /Volumes/威中Mac/實況野球2026/工作區; ./newt.sh $1 $2 $3 > /dev/null; sleep 8; ./s.sh t1 640; ./k.sh A w1500; ./s.sh t2 640
grep -c "出图停住" host.log; cmp -s t1.jpg t2.jpg && echo 畫面沒動 || echo 畫面有動; echo 完
