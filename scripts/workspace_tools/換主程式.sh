#!/bin/zsh
# 換主程式.sh 正式|監聽：整組換進測試版（一定要整組，不能只換 main.patched.bin）
S=/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b/ios/i1; [ $1 = 監聽 ] && S=/Volumes/威中Mac/實況野球2026/工作區/監聽版/ios/i1
T=/Volumes/威中Mac/實況野球2026/模式測試/mac; for f in patched.bin fixups.tsv gaps.tsv gates.tsv sites.tsv widen.tsv; do cp $S/main.$f $T/x.$f && mv -f $T/x.$f $T/main.$f; done; md5 -q $T/main.patched.bin
