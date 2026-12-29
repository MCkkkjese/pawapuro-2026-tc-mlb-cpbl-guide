# 呼叫圖：函式起點=bl目標∪資料段函式指標；func(pc) callers callees globals
import sys;_a=sys.argv;sys.argv=['x'];from refs import *;sys.argv=_a
import numpy as np,os,struct,pickle
im=(w&0x3ffffff).astype(np.int64);im=np.where(im&(1<<25),im-(1<<26),im);T=pc+4*im
isbl=(w&0xfc000000)==0x94000000;isb=(w&0xfc000000)==0x14000000
q=np.frombuffer(b,'<u8',(len(b)-0x5050000)//8,0x5050000)
dp=q[(q>0x1000)&(q<0x2ef0000)&(q&3==0)].astype(np.int64)
st=np.unique(np.concatenate([T[isbl],dp]));st=st[(st>=0)&(st<0x2ef0000)]
def fn(a):return int(st[np.searchsorted(st,a,'right')-1])
def end(f):
    i=np.searchsorted(st,f,'right');return int(st[i]) if i<len(st) else 0x2ef0000
def callers(f):
    k=(isbl|isb)&(T==f);return sorted({fn(int(x)) for x in pc[k]})
def callees(f):
    s=slice(f//4,end(f)//4);k=isbl[s]|(isb[s]&((T[s]<f)|(T[s]>=end(f))));return [int(x) for x in dict.fromkeys(T[s][k].tolist())]
def ptrs(f):
    k=np.flatnonzero(q==f);return [int(x)*8+0x5050000 for x in k]
if __name__=='__main__':
    for x in sys.argv[1:]:
        f=fn(int(x,16));print(x,'fn',hex(f),'end',hex(end(f)),'sz',hex(end(f)-f));print('  callers',[hex(c) for c in callers(f)][:40]);print('  ptrs',[hex(c) for c in ptrs(f)][:20]);print('  callees',[hex(c) for c in callees(f)][:80])
