#!/bin/zsh
# newsea.sh 刪太平洋n隊 刪中央m隊  （從「選擇遊玩球隊」開始→開季→季賽主畫面）
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
r(){ local i s=""; for ((i=0;i<$2;i++)); do s="$s $1"; done; echo $s; }
if (( $1+$2 )); then
./k.sh DOWN w500 DOWN w500 A w2500 DOWN w400 DOWN w400 A w1500
(( $2 )) && ./k.sh DOWN w600 $(r "A w1100" $2) w400
(( $1 )) && ./k.sh UP w600 $(r "A w1100" $1) w400
fi
