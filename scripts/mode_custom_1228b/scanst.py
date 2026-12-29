import sys,zlib,struct
R='/Volumes/威中Mac/實況野球2026'
sys.path[:0]=['.',R+'/貼圖中文化',R+'/TheShow球場']
import 空位 as K,圖檔 as G,flcard as F
q='ステージ'.encode();n=0
for e in K.rdi(F.D+'/RES00.RDI')[2]:
  if not e[0].endswith('.CHK') or not e[0].startswith(('PEN','SEN','COM','G2D','D2D','MSG','TXT','STR')) or e[0].startswith(('PEN_BG','G2D_TM')):continue
  try:b=G.read(F.D,e[0])
  except BaseException:continue
  n+=1;p=b.find(q)
  while p>=0:
    s=b.rfind(b'\0',0,p)+1;print(e[0],hex(p),b[s:b.find(b'\0',p)][:80].decode('utf8','replace'),flush=True);p=b.find(q,p+12)
print('掃',n)
