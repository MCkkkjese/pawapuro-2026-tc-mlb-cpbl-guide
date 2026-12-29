#!/bin/zsh
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b; T="/Volumes/威中Mac/實況野球2026/模式測試"; C=/Applications/S2Arm.app/Contents/Resources/s2armctl
until grep -q 巡完 u.log; do sleep 2; done; grep -c CRASH host.log; kill $(cat host.pid) 2>/dev/null; sleep 2
# 還原測試副本
rm -rf "$T/mac"; mv "$T/mac_測試用" "$T/mac"; [ -d "$T/mods" ] && mv "$T/mods" "$T/mods_空"; mv "$T/mods_關" "$T/mods"; ls "$T"
df -g /Volumes/威中Mac | tail -1 | awk '{print $4" GB"}'
$C selfsign 01007E8023F36000 2>&1 | tail -30; echo 出機完
