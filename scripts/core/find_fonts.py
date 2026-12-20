import sys,json,struct,re,multiprocessing as mp
sys.path.insert(0,'.')
import rdblib
def init():
    global R;R=rdblib.RdiIndex()
def work(i):
    n=R.names[i]
    try:_,b=R.read_chk(n)
    except Exception: return []
    out=[]
    for m in re.finditer(rb'UNCDFONT|PS2 FONT|PS2 FNTA',b):
        p=m.start()
        if m.group()==b'UNCDFONT':
            cnt,w,h=struct.unpack_from('<III',b,p+16);out.append((n,m.group().decode(),p,cnt,w,h,len(b)))
        else: out.append((n,m.group().decode(),p,0,0,0,len(b)))
    return out
if __name__=='__main__':
    r=rdblib.RdiIndex()
    todo=[i for i,(v,d,f) in enumerate(r.entries) if f in(0,0x20) and d<=64<<20]
    res=[]
    with mp.Pool(10,initializer=init) as p:
        for o in p.imap_unordered(work,todo,chunksize=8): res+=o
    for x in sorted(res): print(x)
