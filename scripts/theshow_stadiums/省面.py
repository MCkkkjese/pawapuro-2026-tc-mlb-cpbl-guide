"""python 省面.py 底檔名  拿掉外野格裡「完全被同平面、同材質大片蓋住」的小三角形，騰出空間給補漏。內野格不動"""
import sys,os;_v=sys.argv;sys.argv=['x'];from 補點 import *;sys.argv=_v
def slim(b):
    C,_,(nx,ny,nz)=OA.parse_atari_cells(b);out=bytearray(b[:0x40]);tot=0
    for ci,p,vo,nv,to,nt,*_ in C:
        if ci//nx>=6 or nt<2:out+=b[p:(to+nt*32+31)&~31];continue
        v=np.frombuffer(b,'<f4',nv*4,vo).reshape(-1,4);raw=np.frombuffer(b,np.uint8,nt*32,to).reshape(-1,32).copy();q=raw[:,:8].copy().view('<u2').astype(int);T=v[q[:,:3],:3].astype(float)/10;N_=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A_=np.linalg.norm(N_,axis=1);N_/=np.maximum(A_,1e-9)[:,None];keep=np.ones(nt,bool)
        for i in np.argsort(A_):
            for j in np.flatnonzero((A_>A_[i])&(N_@N_[i]>.97)&(q[:,3]==q[i,3])):
                P_=T[i]-T[j,0]
                if np.abs(P_@N_[j]).max()>.25:continue
                M=np.linalg.lstsq(np.stack([T[j,1]-T[j,0],T[j,2]-T[j,0]],1),P_.T,rcond=None)[0]
                if (M>=-.03).all() and (M.sum(0)<=1.03).all():keep[i]=0;break
        tot+=int((~keep).sum());q=q[keep];raw=raw[keep];k,inv=np.unique(np.round(v[q[:,:3].ravel(),:3],1),axis=0,return_index=True)[1],None
        src=q[:,:3].ravel();key={};vl=[];ni=[]
        for s in src:
            t=v[s].tobytes()
            if t not in key:key[t]=len(vl);vl.append(t)
            ni.append(key[t])
        raw[:,:6]=np.array(ni,'<u2').reshape(-1,3).view(np.uint8).reshape(-1,6)
        out+=b[p:p+24]+struct.pack('<2I',len(vl),0)+b''.join(vl)+struct.pack('<4I',2,2,0,len(q))+raw.tobytes();out+=b'\0'*(-len(out)%32)
    out+=b'\xff'+b'\xcc'*15+b'CHUNKEND'+b'\0'*8;L=len(out);struct.pack_into('<I',out,0xC,L);struct.pack_into('<2I',out,0x18,L-0x20,L-0x3f);o=bytes(out);D,_,_=OA.parse_atari_cells(o);assert len(D)==len(C)
    for q,w in zip(C,D):
        if q[0]//nx>=6:e=q[4]+q[5]*32-q[1];assert b[q[1]:q[1]+e]==o[w[1]:w[1]+e]
    return o,tot
if __name__=='__main__':
    for n in sys.argv[1:]:
        f=f'{H}/輸出/C{n}.CHK';b=open(f,'rb').read();o,t=slim(b);open(f,'wb').write(o);print(n,'拿掉',t,len(b),'→',len(o))
