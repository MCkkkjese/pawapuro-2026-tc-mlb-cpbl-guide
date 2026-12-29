"""LAA、CHC 投手丘上貼圖錯誤的小道具（p06 材質、20 公分）→ 縮成一點"""
import sys;sys.argv=['x'];from 滿座 import *
for c in('LAA','CHC'):
    for d in 'DN':
        for base in(SRC,OUT):
            f=base+d+ST[c][0]+'.CHK';raw=open(f,'rb').read();B=J.Body(raw);n=0
            for m in B.M['mats']:
                e=m['mesh']
                if not e or e['stride']<12 or not re.search('_p0[2-7]_',e['name']):continue
                v=vb(B,e);p=v[:,:12].copy().view('<f4');k=(np.abs(p[:,0])<1.2)&(np.abs(p[:,2]+18.8)<2)&(p[:,1]<.6)&(p[:,1]>0)
                if k.any():
                    t=tris(B,e);a=k[t];assert (a.all(1)==a.any(1)).all();b=bytearray(B.gpu[e['slot_idx']]);o=e['v_off']-e['gpu_off'];i0=np.flatnonzero(k)[0];q=p[i0].copy();q[1]=-1;n+=int(a.all(1).sum())
                    for i in np.flatnonzero(k):b[o+i*e['stride']:o+i*e['stride']+12]=q.tobytes()
                    B.gpu[e['slot_idx']]=bytes(b)
            b=B.done();J.check(b,raw);assert len(b)==len(raw);open(f,'wb').write(b);print(c,d,n)
