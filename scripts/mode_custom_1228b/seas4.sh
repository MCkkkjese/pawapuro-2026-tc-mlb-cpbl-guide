#!/bin/zsh
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
[ -f host.pid ] && kill $(cat host.pid) 2>/dev/null; sleep 1; ./nav.sh; ./k.sh RIGHT w500 RIGHT w500 A w4000 UP w600 A w3500; ./s.sh p0
./k.sh DOWN w500 DOWN w500 A w2500; ./s.sh p1; ./k.sh DOWN w400 A w1500 A w1500; ./s.sh p2; ./k.sh R w1000 DOWN w400 DOWN w500;./s.sh p3; echo 完
