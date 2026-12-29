#!/bin/zsh
cd /Volumes/威中Mac/實況野球2026/工作區; PY=../拆包遊戲/tools/tex_venv/bin/python
kill $(cat host.pid) 2>/dev/null; sleep 1; ./nav.sh; $PY 音效監聽.py 聽 音_BOSNYY.txt 150 &
./k.sh A w4000 A w2800 A w2800 A w3000 "DOWN*7" w300 RIGHT w400 A w1500 "DOWN*6" w300 A w1800 A w2200 A w3200 "DOWN*3" w250 A w3000 w1200
./s.sh au_0 640; ./k.sh A w2200 "UP*3" w250 A w1500; sleep 14; ./s.sh au_1 640
./k.sh A w1800 A w1800 A w2500 Y w2500 A w2500; ./s.sh au_2 640
for i in 3 4 5 6 7 8; do ./k.sh A w2500 A w2500 A w2500; ./s.sh au_$i 640; done
wait; grep -c CRASH host.log; echo 完
