# 各聯盟版圖檔：沒有刻意改過的格子，全部同步成現行日職版（避免舊漏翻殘留）
import sys,os;sys.path.insert(0,'.')
import flcard as F,lgimg as g,txlib,圖檔 as G
import 空位 as K
KEEP={'PEN_MAIN_MENU.CHK':{162,167,168,169,171,172,156,0}}
E={e[0] for e in K.rdi(F.D+'/RES00.RDI')[2]};os.makedirs('flsync',exist_ok=True)
for n,J in list(g.J.items()):
  keep=set(J)|KEEP.get(n,set());a=G.read(F.D,n);T=list(txlib.locate(a))
  for m in 'MCF':
    if m+n not in E:print('無',m+n);continue
    b=bytearray(G.read(F.D,m+n));U=list(txlib.locate(b));d=[]
    if len(b)!=len(a):print(m+n,'長度不同',len(b),len(a));continue
    for i,((t,o),(u,p)) in enumerate(zip(T,U)):
      if i in keep:continue
      if a[o:o+t['blob']]!=b[p:p+u['blob']]:b[p:p+u['blob']]=a[o:o+t['blob']];d.append(i)
    if d:open('flsync/'+m+n,'wb').write(b);print(m+n,'同步',d)
