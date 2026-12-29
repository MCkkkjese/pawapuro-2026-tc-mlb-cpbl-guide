#!/bin/zsh
# 安裝 1228b：測試版資料檔與 Mac 主程式 → 正式位置（先備份、逐一核對）
set -e
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b; P="/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python"
RR="/Volumes/威中Mac/實況野球2026"; L=/Volumes/威中Mac/本地switch/games/2026-2027; D=$L/mods/S2Arm_Stadium_Mod/romfs/cdvdroot; T=$RR/模式測試/mods/S2Arm_Stadium_Mod/romfs/cdvdroot; B=$RR/備份_安裝1228b前
if pgrep -f "MacOS/s2arm-host" >/dev/null; then echo 模擬器開著，不裝; exit 1; fi
[ -e "$B" ] && { echo 備份已存在; exit 1; }
mkdir "$B"; cp -c $L/image/mac/main.patched.bin $D/RES00.RDI $D/RES10.RDB "$B/"; cmp $D/RES00.RDI "$B/RES00.RDI"; echo 備份好
cp -c "$T/RES10.RDB" $D/RES10.RDB.new; cp "$T/RES00.RDI" $D/RES00.RDI.new; cp ios/Tbak/main.patched.bin.new $L/image/mac/main.patched.bin.new
cmp "$T/RES00.RDI" $D/RES00.RDI.new; cmp ios/Tbak/main.patched.bin.new $L/image/mac/main.patched.bin.new
chmod $(stat -f %Lp $L/image/mac/main.patched.bin) $L/image/mac/main.patched.bin.new
mv $D/RES10.RDB.new $D/RES10.RDB; mv $D/RES00.RDI.new $D/RES00.RDI; mv $L/image/mac/main.patched.bin.new $L/image/mac/main.patched.bin
md5 -q $L/image/mac/main.patched.bin; echo 檔案就位
cd "$RR"; "$P" libs/stamp_version.py 1228b "大聯盟25座夜間重新打光、草皮均勻；鏡頭被擋、球員出場位置、漂浮觀眾、主場觀眾色、開場曲、聯盟字卡" apply | tail -2; echo 裝完
