"""python 燈修.py CODE…  夜間燈光重做：整根燈柱被當成一塊燈板的切開、光暈縮小、燈面畫成一顆顆燈泡（照甲子園）。讀 輸出/N*.CHK → $Z/燈/"""
import sys,os,struct,re,numpy as np,cv2
Z=os.path.dirname(os.path.abspath(__file__));H='/Volumes/威中Mac/實況野球2026/TheShow球場';_a=sys.argv[1:];sys.argv=['x'];os.chdir(H);sys.path[:0]=[H,H+'/../球場工具v2',H+'/../libs',H+'/../球場預覽']
from 清場調光 import ST,M,J,vb
def tex(S):
    """左半光暈四分之一；右半燈泡格"""
    a=M.glowtex(S).astype(float);h=S//2;a[:h,:h,3]=a[:h,:h,3]*.55
    y,x=np.mgrid[0:S,0:S-h];ny,nx=(5,5) if S<256 else (8,8);gy,gx=S/ny,(S-h)/nx;d=np.hypot(((y+.5)%gy-gy/2)/(gy/2),((x+.5)%gx-gx/2)/(gx/2))
    b=np.clip(1.25-d*1.05,0,1);a[:,h:,:3]=np.array([255,252,242.])*(.42+.58*b[...,None]);a[:,h:,3]=255*np.clip(.62+.6*b,0,1);a[:3,h:,3]=a[-3:,h:,3]=0;a[:,h:h+2,3]=a[:,-2:,3]=0
    return a.clip(0,255).astype(np.uint8)
def split(LP):
    o=[]
    for c,r,u in LP:
        c,r,u=map(np.array,(c,r,u));h=np.linalg.norm(u);w=np.linalg.norm(r)
        if h<=3.6:o.append((c,r,u));continue
        top=c[1]+h;L=min(2*h,12. if h>8 else 2*h);w=max(w,1.6)
        n=max(1,int(round(L/4.2)));s=L/n
        for i in range(n):o.append((np.array([c[0],top-.8-s*(i+.5),c[2]]),r/max(np.linalg.norm(r),1e-6)*w,np.array([0,s/2*.88,0])))
    return o
def quads(LP,back):
    Q=[];U=np.array([0,1.,0])
    for c,r,u in LP:
        if (c[2]>0)!=back:continue
        w,h=np.linalg.norm(r),np.linalg.norm(u);d=r/w;ex=min(3.5+h*.6,5.5);ey=min(3.5+h*.6,5.5)
        q=lambda a,b,X0,X1:[[*(c+d*a*x+U*b*y),X0[0]+(X1[0]-X0[0])*s,X0[1]+(X1[1]-X0[1])*t] for x,y,s,t in((0,0,1,1),(1,0,0,1),(1,1,0,0),(0,1,1,0))]
        for sx in(-1,1):
            for sy in(-1,1):Q.append(q(sx*(w+ex),sy*(h+ey),(.004,.004),(.496,.496)))
        W_,H_=w*1.04+.2,h*1.08+.15;Q.append([[*(c+d*W_*x+U*H_*y),.75+.245*x,.5+.49*y] for x,y in((-1,-1),(1,-1),(1,1),(-1,1))])
    return Q
def run(c):
    s=ST[c][0];b=open(f'輸出/N{s}.CHK','rb').read();B=J.Body(b);LP=np.load(f'輸出/燈_{s}.npy');new=split(LP);done=0;ti=set();use=[]
    for back in(0,1):
        n=sum((q[0][2]>0)==back for q in LP)*20
        if not n:continue
        ms=[m for m in B.M['mats'] if m['mesh'] and m['mesh']['stride']==16 and m['nsub']==1 and m['mesh']['v_cnt']==n and vb(B,m['mesh'])[3][:,:12].copy().view('<f4')[:,1].max()>-50]
        if not ms:ms=[m for m in B.mats('halation') if m['mesh']['stride']==16 and m['mesh']['v_cnt']==n//20*16 and vb(B,m['mesh'])[3][:,:12].copy().view('<f4')[:,1].max()>-50]   # 芬威：光暈與燈面分兩個網格
        cen=[q[0] for q in LP if (q[0][2]>0)==back]
        ms=[m for m in ms if np.abs(vb(B,m['mesh'])[3][:4,:12].copy().view('<f4')-np.array(cen[0])).max()<80]
        if len(ms)!=1:print(c,'back',back,'找到網格',[m['mesh']['name'][-30:] for m in ms],n);continue
        m=ms[0];Q=np.array(quads(new,back),float);v=np.zeros((len(Q)*4,16),np.uint8);v[:,:12]=Q[...,:3].reshape(-1,3).astype('<f4').view(np.uint8).reshape(-1,12);v[:,12:]=Q[...,3:].reshape(-1,2).astype('<f2').view(np.uint8).reshape(-1,4)
        k=np.arange(len(Q))[:,None]*4;t=np.concatenate([k+[0,1,2],k+[0,2,3]]);t=np.concatenate([t,t[:,::-1]]);p=Q[...,:3].reshape(-1,3);B.mesh(m['mesh'],v.tobytes(),t,p.min(0)-.1,p.max(0)+.1);use.append(m);done+=1
    if c=='BOS':
        for m in B.mats('light_shade'):M.hide(B,m)
    ids={B.ids(m)[0] for m in use}
    if any(B.tdict(i)['fmt']!=75 for i in ids):   # 芬威：原燈光貼圖不是 BC7，改用沒人用到的 BC7 圖
        vis=set()
        for m in B.M['mats']:
            e=m['mesh']
            if e and struct.unpack_from('<f',B.hdr,e['chunk_pos']+0x28)[0]>-490:vis|=set(B.ids(m))
        no=("dmy","tamp","mound","dirt","mark","foot","spike","groundcol");f=[i for i,t in B.T.items() if i not in vis and not any(w in t['name'].lower() for w in no) and B.tdict(i)['fmt']==75 and B.tdict(i)['w']==B.tdict(i)['h']];f.sort(key=lambda i:abs(B.tdict(i)['w']-512));n_=f[0]
        for m in use:struct.pack_into('<H',B.hdr,m['off']+12,n_)
        ids={n_}
    ti=ids
    for i in ti:B.setimg(i,tex(B.tdict(i)['w']))
    o=B.done();os.makedirs(Z+'/燈',exist_ok=True);open(f'{Z}/燈/N{s}.CHK','wb').write(o);print(c,'燈板',len(LP),'→',len(new),'網格',done,'貼圖',[(i,B.tdict(i)['w']) for i in ti],'大小差',len(o)-len(b),flush=True)
if __name__=='__main__':
    for c in _a:run(c)
