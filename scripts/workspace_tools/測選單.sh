#!/bin/zsh
# 大賽模式：大聯盟、中職清單；生涯：四聯盟都選一次並往下走
cd /Volumes/威中Mac/實況野球2026/工作區
r(){ kill $(cat host.pid) 2>/dev/null; sleep 1; ./nav.sh; }
ok(){ kill -0 $(cat host.pid) 2>/dev/null && echo "$1 活著 停圖$(grep -c '出图停住' host.log) 閃退$(grep -c CRASH host.log)" || echo "$1 已停!!"; }
r; ./k.sh DOWN w800 A w5000 A w2500 A w2500 A w2500 A w3000; ./s.sh m_大1 640
./k.sh A w3000 DOWN w400 A w1500 A w1500 R w1000; ./s.sh m_大2 640
./k.sh B w600 B w600 B w1200 B w1200 A w2500 DOWN w400 DOWN w400 A w3000 DOWN w400 A w1500 A w1500 R w1000; ./s.sh m_大3 640; ok 大賽
for m in 0 1 2 3; do ./myl.sh; ./s.sh m_生${m}a 640; ./k.sh "DOWN*$m" w500 A w3000; ./s.sh m_生${m}b 640; ./k.sh RIGHT w400 A w3500; ./s.sh m_生${m}c 640
 for i in d e f; do ./k.sh A w2500 A w2500 A w2500; ./s.sh m_生$m$i 640; done; ok 生涯$m; done; echo 選單完
