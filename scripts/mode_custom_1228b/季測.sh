#!/bin/zsh
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b; P="/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python"
until grep -q 巡完 q.log; do sleep 2; done; kill $(cat host.pid) 2>/dev/null; sleep 1; rm -f bo_*.jpg
./bosrun.sh; "$P" 錄局.py 240 局B; grep -c CRASH host.log; [ -f ro.py ] && "$P" ro.py 2>&1 | tail -2; echo 季測完
