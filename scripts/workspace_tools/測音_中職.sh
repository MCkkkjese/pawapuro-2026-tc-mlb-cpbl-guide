#!/bin/zsh
cd /Volumes/威中Mac/實況野球2026/工作區; PY=../拆包遊戲/tools/tex_venv/bin/python
./full.sh 2 3 0; $PY 音效監聽.py 聽 音_中信.txt 100 &
./k.sh A w2500 A w2500 A w2500 A w3500 A w3500 A w4000; ./s.sh cp_0 640; sleep 10; ./s.sh cp_1 640
./k.sh A w2000 A w2000 A w2500 Y w2500 A w2500
for i in 2 3 4 5; do ./k.sh A w2500 A w2500 A w2500; ./s.sh cp_$i 640; done
wait; grep -c CRASH host.log; echo 完
