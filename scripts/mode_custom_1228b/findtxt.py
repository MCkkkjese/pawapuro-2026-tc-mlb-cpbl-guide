# 掃資料檔內文字：findtxt.py k n 字…（UTF-8／UTF-16）
import sys,re,time;sys.path[:0]=['.','/Volumes/威中Mac/實況野球2026/TheShow球場']
import lgimg as g,空位 as K
k,n=int(sys.argv[1]),int(sys.argv[2]);W=[w.encode() for w in sys.argv[3:]]+[w.encode('utf-16-le') for w in sys.argv[3:]]
rx=re.compile(b'|'.join(re.escape(w) for w in W));t=time.time();c=0
E=[e for e in K.rdi()[2] if e[2]<4e6 and not re.match(r'(L2D_|SE_|BGM|VOICE|MOT|FACE|HAIR|C\d|TEAMLOGO|SCS_LOGO)',e[0])]
E.sort(key=lambda e:(not re.match('PEN|D2D|MES|TXT|STR|COM|SYS',e[0]),e[2]))
for e in E[k::n]:
  if time.time()-t>105:print('逾時',c,len(E[k::n]));break
  c+=1
  try:b=g.L.read(e[0])
  except Exception:continue
  m=rx.findall(b)
  if m:i=rx.search(b).start();print(e[0],e[2],len(m),hex(i),b[max(0,i-20):i+40])
print('完',k,c)
