"""python 補點.py 底檔名…  直接在現有的 輸出/C*.CHK 上加補面（不重建），用很密的角度找剩下的漏球。
看得到的面在不能動的內野格、但球會飛進外野格的，在進外野格的地方補一塊擋面。內野格一個位元組都不動。"""
import sys,os;_v=sys.argv;sys.argv=['x'];from 補漏 import *;sys.argv=_v;import time
CAP=330000;MXC=590;N=int(os.environ.get('N',64))
def add(b,ex):
    """把三角形加進外野格"""
    C,_,(nx,ny,nz)=OA.parse_atari_cells(b);gm=np.array(struct.unpack_from('<6f',b,0x24));lo,hi=gm[:3],gm[3:];cs=(hi-lo)/[nx,ny,nz];new={}
    for a,c,d,m,nn in ex:
        T=np.clip(np.array([a,c,d]),lo+.5,hi-.5);p=np.clip(np.floor((T.min(0)-.5-lo)/cs),0,[nx-1,0,nz-1]).astype(int);q=np.clip(np.floor((T.max(0)+.5-lo)/cs),0,[nx-1,0,nz-1]).astype(int)
        for iz in range(p[2],min(q[2],5)+1):
            for ix in range(p[0],q[0]+1):new.setdefault(iz*nx+ix,[]).append((T,m,nn))
    out=bytearray(b[:0x40]);mx=0
    for ci,p,vo,nv,to,nt,*_ in C:
        e=new.get(ci)
        if not e or ci//nx>=6:out+=b[p:(to+nt*32+31)&~31];continue
        out+=b[p:p+24]+struct.pack('<2I',nv+3*len(e),0)+b[vo:vo+16*nv]
        for T,m,nn in e:out+=b''.join(struct.pack('<3fI',*v,0) for v in T)
        out+=struct.pack('<4I',2,2,0,nt+len(e))+b[to:to+32*nt];mx=max(mx,nt+len(e))
        for i,(T,m,nn) in enumerate(e):out+=struct.pack('<4H2I4f',nv+3*i,nv+3*i+1,nv+3*i+2,m,0,0,*nn,1.)
        out+=b'\0'*(-len(out)%32)
    out+=b'\xff'+b'\xcc'*15+b'CHUNKEND'+b'\0'*8;L=len(out);struct.pack_into('<I',out,0xC,L);struct.pack_into('<2I',out,0x18,L-0x20,L-0x3f);o=bytes(out);D,_,_=OA.parse_atari_cells(o);assert len(D)==len(C)
    for q,w in zip(C,D):
        assert w[5]==q[5]+(len(new.get(q[0],[])) if q[0]//nx<6 else 0)
        if q[0]//nx>=6:e=q[4]+q[5]*32-q[1];assert b[q[1]:q[1]+e]==o[w[1]:w[1]+e]
    return o,mx
def scan(P0,rv,rt,zl,only=None):
    o=[]
    for i,(P,a,T,k) in enumerate(P0):
        if only is not None and i not in only:continue
        c,_=first(rt,P);f=np.hypot(c[0],c[2])-np.hypot(a[0],a[2])
        if f>3 or c[1]<a[1]-3:o.append((i,c,round(float(f),1)))
    return o
if __name__=='__main__':
    for n in sys.argv[1:]:
        t0=time.time();V=solid(n);k=np.hypot(V[...,0].mean(1),V[...,2].mean(1))<190;v=V[k&(V[...,2].min(1)<-15)];rv=R2(v);b=b0=open(f'{H}/輸出/C{n}.CHK','rb').read();gm=np.array(struct.unpack_from('<6f',b,0x24))/10;zl=gm[2]+6*(gm[5]-gm[2])/10;P0=[]
        for az in np.arange(-56,56,2/N)+float(os.environ.get('S',0)):
            for v0,el in((38,14),(42,18),(44,24),(43,32),(47,28),(41,40)):
                P=path(az,v0,el);a,T=first(rv,P)
                if a[2]<-38 and T is not None and not thin(T):P0.append((P,a,T,az))
        t1=time.time();L=scan(P0,rv,R2(cells(b)),zl);n0=len(L);inn=[x for x in L if x[1][2]>=zl-.4];h=[n0];full=0;D={};q=[]
        for it in range(6):
            L=[x for x in L if x[1][2]<zl-.4 and D.get(x[0],0)<2]
            if not L or os.environ.get('CHECK'):break
            ex=[]
            for i,c,f in L:
                D[i]=D.get(i,0)+1;P,a,T,az=P0[i]
                if any(np.linalg.norm(a-z)<1.5 for z in q):continue
                q.append(a)
                if a[2]<zl:e=patch([(a,T,az,f)])
                else:   # 進外野格的那一點
                    j=np.flatnonzero(P[:,2]<zl-.3)[0];s=(zl-.3-P[j-1][2])/(P[j][2]-P[j-1][2]);w=P[j-1]+s*(P[j]-P[j-1]);d=np.array([P[j][0]-P[j-1][0],0,P[j][2]-P[j-1][2]]);d/=np.linalg.norm(d);y=np.cross([0,1.,0],d);w=w+d*.2;X=np.array([w,w+y,w+[0,1,0]]);e=patch([(w,X,az,f)])
                nb,mx=add(b,ex+e)
                if len(nb)>CAP or mx>MXC:full+=1;continue
                ex+=e
            if ex:b,_=add(b,ex)
            q=[];L=scan(P0,rv,R2(cells(b)),zl,{x[0] for x in L}|set(range(0,len(P0),7)));h.append(len([x for x in L if x[1][2]<zl-.4]))
        L=scan(P0,rv,R2(cells(b)),zl);o=[x for x in L if x[1][2]<zl-.4];print(n,'球',len(P0),'原漏',n0,'其中內野格',len(inn),'→',len(L),'外野格剩',len(o),[(round(float(P0[i][3]),2),f) for i,c,f in o[:5]],'每輪',h,'滿',full,'大小',len(b0),'→',len(b),round(t1-t0),round(time.time()-t0),'秒',flush=True)
        if not os.environ.get('CHECK'):open(f'{H}/輸出/C{n}.CHK','wb').write(b)
