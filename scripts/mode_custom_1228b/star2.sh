#!/bin/zsh
# star2.sh <第幾名往上> ：開機→憧憬篇→道奇→選球員→開局→自動打
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
[ -f host.pid ] && kill $(cat host.pid) 2>/dev/null; sleep 1.5; ./nav.sh; ./star.sh
./k.sh DOWN w400 DOWN w400 A w2500 DOWN w500 A w1500 A w1500 R w1000 R w1000 R w1000 DOWN w500 A w2500 B w1500 B w1500
./k.sh A w2500 LEFT w500 A w3500 A w6000; ./s.sh p0
[ -n "$1" ] && ./k.sh DOWN w400 DOWN w400 LEFT w500; ./s.sh p1
./k.sh A w4000 A w3500 A w3500 A w3500 A w3500 ; ./s.sh p2; ./k.sh A w2000 A w2000 Y w800
"/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python" mylife.py ${2:-3000}
