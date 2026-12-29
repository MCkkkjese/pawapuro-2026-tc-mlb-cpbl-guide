import subprocess,mem,sea,sys,time,cv2,numpy as np
from collections import Counter
R=cv2.imread('MLref.jpg');U=cv2.imread('MLsub.jpg')
box=lambda i,b:i[b[1]:b[3],b[0]:b[2]].astype(int)
# 主選單：左下「我的資料/球界資料/系統」三個圖示；子選單：左下返回箭頭
A=(395,32,625,53);B_=(20,260,65,302)
TM=R[34:52,398:445];TB=U[266:296,30:58];TR=cv2.imread('d3.jpg')[24:40,540:575]
def has(i,T,b):
  m=cv2.matchTemplate(i[b[1]:b[3],b[0]:b[2]],T,cv2.TM_CCOEFF_NORMED).max();return m
def shot():
  subprocess.run(['./s.sh','mlx']);return cv2.imread('mlx.jpg')
def K(*k):
  if subprocess.run(['./k.sh',*k]).returncode:print('停');sys.exit()
t=time.time();last=None;lt=t;n=0
while time.time()-t<float(sys.argv[1]):
  i=shot();n+=1
  if has(i,TM,(330,25,560,60))>.8:
    S=sea.S();d=mem.u32(S+0x69ff18)&0xffff;y=mem.u32(S+0x69ff10)
    if d!=last:print('%d'%(time.time()-t),y,d,flush=True);last=d;lt=time.time()
    
    m=cv2.matchTemplate(i[180:250,20:260],R[195:232,130:165],cv2.TM_CCOEFF_NORMED);_,v,_,p=cv2.minMaxLoc(m)
    k=round((p[0]+20+17-82)/65) if v>.7 else 0
    K(*(['B','w500'] if n%5==0 else []),*(['RIGHT','w250']*k),'A','w600','A','w500')
  elif has(i,TB,(5,240,200,310))>.75 or has(i,TR,(380,18,640,48))>.85:K('B','w700')
  else:K(*(['UP','w120'] if n%5 else []),'A','w200',*(['UP','w120'] if n%3 else []),'A','w200')
  if time.time()-lt>300:print('卡住');break
