"""python 打光.py CODE…  夜間燈光圖重做（讀 燈備/N*.CHK，寫 燈/）：
原廠每個面的受光烘焙在 lm_*_ngt（BC6H），我們的建模以前整塊只取一個隨機像素 → 有的全黑。
做法：把 lm 換成由暗到亮的漸層（色塊取自原廠），每個頂點依燈柱位置算出受光，寫進第二組貼圖座標（位移 28）。數值對齊日職六座室外球場。"""
exec(open('/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b/解燈.py').read().split("\nif __name__")[0])
KS=('lm_infield_ngt','lm_outfield_ngt','alpha_infield_ngt','alpha_outfield_ngt','lm_soto_ngt','ls_infield_ngt','ls_outfield_ngt','ls_soto_ngt')
PK=Z+'/cz/色塊.npz'
def palette():
    if not os.path.exists(PK):
        exec(open('base.py').read(),globals());B6=[];V6=[];B4=[];V4=[]
        for s in('KOSHIEN','JINGU','YOKOHAMA','CHIBA','MIYAGI','HIROSHIMA'):
            N=J.Body(rd0([e for e in E if e[0]=='N'+s+'.CHK'][0]))
            for i,t in N.T.items():
                if '_ngt.tsr' not in t['name'] or N.tdict(i)['fmt'] not in(73,69):continue
                f=N.tdict(i)['fmt'];d,w,h=lin(N,i);a=lm(N,i,'bc6' if f==73 else 'bc4')[...,:3].astype(int);a=a.reshape(h//4,4,w//4,4,3).transpose(0,2,1,3,4).reshape(-1,16,3);b=np.frombuffer(d,'u1').reshape(-1,16 if f==73 else 8)
                if f==73:
                    k=(np.ptp(a.reshape(len(a),-1),axis=1)<=np.maximum(3,a.mean((1,2))*.05));B6.append(b[k]);V6.append(a[k].mean((1,2)))
                else:k=np.ptp(a[...,0],axis=1)<=2;B4.append(b[k]);V4.append(a[k][...,0].mean(1))
        np.savez(PK,b6=np.concatenate(B6),v6=np.concatenate(V6),b4=np.concatenate(B4),v4=np.concatenate(V4))
    z=np.load(PK);return z['b6'],z['v6'],z['b4'],z['v4']
LO,HI=6.,236.
def fill(B,i,col):   # col(ncol)->ncol 個區塊
    t=B.tdict(i);n=16 if t['fmt']==73 else 8;of=[x for x in struct.unpack_from('<16I',B.hdr,t['chunk']+0x98)];M_=struct.unpack_from('<I',B.hdr,t['chunk']+0x48)[0];M_=min(max(M_,1),12);out=bytearray(t['blob']);of=of[:M_]
    for k,o in enumerate(of):
        if k and o==0:break
        w=max(t['w']>>k,1);hb=max((w+3)//4,1);b=t['bh']
        while b>0 and hb<=8*(1<<(b-1)):b-=1
        L=np.repeat(col(hb).reshape(1,-1),hb,0);end=of[k+1] if k+1<len(of) and of[k+1]>o else t['blob'];s=txlib.swizzle(L,hb*n,hb,1<<b,max(end-o,(hb*n+63)//64*64*((hb+7)//8*8)*2));out[o:end]=s[:end-o]
    B.gpu[t['slot']]=bytes(out)
def light(p,n,LP,soto):
    """p 公尺、n 法線 → 目標亮度（解碼 8 位元尺度）"""
    s=np.zeros(len(p));W=np.zeros(len(p))
    for c in LP:
        d=c-p;r=np.linalg.norm(d,axis=1)+1e-6;w=1/(r*r+45.**2);k=(n*d).sum(1)/r;s+=w*np.maximum(k,-.45*k);W+=w
    s/=W;R=np.hypot(p[:,0],p[:,2]+40)
    v=62+76*np.clip(s/.75,0,1)**.8
    v*=1-.28*np.clip((R-75)/75,0,1)          # 離球場越遠越暗一點
    v=np.where(p[:,1]<-.05,np.minimum(v,105),v)
    far=np.clip((R-(105 if soto else 165))/35,0,1);v=v*(1-far)+13*far   # 場外街景維持原廠的暗度
    return v
GND=3.4   # 草皮、紅土、壘包全場同一個受光值（原廠球場中心約 1～2.5）
GK=dict(BAL=.40,COL=.48,LAD=.81,SD=1.2,BOS=1.05)   # 各球場場景曝光不同，校正到同樣亮度（打擊畫面草皮約 188）
def flat6(f):
    h=int(np.float16(f).view(np.uint16));u=(h*64+30)//31;q=max(0,min(1022,((u<<10)-0x8000)>>16));x=3
    for k in range(6):x|=q<<(5+10*k)
    return np.frombuffer(x.to_bytes(16,'little'),'u1')
def rmask(S,uv):   # 三角形貼圖座標 → 遮罩
    M_=np.zeros((S,S),np.uint8);q=uv-np.floor(uv.min(1,keepdims=True))
    for t in (q*S):
        for ox in(0,1):
            for oy in(0,1):
                if t[:,0].max()>=ox*S and t[:,1].max()>=oy*S:cv2.fillConvexPoly(M_,np.round(t-[ox*S,oy*S]).astype(np.int32),1)
    return cv2.dilate(M_,np.ones((3,3),np.uint8))>0
def dark(B,c,lift=True):
    """過黑的材質提到深灰；堪薩斯外野的黑板改成石牆色"""
    U={}
    for m in B.M['mats']:
        e=m['mesh']
        if not e or e['stride'] not in(60,64,68) or any(w in e['name'] for w in('_p01_','_p05_','_p00_')):continue
        i=B.ids(m)[0]
        if B.tdict(i)['fmt']!=75:continue
        v=vb(B,e)[3];p=v[:,:12].copy().view('<f4').astype(float)
        if p[:,1].max()<-100:continue
        U.setdefault(i,[]).append((p,v[:,24:28].copy().view('<f2').astype(float),np.asarray(e['tris']).reshape(-1,3)))
    n=0;kc=0
    for i,L in U.items():
        x=B.img(i).copy();o=x.copy();l=x[...,:3].max(2).astype(float);S=x.shape[0]
        if c=='KC':
            M_=np.zeros((S,S),bool);C_=M_.copy();F_=M_.copy()
            for p,uv,t in L:
                q=p[t];k=q.mean(1);g=(k[:,2]<-92)&(k[:,2]>-170)&(np.abs(k[:,0])<80)&(q[...,1].max(1)>3.3)&(k[:,1]>2.6)&(k[:,1]<16)
                if g.any():M_|=rmask(S,uv[t[g]])
                h=g&(np.abs(k[:,0])<15)
                if h.any():C_|=rmask(S,uv[t[h]])
                w=(k[:,2]<-85)&(k[:,1]<=2.6)&(k[:,1]>.2)&(np.abs(k[:,0])<90)   # 外野牆本身與 LED 條不碰
                if w.any():F_|=rmask(S,uv[t[w]])
            M_&=~F_
            k=M_&(l<50)&(x[...,3]>100)
            if k.any():
                f=.86+.28*np.clip(l/50,0,1)+.10*(np.random.RandomState(1).rand(S//8+1,S//8+1).repeat(8,0).repeat(8,1)[:S,:S]-.5);x[...,:3]=np.where(k[...,None],np.clip(np.where(C_[...,None],np.array([46,74,60.]),np.array([92,102,96.]))*f[...,None],0,255),x[...,:3]).astype(np.uint8);kc+=int(k.sum())
        if lift:
            l=x[...,:3].max(2).astype(float);g=np.clip((46-l)/46,0,1)*(x[...,3]>40);x[...,:3]=np.clip(x[...,:3]+(g*30)[...,None],0,255).astype(np.uint8)
        if (x!=o).any():B.setimg(i,x);n+=1
    return n,kc
TWO=dict(NYM=('soil_in','soil_out'),BAL=('01_soil','00_turf'))   # 正常、偏暗
def evenground(B,c):
    """草皮色彩圖（_lym）拿掉畫進去的燈光光池：用日間版的紋路乘上夜間色比"""
    U=J.U;r=lambda a,b:np.asarray(a,float)*.96/(np.asarray(b,float)*1.18);kg=r(U.KOSHIEN_MACRO_RGB_NIGHT,U.KOSHIEN_MACRO_RGB);kd=r(U.HIROSHIMA_MACRO_RGB_NIGHT,U.HIROSHIMA_MACRO_RGB)
    D=J.Body(open(f'{H}/輸出/D{ST[c][0]}.CHK','rb').read());f=lambda X:{m['mesh']['name'][m['mesh']['name'].find('_p01_'):]:struct.unpack_from('<H',X.hdr,m['off']+18)[0] for m in X.M['mats'] if m['mesh'] and m['mesh']['stride']==68 and '_p01_' in m['mesh']['name']}
    a,b=f(B),f(D);done={};o=[]
    if c in TWO:   # 草與土各一張、日間其中一張偏暗：兩張都用正常那張
        k=[n for n in b if TWO[c][0] in n][0]
        for n in b:
            if TWO[c][1] in n:b[n]=b[k]
    for n,i in a.items():
        if n not in b or i in done or i not in B.T or '_lym' not in B.T[i]['name'] or '_lym' not in D.T[b[n]]['name']:continue
        x,y=B.img(i),D.img(b[n]).astype(float);done[i]=1
        if x.shape!=y.shape:o.append('尺寸不同 '+n);continue
        g=(y[...,1]>y[...,0]*1.02)[...,None];z=np.where(g,y[...,:3]*kg,y[...,:3]*kd);w=y[...,:3].max(2)>12
        q=(x[...,:3].astype(float).sum(2)[w]/np.maximum(z.sum(2)[w],1));o.append((n[-14:],x.shape[0],'光池',np.percentile(q,[2,50,98]).round(2).tolist()));B.setimg(i,np.dstack([z.clip(0,255),x[...,3]]).astype(np.uint8))
    return o
def run(c,qa=True):
    s=ST[c][0];b=open(f'{Z}/燈備/N{s}.CHK','rb').read();B=J.Body(b);LP=np.load(f'{H}/輸出/燈_{s}.npy')[:,0];b6,v6,b4,v4=palette();o=np.argsort(v6);b6,v6=b6[o],v6[o]
    if len(LP)<4:LP=np.array([[sx*55,40,z] for sx in(-1,1) for z in(10,-45,-110)],float)
    tid={}
    for i,t in B.T.items():
        for k in KS:
            if t['name'].endswith(k+'.tsr') and not(k.startswith('ls') and 'alpha' in t['name']) or ('alpha' in k and k in t['name']):tid[i]=k
    for i in tid:
        if B.tdict(i)['fmt']==73:fill(B,i,lambda n:b6[np.clip(np.searchsorted(v6,LO+(HI-LO)*(np.arange(n)+.5)/n),0,len(b6)-1)])
        else:k=np.abs(v4-130).argmin();fill(B,i,lambda n:np.repeat(b4[k][None],n,0))
    for i,t in B.T.items():
        if 'lm_ground_ngt' in t['name']:fill(B,i,lambda n:np.repeat(flat6(GND*GK.get(c,1.))[None],n,0))
        if 'ls_ground_ngt' in t['name']:k=np.abs(v4-20).argmin();fill(B,i,lambda n:np.repeat(b4[k][None],n,0))
    eg=evenground(B,c);dk=dark(B,c);old={};N_=0;st=[]
    for m in B.M['mats']:
        e=m['mesh']
        if not e or e['stride'] not in(60,64,68):continue
        q=[B.T[i]['name'] for i in B.ids(m) if B.tdict(i)['fmt']==73]
        if not q or 'dummy' not in q[0] or any(w in q[0] for w in('ground','bench','stairs')):continue
        so='soto' in q[0];v=vb(B,e)[3].copy();p=v[:,:12].copy().view('<f4').astype(float);n=v[:,12:24].copy().view('<f4').astype(float)
        if p[:,1].max()<-100:continue
        if np.abs(p).max()>900 and False:p/=10
        L=light(p,n,LP,so);u=np.stack([np.clip((L-LO)/(HI-LO),.004,.996),np.full(len(L),.5)],1).astype('<f2');v[:,28:32]=u.view('u1').reshape(-1,4)
        g=bytearray(B.gpu[e['slot_idx']]);x=v.tobytes();g[:len(x)]=x;B.gpu[e['slot_idx']]=bytes(g);N_+=1;st.append((len(p),L.mean()))
    o=B.done();assert len(o)==len(b);open(f'{Z}/燈/N{s}.CHK','wb').write(o);a=np.array(st);print(c,'網格',N_,'燈圖',len(tid),'草皮',eg,'去黑',dk,'平均受光',round(float((a[:,0]*a[:,1]).sum()/a[:,0].sum())),flush=True)
if __name__=='__main__':
    for c in _c:
        run(c)
        if c in TWO:   # 日間版偏暗的那張也換掉
            n=ST[c][0];b=open(f'{H}/輸出/D{n}.CHK','rb').read();B=J.Body(b);g={m['mesh']['name']:struct.unpack_from('<H',B.hdr,m['off']+18)[0] for m in B.M['mats'] if m['mesh'] and m['mesh']['stride']==68 and '_p01_' in m['mesh']['name']}
            p,q=[[i for k,i in g.items() if w in k][0] for w in TWO[c]];assert p!=q;B.setimg(q,B.img(p));o=B.done();assert len(o)==len(b);os.makedirs(Z+'/日',exist_ok=True);open(f'{Z}/日/D{n}.CHK','wb').write(o);print(c,'日間草皮已修')
        if c=='KC':   # 日間版的黑板一起改
            b=open(f'{H}/輸出/DRADISH.CHK','rb').read();B=J.Body(b);k=dark(B,c,False);o=B.done();assert len(o)==len(b);os.makedirs(Z+'/日',exist_ok=True);open(Z+'/日/DRADISH.CHK','wb').write(o);print('KC 日間',k)
