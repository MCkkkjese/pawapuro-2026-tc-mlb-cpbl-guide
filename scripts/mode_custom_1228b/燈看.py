import sys,os,re,numpy as np
H='/Volumes/威中Mac/實況野球2026/TheShow球場';os.chdir(H);sys.path[:0]=[H,H+'/../球場工具v2',H+'/../libs',H+'/../球場預覽'];sys.argv=['x']
import 造球場 as M
from collections import defaultdict
for c in 'BOS CLE CIN ATL DET KC SD'.split():
  s=M.Show(c,log=0);V=s.V.reshape(-1,3,12);D=[]
  for i,n in enumerate(s.names):
    if not re.search('light|lamp|bulb|lgt',n,re.I):continue
    q=V[s.mt==i]
    if not len(q):continue
    p=q[...,:3];k=p[...,1].mean(1)>14
    if k.sum()<2:continue
    im=s.img[s.mats[i][0]];u=q[k][...,6:8]
    D.append((n[:60],int(k.sum()),im.shape[:2],round(float(im[...,:3].mean())),p[k].reshape(-1,3).min(0).round(0).astype(int).tolist(),p[k].reshape(-1,3).max(0).round(0).astype(int).tolist()))
  print(c);[print('  ',d) for d in D[:14]]
