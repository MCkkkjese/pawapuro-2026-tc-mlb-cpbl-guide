import numpy as np,sys
a=np.frombuffer(open('A.bin','rb').read(),np.uint8);b=np.frombuffer(open('B.bin','rb').read(),np.uint8);d=np.flatnonzero(a!=b)
def runs(o,g=8):
  o=np.array(sorted(o));k=np.split(o,np.flatnonzero(np.diff(o)>g)+1);return ' '.join('%x-%x'%(x[0],x[-1]) for x in k)
P=d[d<0x6254e8];pi=P//0x1278;print('球員池',len(P),'人',len(set(pi.tolist())),'欄',runs(set((P%0x1278).tolist()))[:900])
T=d[(d>=0x6254e8)&(d<0x69fe60)]-0x6254e8;print('球隊',len(T),runs(set((T%0x7a98).tolist()))[:1500])
r=d[d>=0x69fe60];g=np.split(r,np.flatnonzero(np.diff(r)>0x200)+1);print(len(r),'段',len(g))
for x in g[:80]:print('%x-%x(%d)'%(x[0],x[-1],len(x)),end='; ')
