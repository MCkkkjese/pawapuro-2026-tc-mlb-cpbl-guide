#!/bin/zsh
# 生涯測.sh 聯盟序(0大聯盟1日職2中職3自由)：開局走到第一個日程畫面
cd /Volumes/威中Mac/實況野球2026/工作區; m=$1; kill $(cat host.pid) 2>/dev/null; sleep 1; ./nav.sh
./k.sh RIGHT w500 RIGHT w500 DOWN w500 A w5000 UP w600 A w4000 A w3000; [ $m -gt 0 ] && ./k.sh "DOWN*$m" w400; ./k.sh A w2800; ./s.sh c${m}_1 640; ./k.sh RIGHT w500 RIGHT w500; ./s.sh c${m}_2 640
./k.sh A w1500 A w1500 A w1500 A w1500 A w1500 A w1500; for i in 3 4 5; do ./k.sh A w1300 A w1300 A w1300 A w1300 A w1300; ./s.sh c${m}_$i 640; done
for i in 6 7 8 9 10 11 12; do ./k.sh A w2500 A w2500 A w2500; ./s.sh c${m}_$i 640; done; echo "生涯$m 閃退$(grep -c CRASH host.log) 停圖$(grep -c '出图停住' host.log)"
