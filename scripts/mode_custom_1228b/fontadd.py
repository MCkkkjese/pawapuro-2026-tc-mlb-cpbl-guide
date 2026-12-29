# 把球員名字缺的字加進 COMMON_FONT／G2D_FONT（擴充字庫，不動原有字）→ fontput/
import os,sys,re
from fontmiss import *
from diffg import R,C
sys.path.insert(0,B+'/libs');import font_expand as X,font_patch as Q
from PIL import ImageFont
s=S['G2D_FONT.CHK',50,50];need=set(open('fontneed.txt').read())
c=g(T,A,'SEN_SCS.CHK')
for m in re.finditer(rb'(?:[\xe4-\xe9][\x80-\xbf]{2}){2,4}\0',c):need|={ch for ch in m[0][:-1].decode('utf8','ignore') if ord(ch) not in s}
need|={ch for ch in '李翔' if ord(ch) not in s}
import farm as F
for L in F.names():need|={ch for x in L for ch in x[0] if ord(ch)>0x3000 and ord(ch) not in s}
L=list('佾侰俞冉喆堃崧昀棠濬瀚爲玠琞琮瑄畯翊翾茗荅葳誥鄧鈺鍇鐿閎閔阮顗');print(len(L),''.join(L));os.makedirs('fontput',exist_ok=True)
ft={w:ImageFont.truetype(Q.FONT_TTC,z) for w,z in{56:54,50:48,44:42}.items()}
for f in('COMMON_FONT.CHK','G2D_FONT.CHK'):
  b=g(R,C,f);assert X.rebuild(b)==b,'還原自檢'
  n=X.rebuild(b,{56:L,50:L,44:L},lambda ch,w,h:Q.render_4bpp_glyph(ch,w,h,ft[w]))
  for a,z in zip(X._walk(b),X._walk(n)):
    if a['payload'].startswith(b'UNCDFONT'):X.selfcheck(a['payload'],z['payload'],L)
  open('fontput/'+f,'wb').write(n);print(f,len(b),'→',len(n))
