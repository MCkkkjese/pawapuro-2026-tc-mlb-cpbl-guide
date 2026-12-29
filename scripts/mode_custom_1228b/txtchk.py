# 版面檔內的聯盟／季後賽文字 → M/C/F 版（同長度，不足補 0）
import sys,re,pickle,os;sys.path.insert(0,'.')
import lgimg as g
R=pickle.load(open('layt.pkl','rb'))
Q={'M':('美國聯盟','國家聯盟','美聯','國聯','賽揚獎','世界大賽'),'C':('中華職棒','中華職棒','中職','中職','投手獎','台灣大賽'),'F':('第二聯盟','第一聯盟','二聯','一聯','投手獎','總冠軍賽')}
rx=re.compile('太平洋聯盟|中央聯盟|洋聯|央聯|澤村賞|日本大賽|高潮系列賽|日本一')
os.makedirs('lgput',exist_ok=True)
for m,q in Q.items():
  T=dict(zip(('太平洋聯盟','中央聯盟','洋聯','央聯','澤村賞','日本大賽'),q));T.update({'高潮系列賽':'季後系列賽','日本一':'總冠軍'})
  for n,L in R.items():
    if n.startswith('LIFE'):continue
    p='lgput/'+m+n;b=bytearray(open(p,'rb').read() if os.path.exists(p) and '重' not in sys.argv else g.L.read(n))
    for s,z in L:
      o=z.encode();w=rx.sub(lambda x:T[x[0]],z).encode();assert len(w)<=len(o)
      if b[s:s+len(o)]==o:b[s:s+len(o)]=w+bytes(len(o)-len(w))
      else:assert b[s:s+len(w)]==w,(n,z)
    open(p,'wb').write(b)
print(len(os.listdir('lgput')))
