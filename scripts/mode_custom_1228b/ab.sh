#!/bin/zsh
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b; P="/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python"
./ld.sh; "$P" dump.py A.bin; ./jump.sh 0 0 >/dev/null; sleep 5; ./s.sh p2; "$P" dump.py B.bin; echo 好
