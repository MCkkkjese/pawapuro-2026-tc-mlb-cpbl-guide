# 其餘小型介面檔：找洋聯旗（青底）或央聯旗（綠底紅 C），兩張可能分開存
import sys,re,time,numpy as np;sys.path[:0]=['.','/Volumes/威中Mac/實況野球2026/TheShow球場']
import lgimg as g,txlib,空位 as K
E=K.rdi()[2];done=re.compile(r'PEN_BG|TEAMLOGO|TEAM_[A-Z]+_H|L2D_|SPECT|FACE|HAIR|VOICE|SE_|BGM|MOT|CAM')
k,n=int(sys.argv[1]),int(sys.argv[2]);N=[e for e in E if e[2]<3e6 and e[0].endswith('.CHK') and not done.match(e[0])][k::n];t0=time.time();c_=0
for e in N:
  if time.time()-t0>105:print('逾時',c_,'/',len(N));break
  c_+=1
  try:b=g.L.read(e[0]);T=list(txlib.locate(b))
  except Exception:continue
  for i,(t,o) in enumerate(T):
    if t['w']*t['h']>512*512:continue
    try:a=g.dec(b,t,o)
    except Exception:continue
    al=a[...,3]>200;x=a[...,:3].astype(int);n_=max(1,al.sum())
    c=((np.abs(x-(32,210,236)).max(2)<16)&al).sum()/n_;r=((np.abs(x-(24,170,96)).max(2)<16)&al).sum()/n_
    if c>.3 or r>.3:print(e[0],i,t['w'],t['h'],round(float(c),2),round(float(r),2))
print('完',k)
