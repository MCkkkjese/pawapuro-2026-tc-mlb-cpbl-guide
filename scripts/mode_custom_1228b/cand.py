import sys;sys.path[:0]=['.','t30']
import st,mem,struct,csv
S,T,X=st.get();b=mem.rd(S+0xc859c0,0x60000)
D='/Volumes/威中Mac/實況野球2026/data_2026/'
import pros
for cn in(0,1):
  L=pros.load(cn);nm=[(r['姓名'].split('．')[0] if cn else pros.F.disp(*pros.F.split(r['姓名'])),r) for r in L]
  hit=[(b.find(pros.BC.encode_name(n,{}).rstrip(b'\0')+b'\0'),n,r['守備位置'],r['y']) for n,r in nm];hit=[h for h in hit if h[0]>=0]
  print('中職' if cn else '美職','名單內',len(hit),'/',len(L),sorted(hit)[:8],[h[1] for h in hit[-5:]])
