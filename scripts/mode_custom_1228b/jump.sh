#!/bin/zsh
# jump.sh 列(0起) 欄(0/1)：賽程表畫面→跳轉選單→快轉
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
k="Y w1800"; for ((i=0;i<$1;i++)); do k="$k DOWN w450"; done; (( $2 )) && k="$k RIGHT w450"
./k.sh ${=k}; ./s.sh j0; ./k.sh A w2500; ./s.sh j1; ./k.sh A w1500 LEFT w500 A w3000; ./s.sh j2
"/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python" mont.py m 3 j0 j1 j2
