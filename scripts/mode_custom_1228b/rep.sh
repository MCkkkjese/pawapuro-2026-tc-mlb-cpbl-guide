#!/bin/zsh
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b; kill $(cat host.pid); sleep 1; ./nav.sh
./k.sh DOWN w500 A w6000 A w3500 A w3000 A w3000 A w3000 || exit
./k.sh DOWN w300 A w2500 A w3000 R w1500 R w1500 R w1500 R w1500 L w1500 DOWN w300 DOWN w300 DOWN w600 DOWN w300 DOWN w300 DOWN w600 A w2500 || exit
./k.sh RIGHT w500 A w2000 R w800 R w800 R w800 A w2500 UP w300 UP w300 B w1500 UP w300 UP w300 A w5000 UP w300 UP w300 DOWN w400 A w3000 || exit
./k.sh R w1500 DOWN w300 DOWN w300 DOWN w800 DOWN w300 DOWN w800 DOWN w300 DOWN w800 || exit; echo 第一段過; ./s.sh n1 800
for s in "A w3000" "A w2000" "R w1500" "DOWN w300" "DOWN w300" "DOWN w800" "DOWN w300" "DOWN w800" "DOWN w300" "DOWN w800"; do ./k.sh ${=s} || { echo 停在 $s; exit; }; ./s.sh n2 800; echo $s; done; echo 全過
