#!/bin/zsh
# 紅襪對洋基（芬威／洋基）→ 轉高速自動比賽 → 連拍找邊線球
cd /Volumes/威中Mac/實況野球2026/工作區; mkdir -p 看台拍; rm -f 看台拍/*.jpg(N)
kill $(cat host.pid) 2>/dev/null; sleep 1; ./nav.sh
./k.sh A w4000 A w2800 A w2800 A w3000 "DOWN*7" w300 RIGHT w400 A w1500 "DOWN*6" w300 A w1800 A w2200 A w3200 "DOWN*3" w250 A w3000 w1200 A w2200 "UP*3" w250 A w1500; sleep 14
./k.sh A w1800 A w1800 A w2500 Y w2500 A w2500 PLUS w2000; ./s.sh 看台拍/m0 640; ./k.sh RIGHT w500; ./s.sh 看台拍/m1 640; ./k.sh A w2500; ./s.sh 看台拍/m2 640
./k.sh A w3000; ./s.sh 看台拍/m3 640; ./k.sh A w1500; for i in {001..220}; do ./s.sh 看台拍/$i 640; done; grep -c CRASH host.log; echo 看台完
