import sys,re,time,numpy as np;sys.path[:0]=['.','/Volumes/威中Mac/實況野球2026/TheShow球場']
import lgimg as g,txlib,空位 as K
E=K.rdi()[2];N=[e for e in E if e[2]<6e6 and re.match(r'(COM|FLAG|PEN|REC|SYS|TM|TEAM|MENU|SEL|UI|D2D|G2D|M2D|T2D|VS|ST_|SP_|MODE|TOP|PL_|MEM|MARK|ICON|CMN|LOGO|MYL|LIFE)',e[0]) and not re.match('PEN_BG|TEAM_|TEAMLOGO',e[0])];t0=time.time();print(len(N))
for e in N:
  if time.time()-t0>100:print('逾時',e[0]);break
  try:b=g.L.read(e[0]);T=list(txlib.locate(b))
  except Exception:continue
  for i,(t,o) in enumerate(T):
    if t['w']*t['h']>1024*1024:continue
    try:a=g.dec(b,t,o)
    except Exception:continue
    al=a[...,3]>200;c=(np.abs(a[...,:3].astype(int)-(32,210,236)).max(2)<14)&al;r=(np.abs(a[...,:3].astype(int)-(24,170,96)).max(2)<16)&al
    if c.sum()>120 and r.sum()>120:print(e[0],i,t['w'],t['h'],int(c.sum()),int(r.sum()))
