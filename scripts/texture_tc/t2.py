from live import *;import collections,re,time,pickle,hashlib;from multiprocessing import Pool
import txlib,chklib
def w(ns):
    L=Live();o=[]
    for n in ns:
        try:
            b=L.read(n)
            if b[:4]!=b'CHK ':o.append((n,'nochk'));continue
            for t,off in txlib.locate(b):o.append((n,t['name'],t['w'],t['h'],t['fmt'],t['blob'],t['bh'],off,t['chunk'],hashlib.md5(b[off:off+t['blob']]).hexdigest()))
        except Exception as e:o.append((n,'ERR '+repr(e)[:60]))
    return o
if __name__=='__main__':
    L=Live();N=[n for n in L.names if L.e[n][2] in(0,0x20)];t=time.time()
    with Pool(6) as p:R=sum(p.imap_unordered(w,[N[i:i+40] for i in range(0,len(N),40)]),[])
    pickle.dump(R,open('tex.pkl','wb'));T_=[r for r in R if len(r)>2];print(time.time()-t,len(T_),len({r[9] for r in T_}))
    print(collections.Counter(r[4] for r in T_));print(collections.Counter(r[1][:40] for r in R if len(r)==2).most_common(8))
    for f in {r[4] for r in T_}:
        x=[r for r in T_ if r[4]==f][:3];print(f,[(r[0],r[1],r[2],r[3],r[5],r[5]/(r[2]*r[3])) for r in x])
    g=collections.Counter(re.sub(r'\d+','#',r[0]) for r in T_);print(len(g),g.most_common(60))
