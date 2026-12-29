#!/bin/zsh
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b; PY="/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python"
kill $(cat host.pid); sleep 1; ./nav.sh; "$PY" trap.py
sed -n '/^\.\/k.sh/p' rep.sh > rep_b.sh; zsh rep_b.sh; "$PY" trapr.py
for s in "A w3000" "A w2000" "R w1500" "DOWN w300" "DOWN w300" "DOWN w800" "DOWN w300" "DOWN w800"; do ./k.sh ${=s} || { echo 停在 $s; exit; }; ./s.sh q$((++n)) 420;echo $s; "$PY" trapr.py; done
