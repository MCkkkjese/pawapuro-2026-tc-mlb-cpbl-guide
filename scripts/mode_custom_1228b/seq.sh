#!/bin/zsh
# seq.sh 每步按鍵（用 / 分隔）→ 逐步截圖併成一張 m.jpg
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
i=0; rm -f sq_*.jpg
for g in "$@"; do ./k.sh ${=g} || exit 1; ./s.sh sq_$(printf %02d $i) 420; i=$((i+1)); done
"/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python" - <<'P'
import cv2,numpy as np,glob
f=[cv2.imread(x) for x in sorted(glob.glob('sq_*.jpg'))];h,w=f[0].shape[:2]
while len(f)%4:f.append(np.zeros_like(f[0]))
cv2.imwrite('m.jpg',np.vstack([np.hstack(f[i:i+4]) for i in range(0,len(f),4)]))
P
