"""python 滿座.py [D|N|S] CODE…  從 輸出_清場 讀、寫到 輸出：
S：會動的觀眾 9,580 人（原版上限，不加人數以免閃退）全部排到靠近場地的前排，一個座位一人
D/N：每一排座位再鋪整排觀眾貼片（素材＝遊戲自己的觀眾圖），併進現有的透明材質，不多佔材質槽；看台形狀不變"""
import sys,os,re,struct,time,numpy as np,cv2;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H]
_a=sys.argv;sys.argv=['x'];from 裝球場 import ST;import 造球場 as M,注入 as J,環境 as E,座椅,特殊座位;sys.argv=_a
import cpbl_assets,build_cpbl_mod,座位支撐 as 支撐;I=J.I;SRC,OUT=H+'/輸出_清場/',H+'/輸出/';NS=9580;WI,HI=2.6,1.25
W=lambda q:(q-[0,0,63.64])*.3048
def rows(c):
    R=座椅.rows(c);p,d,n=R['p'].astype(float),R['d'].astype(float),R['n'];u=d/np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6);F=np.stack([-u[:,2],0*u[:,0],u[:,0]],1);F*=np.sign((F*(np.array([0,0,-40.])-p)).sum(1,keepdims=True)+1e-9)
    far=np.linalg.norm(d,axis=1)>4;t=(np.array([0,0,63.64-90.])-p)*[1,0,1];t/=np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-6);F[far]=t[far]   # 散座：同一筆資料但相隔很遠，各自一格
    k=np.repeat(np.arange(len(n)),n);j=np.arange(n.sum())-np.repeat(np.cumsum(n)-n,n);P=W(p[k]+d[k]*j[:,None]);Q=[];sec=R['sec']
    for s in np.unique(sec):
        i=np.where(sec==s)[0];a,b=i[0],i[-1]
        if len(i)>3:e=lambda t,v:p[t]+d[t]*(n[t]-1)*v;Q.append(W(np.array([e(a,0),e(a,1),e(b,1),e(b,0)])))
    return dict(P=P,k=k,j=j,F=F[k],n=n,D=np.where(far[:,None],np.stack([t[:,2],0*t[:,0],-t[:,0]],1)*2.35,d)*.3048,far=far,Q=np.array([q for q in Q if q[...,1].min()>-20]))
def vb(B,e):o=e['v_off']-e['gpu_off'];return np.frombuffer(B.gpu[e['slot_idx']],np.uint8,e['v_cnt']*e['stride'],o).reshape(-1,e['stride']).copy()
def tris(B,e):x=np.frombuffer(B.gpu[e['slot_idx']],'<u2',e['i_cnt'],e['i_off']-e['gpu_off']).astype(int);t=np.stack([x[:-2],x[1:-1],x[2:]],1);t[1::2]=t[1::2][:,[0,2,1]];return t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
def tris1(B,e):
    n=(e.get('strp_counts') or [e['i_cnt']])[0];return tris(B,dict(e,i_cnt=n))
def put(B,e,v,t,mn,mx,ex):
    """多段網格：第 2 段以後維持縮成一點（3 點 4 索引），排在後面，和 build_chk 寫法相同"""
    B.mesh(e,v.tobytes()+v[:1].tobytes()*3*ex,t,mn,mx)
    if ex:
        i=e['slot_idx'];n=len(t)*6;o=(len(v)+3*ex)*e['stride'];b=B.gpu[i][:o+n*2]+b'\0'*8*ex;b+=b'\0'*(-len(b)%16);B.gpu[i]=b;B.sizes[i]=len(b);c=e['chunk_pos'];ch=B.hdr[c:c+e['chunk_sz']];vo=ch.find(b'VTX0',ch.find(b'GADR'));struct.pack_into('<I',B.hdr,c+vo+8,len(v))
def vis(e,v):return e['stride']>=12 and v[:,4:8].copy().view('<f4').max()>-50
MULTI=[]   # 多段網格的看台（天使外野整區）：只用來判斷座位有沒有支撐，漏掉會被當成漂浮觀眾
def solid(B):
    o=[];MULTI.clear()
    for m in B.M['mats']:
        e=m['mesh']
        if not e or e['stride'] not in(60,64,68):continue
        v=vb(B,e)
        if not vis(e,v):continue
        p=v[:,:12].copy().view('<f4').astype(float)
        if np.ptp(p[:,0])>700 or m['flags']&I.FL['abit']:continue
        if e.get('vtx_counts') and len(e['vtx_counts'])>1:MULTI.append(p[tris1(B,e)]);continue
        o.append(p[tris(B,e)])
    return np.concatenate(o)
def keep(c,V):
    r=rows(c);k=(r['P'][:,1]>-20)&E.nopit(r['P'],V,log=lambda *a:None);k&=支撐.ok(r['P'],np.concatenate([V,*MULTI]),.9,1.15);r['ok']=k;   # 腳下 0.25 公尺內沒有看台＝漂浮，不放人
    P=r['P'];n=len(r['n']);cx=np.zeros((n,3));np.add.at(cx,r['k'],P);cx/=np.maximum(r['n'],1)[:,None]
    az=np.degrees(np.arctan2(cx[:,0],-(cx[:,2]+19)));rr=np.hypot(cx[:,0],cx[:,2]+19);b=(np.floor(az/4)).astype(int);f={x:rr[b==x].min() for x in np.unique(b)};dep=np.array([rr[i]-f[b[i]] for i in range(n)])+1.2*(cx[:,1]-3).clip(0)
    dk=np.zeros(n,int)   # 第幾層：同一方位的排由低到高，高度跳超過 2.2 公尺就是上一層
    for x in np.unique(b):
        i=np.flatnonzero(b==x);i=i[np.argsort(cx[i,1])];dk[i]=np.r_[0,np.cumsum(np.diff(cx[i,1])>2.2)]
    of=J.outer(cx);r['of']=of;r['dk']=dk;sc=np.where(of,dep*.2,dep+np.where(dk>0,500,0));sc=sc-(1000*of if c=='NYY' else 0);o=np.argsort(sc,kind='stable')   # 外野優先，內野先坐滿一樓
    use=np.zeros(n,bool);t=0;cnt=np.bincount(r['k'][k],minlength=n)
    for i in o:
        if t+cnt[i]>NS:continue
        use[i]=1;t+=cnt[i]
    r['live']=use;return r
def spect(c,B):
    r=keep(c,solid(B));k=r['ok']&r['live'][r['k']];P=r['P'][k];Y=np.arctan2(r['F'][k,0],r['F'][k,2]);raw=build_cpbl_mod.RepackRdiIndex().read_chk('SPECTTK.CHK')[1];b,n=J.crowd(raw,P,Y,r['Q']);b,m,h=特殊座位.fix(b);assert len(b)==len(raw);open(f'{OUT}SPECT_{ST[c][0]}.CHK','wb').write(b);u=r['live'];q=lambda m_:int(((r['ok'])&u[r['k']]&m_[r['k']]).sum());print(c,'會動的觀眾',m,'外野',q(r['of']),'／',int((r['ok']&r['of'][r['k']]).sum()),'內野一樓',q(~r['of']&(r['dk']==0)),'樓上',q(~r['of']&(r['dk']>0)),'懸空剔除',int((~r['ok']).sum()),'／座位',len(r['P']),'隱藏空塊',h,flush=True)
CO=dict(BOS=(2,3),NYY=(3,14),LAD=(4,14),CHC=(4,2),SF=(0,15),ATL=(3,2),PHI=(2,14),NYM=(4,0),SD=(11,10),SEA=(8,7),HOU=(3,0),LAA=(2,14),BAL=(0,15),COL=(18,15),ARZ=(6,15),CLE=(3,2),MIL=(3,11),PIT=(11,15),DET=(3,0),TOR=(4,14),TEX=(4,2),MIN=(3,2),STL=(2,3),CIN=(2,14),KC=(4,14))   # 主場色、副色：觀眾素材.npy 的編號
def faces(c):a,b=CO[c];return np.load(H+'/觀眾素材.npy'),[a]*7+[13]*3+[b]*2+[12]*2+[14,15],(a,b)
def sheet(c,S,ng):
    A,mix,ab=faces(c);r=np.random.default_rng(5);w=256;nx=S//w;ny=4 if S==1024 else 8;a=np.zeros((S,S,4),np.uint8);mx=(mix*8)[:nx*ny];mx=r.permutation(mx)
    for i,m in enumerate(mx):
        q=A[m].astype(float);al=q[...,3:]/255;bl=cv2.GaussianBlur(q[...,:3]*al,(0,0),5)/np.maximum(cv2.GaussianBlur(al[...,0],(0,0),5)[...,None],1e-3);q[...,:3]=np.where(al>.02,q[...,:3],bl);q=cv2.resize(q.astype('f4'),(w,128),interpolation=cv2.INTER_AREA)
        q=q[:,::-1] if r.random()<.5 else q;q[...,:3]*=(1.0 if ng else 1.02)*r.uniform(.88,1.05);q[...,3]=np.clip((q[...,3]-60)*1.6,0,255);y,x=i//nx,i%nx;a[y*128:(y+1)*128,x*w:(x+1)*w]=q.clip(0,255)
    a[::128,:,3]=0;return a,ny,ab
def newtex(B,t,a):
    S=a.shape[0];mp,bl,bh,of=I.TEX_TPL[S];c=t['chunk'];h=B.hdr;w=struct.pack_into;w('<III',h,c+0x40,S,S,mp);w('<I',h,c+0x70,bl);w('<II',h,c+0x7C,S,S);w('<II',h,c+0x90,mp,bl);w(f'<{mp}I',h,c+0x98,*of)
    for z in range(mp,16):
        if c+0x98+z*4<c+0xDC:w('<I',h,c+0x98+z*4,0)
    w('<I',h,c+0xDC,bh);e=cpbl_assets.encode_bc7_swizzle(np.ascontiguousarray(a),dict(t,w=S,h=S,blob=bl,bh=bh),orig_body=bytes(h));assert len(e)==bl;B.gpu[t['slot']]=bytes(e);B.sizes[t['slot']]=bl
def strips(r,reg):
    """每排依區域、可坐與否切段 → 四邊形（面向場地、單面）"""
    P,k,F,D=r['P'],r['k'],r['F'],r['D'];g=r['ok']&(J.outer(P)==(reg=='out'));near=np.hypot(P[:,0],P[:,2])<30;g&=~(near&r['live'][k]);i=np.flatnonzero(g);cut=np.r_[True,(np.diff(i)!=1)|(np.diff(k[i])!=0)|r['far'][k[i]][1:]];s=i[cut];e=i[np.r_[cut[1:],True]];d=D[k[s]];n=e-s+1
    a,b=P[s]-d*.5,P[e]+d*.5;f=F[s];lv=r['live'][k[s]][:,None];lo,hi=np.where(lv,-.12,.30),np.where(lv,-.42,-.08);U=np.array([0,HI,0]);L=np.linalg.norm(b-a,axis=1);q=np.stack([a+f*lo,b+f*lo,b+f*hi+U,a+f*hi+U],1)
    v=(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])*f).sum(1)<0;q[v]=q[v][:,[1,0,3,2]];o=np.argsort(-np.hypot(q[:,:,0].mean(1),q[:,:,2].mean(1)+40));return q[o],L[o],f[o]
def go(d,c):
    n=d+ST[c][0];b=open(SRC+n+'.CHK','rb').read();B=J.Body(b);I.detect_flags(B.M);V=solid(B);r=keep(c,V);T={};used=set();C={'in':[],'out':[]}
    for m in B.M['mats']:
        e=m['mesh']
        if not e or e['stride']<12:used|=set(B.ids(m));continue
        v=vb(B,e)
        if not vis(e,v):continue
        used|=set(B.ids(m));q=re.search('_p0([67])_',e['name'])
        if not q or e['stride']!=60 or any(x!=3 for x in e['vtx_counts'][1:]):continue
        f=struct.unpack_from('<I',B.hdr,m['off'])[0];t=B.tdict(B.ids(m)[0]);u=v[:,24:28].copy().view('<f2').astype(float)
        if not f&0x200 or f&2 or t['fmt']!=75 or t['w']!=t['h'] or t['w']>1024:continue
        tile=u.max()>1.002
        if u.min()<-.002 or u[:,1].max()>1.002 or tile and t['w']>128:continue
        im=B.img(t['idx'])
        if im[...,3].min()<100:C['in' if q[1]=='6' else 'out'].append((t['w']>512,tile,len(v),m,t,im,u))
    NT=('dmy','tamp','mound','dirt','mark','foot','spike','groundcol','_lym');free=sorted([t for t in B.M['tex'] if t['fmt']==75 and t['idx'] not in used and not any(w in t['name'].lower() for w in NT)],key=lambda t:-t['w']*t['h']);rep=[]
    for reg in('in','out'):
        q,L,f=strips(r,reg)
        if not len(q):continue
        assert C[reg],(c,d,reg,'沒有可共用的透明材質');_,tile,_,m,t,im,u=min(C[reg],key=lambda x:x[:3]);S=2048 if t['w']>512 else 1024;a,ny,ab=sheet(c,S,d=='N');s=t['w'];a[S//2:S//2+s,:S if tile else s]=np.tile(im,(1,S//s,1)) if tile else im;z=free.pop(0);newtex(B,z,a)
        for j,x in enumerate(struct.unpack_from('<16H',B.hdr,m['off']+12)):
            if x==t['idx']:struct.pack_into('<H',B.hdr,m['off']+12+2*j,z['idx'])
        e=m['mesh'];v=vb(B,e);ex=len(e['vtx_counts'])-1;u=(u.clip(0,None)*s+[0,S//2])/S;v[:,24:28]=u.astype('<f2').view(np.uint8).reshape(-1,4);T0=tris1(B,e);v=v[:e['vtx_counts'][0]];rng=np.random.default_rng(3);bn=rng.integers(0,ny,len(q));u0=rng.random(len(q));per=WI*S/256;h=128/S
        w=np.tile(v[0],(len(q)*4,1));p=q.reshape(-1,3).astype('<f4');A=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]);nn=np.repeat((f*.35+[0,.94,0])[:,None],3,1);g=dict(pos=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]).astype('f4'),norm=np.concatenate([nn,nn]).astype('f4'),glow=False);J.shade([g],V.astype('f4'),k=.6);k=len(q);N=np.stack([g['norm'][:k,0],g['norm'][:k,1],g['norm'][:k,2],g['norm'][k:,2]],1)
        w[:,:12]=p.view(np.uint8).reshape(-1,12);w[:,12:24]=N.reshape(-1,3).astype('<f4').view(np.uint8).reshape(-1,12);uv=np.stack([np.stack([u0,(bn+1)*h-1.5/S],1),np.stack([u0+L/per,(bn+1)*h-1.5/S],1),np.stack([u0+L/per,bn*h+.5/S],1),np.stack([u0,bn*h+.5/S],1)],1);w[:,24:28]=uv.reshape(-1,2).astype('<f2').view(np.uint8).reshape(-1,4)
        x=np.arange(k)[:,None]*4+len(v);t3=np.concatenate([np.stack([x+[0,1,2],x+[0,2,3]],1).reshape(-1,3)]);al=np.concatenate([v,w]);assert len(al)<65000,(len(al));pp=al[:,:12].copy().view('<f4');put(B,e,al,np.concatenate([T0,t3]),pp.min(0),pp.max(0),ex);rep.append((reg,'排段',k,'材質',e['name'].split('__')[-1][-20:],s,'→',S,'配色',ab))
    o=B.done();J.check(o,b);open(OUT+n+'.CHK','wb').write(o);print(c,d,round(len(b)/1e6,1),'→',round(len(o)/1e6,1),'MB',rep,flush=True)
if __name__=='__main__':
    for d in sys.argv[1]:
        for c in sys.argv[2:]:
            if d=='S':spect(c,J.Body(open(SRC+'D'+ST[c][0]+'.CHK','rb').read()) if 0 else (lambda B:(I.detect_flags(B.M),B)[1])(J.Body(open(SRC+'D'+ST[c][0]+'.CHK','rb').read())))
            else:go(d,c)
