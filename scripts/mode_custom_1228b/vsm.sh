#!/bin/zsh
# vs.sh 名稱 D|N 鍵…：對戰 紅襪(先攻) 對 洋基(後攻)，從洋基球場按「鍵」移到目標球場；截 名稱_1..N 開場、名稱_b 打擊
P="/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python"
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
n=$1; t=$2; shift 2; kill $(cat host.pid) 2>/dev/null; sleep 1; ./nav.sh
./k.sh A w4000 A w2800 A w2800 A w3000 "DOWN*7" w300 A w1500 "DOWN*6" w300 RIGHT w400 A w1800 A w2200 A w3200 "DOWN*3" w250 A w3000 "$@" w1200
[ $t = N ] && ./k.sh X w900; ./s.sh ${n}_0 640; ./k.sh A w2200 "UP*3" w250 A w1500
"$P" 找記號.py 26; ./s.sh ${n}_1 640;

echo 好 $n; grep -c CRASH host.log
