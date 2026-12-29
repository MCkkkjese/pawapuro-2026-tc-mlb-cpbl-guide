#!/bin/zsh
# 測試副本按鍵（最多等 100 秒）
Z=/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
rm -f $Z/qt.cmd.done; : > $Z/q.tmp
for x in "$@"; do
 case $x in w*) echo "wait ${x#w}";; *\**) for ((i=0;i<${x#*\*};i++)); do echo "tap ${x%%\**}"; echo "wait 180"; done;; *) echo "tap $x"; echo "wait 350";; esac
done >> $Z/q.tmp; mv $Z/q.tmp $Z/qt.cmd
for i in {1..1000}; do kill -0 $(cat $Z/host.pid) 2>/dev/null || { echo 遊戲已停; exit 1; }; [ -f $Z/qt.cmd.done ] && exit 0; sleep .1; done; echo TIMEOUT
