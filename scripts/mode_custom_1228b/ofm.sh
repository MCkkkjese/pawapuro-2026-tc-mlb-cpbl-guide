cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b; "/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python" - <<'P'
import cv2,numpy as np,glob,os
f=sorted(glob.glob('of_*.jpg'),key=os.path.getmtime)[-12:];f=[cv2.resize(cv2.imread(x),(400,234)) for x in f];cv2.imwrite('m.jpg',np.vstack([np.hstack(f[i:i+4]) for i in(0,4,8)]))
P
