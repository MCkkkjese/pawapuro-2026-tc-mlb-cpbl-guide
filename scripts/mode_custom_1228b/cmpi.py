import sys,os,time
c=sys.argv[1:];sys.argv=['x','t','BOS,NYY,LAD,CHC,SF,ATL,PHI,NYM,SD,SEA,HOU,LAA,BAL,COL,ARZ,CLE,MIL,PIT,DET,TOR,TEX,MIN,STL,CIN,KC'];os.chdir('/Volumes/威中Mac/實況野球2026/TheShow球場');sys.path.insert(0,'.')
from 裝球場 import *
import numpy as np
d,eo,E=rdi();f=open(D+'/RES10.RDB','rb');bad=0
for n,s in FILES.items():
  if c and not any(x in n for x in c):continue
  try:a=read(d,E,f,n)
  except Exception as e:print('讀取失敗',n,repr(e)[:80]);bad+=1;continue
  b=open(f'{H}/輸出/{s}','rb').read()
  if a!=b:
    bad+=1
    if len(a)!=len(b):print('長度不同',n,len(a),len(b));continue
    k=np.flatnonzero(np.frombuffer(a,'u1')!=np.frombuffer(b,'u1'));print('不同',n,len(a),'相異',len(k),hex(k[0]),hex(k[-1]))
  del a,b
print('檢查完',len(FILES),'不同',bad)
