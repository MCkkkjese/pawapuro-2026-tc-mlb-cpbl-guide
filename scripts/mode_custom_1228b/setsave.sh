#!/bin/zsh
# setsave.sh 名稱：把 bak/名稱 放進測試版全部 6 個位置
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b; T="/Volumes/威中Mac/實況野球2026/模式測試"
f=$(ls bak/$1/PENNANT.DAT) || exit 1
for d in "$T"/SaveData/save/2026-PENNANT/{00,01} "$T"/saves/bis/user/save/0000000000000001/{0,1}/2026-PENNANT/{00,01}; do cp "$f" "$d/PENNANT.DAT"; done
