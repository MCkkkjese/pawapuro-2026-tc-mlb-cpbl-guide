import sys,os
sys.path[:0]=['/Volumes/威中Mac/實況野球2026/TheShow球場','/Volumes/威中Mac/實況野球2026/球場工具v2','/Volumes/威中Mac/實況野球2026/libs']
a=sys.argv[1:];sys.argv=['x']
import numpy as np,chkmodel
for c in a:
  raw=open(f'輸出/D{c}.CHK','rb').read();O=chkmodel.parse(raw)
  for m in O['mats']:
    e=m['mesh']
    if not e:continue
    v=np.frombuffer(raw,np.uint8,e['v_cnt']*e['stride'],e['v_off']).reshape(-1,e['stride'])[:,:12].copy().view('<f4')
    isz=2;ix=np.frombuffer(raw,'<u2',e['i_cnt'],e['i_off']).astype(int)
    if len(ix)%3 or ix.max()>=len(v):continue
    T=v[ix.reshape(-1,3)]
    for P0 in((0,-8),(8,-3),(-8,-3),(0,-30)):
      A,B,C=T[:,0][:,[0,2]],T[:,1][:,[0,2]],T[:,2][:,[0,2]];p=np.array(P0)
      f=lambda a,b:(b[:,0]-a[:,0])*(p[1]-a[:,1])-(b[:,1]-a[:,1])*(p[0]-a[:,0])
      s=np.stack([f(A,B),f(B,C),f(C,A)]);k=((s>=0).all(0)|(s<=0).all(0))&(np.abs(s).sum(0)>1e-6)
      if k.any():
        y=T[k][:,:,1].mean(1);print(c,P0,m['mesh']['name'][-50:],'y',y.round(3)[:5],'第一點色/材質位移',hex(m['off']))
