#!/bin/zsh
# intro.sh 模式 右 下：開季並截下全部賽制說明 → m.jpg；接著跳到主選單
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
./newt.sh $1 $2 $3; for i in 0 1 2 3 4 5 6 7; do ./s.sh k$i 480; ./k.sh A w2300; done; ./s.sh k8 480
"/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python" mont.py mi 4 g3 g1 k1 k3 k5 k6 k7 k8
for n in 1 2 3 4; do ./k.sh MINUS w1500 A w1200 A w1200 || break; done; ./k.sh MINUS w1500 MINUS w1500; ./s.sh g4 640; echo 完成
