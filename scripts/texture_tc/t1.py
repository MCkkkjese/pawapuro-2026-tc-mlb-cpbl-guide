from live import *;import collections,re,time
L=Live();print(len(L.names));c=collections.Counter((e[2],) for e in L.e.values());print(c)
g=collections.defaultdict(lambda:[0,0]);
for n,(v,d,f) in L.e.items():
    k=re.sub(r'\d+','#',n)[:14];g[k][0]+=1;g[k][1]+=d
for k,(a,b) in sorted(g.items(),key=lambda x:-x[1][1])[:110]:print(k,a,b>>20,end=' | ')
t=time.time();b=L.read('MODESELECT.CHK');print('\n',len(b),time.time()-t)
live_same=0
O=Live(True);print('MODESELECT 已改?',b!=O.read('MODESELECT.CHK'))
import glob
for p in sorted(glob.glob('/Volumes/威中Mac/實況野球2026/拆包遊戲/pawapuro2026/work/patched_chk/*.body')):
    n=os.path.basename(p)[:-5];print(n,'live=patched' if L.read(n)==open(p,'rb').read() else 'live≠patched','live=原版' if L.read(n)==O.read(n) else '')
