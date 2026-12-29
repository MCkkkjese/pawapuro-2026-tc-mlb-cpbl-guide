import sys;sys.path[:0]=['.'];import 圖檔 as G,txlib,numpy as np,cv2
D='/Volumes/威中Mac/實況野球2026/模式測試/mods/S2Arm_Stadium_Mod/romfs/cdvdroot';G.K.D=D
E=G.K.rdi(D+'/RES00.RDI')[2];N=[e[0] for e in E];print(len(N))
ns=sorted(n for n in N if n.startswith('D2D_GT'));
T=[]
S=lambda a:(a[...,2::-1]*(a[...,3:]/255.)+90*(1-a[...,3:]/255.)).astype(np.uint8)
sys.path[:0]=['/Volumes/威中Mac/實況野球2026/貼圖中文化']
import live;L=live.Live()
def add(n):
  b=L.read(n)
  for i,(t,o) in enumerate(txlib.locate(b)):
    if t['w']==1024 and t['h']==128:
      a=S(np.asarray(txlib.decode_bc7(b,t,o)));a=cv2.resize(a,(512,64));cv2.putText(a,n[4:-4]+'_%d'%i,(2,10),0,.4,(0,255,0),1);T.append(a)
for n in ns+['D2D_START.CHK']:add(n)
while len(T)%4:T.append(T[0]*0)
print(len(T));cv2.imwrite('m.jpg',np.vstack([np.hstack(T[i:i+4]) for i in range(0,len(T),4)]))
