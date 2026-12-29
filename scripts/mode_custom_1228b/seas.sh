#!/bin/zsh
# seas.sh 太平洋刪n 中央刪m：開機→新球季→停在賽程表（快轉訊息關）
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
./nav.sh; ./k.sh RIGHT w500 RIGHT w500 A w5500 UP w700 A w3500
./newsea.sh $1 $2; (( $1+$2 )) && ./k.sh B w900 UP w350 UP w350 A w3000; ./s.sh n1
./k.sh A w2000 RIGHT w400 A w9000 MINUS w2500 A w1500 A w1500 A w1500 A w1500 A w4000 A w1500 A w1500; ./s.sh n2
