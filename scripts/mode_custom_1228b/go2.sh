#!/bin/zsh
# go2.sh 模式(0大聯盟1日職2中職3自由) 難度次數：重開→模式選單→預設球隊→開季
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
./new.sh; ./k.sh "DOWN*$1" w400 "RIGHT*$2" w300; ./s.sh g0 500; ./k.sh A w3500 A w1200 A w5500 A w4000 A w4000 A w4500; ./s.sh g1 500; ./k.sh A w3500 LEFT w400 A w6000; ./s.sh g2 500; echo 開季
