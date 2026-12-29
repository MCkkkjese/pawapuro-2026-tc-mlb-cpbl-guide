#!/bin/zsh
# vs.sh 名稱 D|N 鍵…：對戰 紅襪(先攻) 對 洋基(後攻)，從洋基球場按「鍵」移到目標球場；截 名稱_1..N 開場、名稱_b 打擊
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
n=$1; t=$2; shift 2; kill $(cat host.pid) 2>/dev/null; sleep 1; ./nav.sh; [ "$CLK" ] && "/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python" 鐘.py "$CLK"
./k.sh A w4000 A w2800 A w2800 A w3000 "DOWN*7" w300 A w1500 "DOWN*6" w300 RIGHT w400 A w1800 A w2200 A w3200 "DOWN*3" w250 A w3000 "$@" w1200
[ $t = N ] && ./k.sh X w900; ./s.sh ${n}_0 640; ./k.sh A w2200 "UP*3" w250 A w1500
for i in {1..${SH:-14}}; do ./s.sh ${n}_$i 960; sleep ${GAP:-1.2}; done
[ "$NOB" ] || { ./k.sh A w1800 A w1800 A w2500 Y w2500 A w2500; ./s.sh ${n}_b 1280; }
echo 好 $n; grep -c CRASH host.log
