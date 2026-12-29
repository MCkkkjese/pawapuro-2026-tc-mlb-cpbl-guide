# 做演出.py [球場…]：把演出檔裡「相對休息室」的表換算到各大聯盟球場 → 演出/<字首><檔名>
import sys,json,os,pickle,struct;Z='/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b';cs=sys.argv[1:]
os.chdir(Z);import numpy as np
exec(open('base.py').read());_r=rd0
def rd0(e):return open('原演出/DIGAMEOP.CHK','rb').read() if e=='DIGAMEOP.CHK' else _r([x for x in E if x[0]==e][0])
TB=[(q,g) for q,g in pickle.load(open('cz/類2.pkl','rb'))]
G0=np.array([24.2,2.5]);t=np.radians(228);fg=np.array([np.sin(t),np.cos(t)]);ug=np.array([-fg[1],fg[0]])   # 通用球場：出口、朝場內、沿休息室往外野
if ug[1]>0:ug=-ug
USE=[]
A=np.array([struct.unpack_from('<3f',open('ios/Tbak/main.patched.bin.new','rb').read(),0x42FAC78+24*k) for k in range(11)])
for i,(q,g) in enumerate(TB):
    d=q[:11,[0,2]]-A[:,[0,2]];p=q[15];l=(np.array([p[0],p[2]])/10-G0)
    if d.std(0).max()>31 or d[:,0].mean()<-130 or abs(l@ug)>16 or abs(l@fg)>8:continue
    USE.append((i,q,g,p,l@ug,l@fg))
print('採用',[u[0] for u in USE],'略過',[i for i in range(len(TB)) if i not in [u[0] for u in USE]])
FILES=sorted({n for u in USE for n in u[2]});RAW={n:rd0(n) for n in FILES};print(FILES,sum(len(b) for b in RAW.values())>>10,'KB')
T1=[('DIGAMEOP.CHK',o) for o in [0x50b2c]+[0x51b38+448*i for i in range(8)]]
r1=np.frombuffer(RAW['DIGAMEOP.CHK'],'<f4',112,0x50b2c).tobytes();b=RAW['DICHANGE.CHK'];i=-1
while (i:=b.find(r1,i+1))>=0:T1.append(('DICHANGE.CHK',i))
print('起跑表',len(T1))
O={}
for u in USE:
    for nm,os_ in u[2].items():
        for o in os_:O.setdefault(nm,[]).append((o,u[0]))
for nm,o in T1:O.setdefault(nm,[]).append((o,'T1'))
for nm,l in O.items():
    l.sort()
    for a,b in zip(l,l[1:]):
        if b[0]-a[0]<448:print('重疊',nm,hex(a[0]),a[1],hex(b[0]),b[1])
    for o,i in l:
        r=np.frombuffer(RAW[nm],'<f4',112,o).reshape(28,4)
        if not np.isfinite(r).all() or np.abs(r[:,1]).max()>60 or np.abs(r).max()>900 or (np.abs(r[r!=0])<1e-3).any():print('尾列可疑',nm,hex(o),i,r[25:].tolist())
H0='/Volumes/威中Mac/實況野球2026/TheShow球場';os.chdir(H0);sys.path[:0]=['.','../libs','../球場工具v2','../球場預覽','反組譯'];sys.argv=['x']
from 找出入口 import rays,G,H
from 裝球場 import ST
import re as _re
ID=eval(_re.search(r'ID=(dict\(.*?\))',open('../libs/patch_dugout.py').read(),_re.S)[1])
S0=json.load(open(Z+'/cz/起跑.json'));os.makedirs(Z+'/演出',exist_ok=True)
for c in cs or list(ST):
    n=ST[c][0];k='N' if n=='PFONE4' else 'D';g=G(open(f'{H}/輸出/{k}{n}.CHK','rb').read(),None);W=np.concatenate([g.V[~g.cr[g.m]],g.F]).astype(float)
    cc=W.mean(1);W=W[(np.hypot(cc[:,0],cc[:,2])<60)&(W[...,1].max(1)>.15)&(W[...,1].min(1)<2.2)];W=np.concatenate([W,W*np.array([-1,1,1.])])
    J=json.load(open(f'反組譯/位置_{n}.json'));f=np.array(J['1']['f'])+np.array(J['-1']['f'])*(-1,1);f/=np.linalg.norm(f);u=np.array(J['1']['u'])+np.array(J['-1']['u'])*(-1,1);u/=np.linalg.norm(u)
    S=np.array(S0[c]['S']);rot=np.degrees(np.arctan2(*f))%360;P1=np.array(J['1']['spots']);P2=np.array(J['-1']['spots']);P2=P2[:,[0,1,2,3,4]]*(1,1,-1,1,1)
    D=np.hypot(P1[:,None,2]-P2[None,:,2],P1[:,None,3]-P2[None,:,3]);j=D.argmin(1);ok=D.min(1)<.7;IN=P1[ok] if ok.sum()>5 else P1;INy=(P1[ok,4]+P2[j[ok],4])/2 if ok.sum()>5 else P1[:,4]
    def clear(x,z):
        a=np.radians(np.arange(0,360,30));O=np.array([[x,y,z] for y in(.4,.9) for _ in a]);Q=np.array([[np.sin(t),0,np.cos(t)] for y in(.4,.9) for t in a]);return rays(W,O,Q,.7).min()>.69
    out={};mv=[]
    for i,q,gg,p,lu,lf in USE:
        X=S+u*lu+f*lf;y=float(p[1])
        if lf<-.2 and y<0 or y<=-2.5:
            w=np.hypot(IN[:,2]-X[0],IN[:,3]-X[1]).argmin();Y=np.array(IN[w,2:4]);yy=INy[w]*10
        else:
            best=None
            for r in np.arange(0,14,.5):
                for a in np.radians(np.arange(0,360,20 if r else 360)):
                    x,z=X+r*np.array([np.sin(a),np.cos(a)])
                    if (np.array([x,z])-S)@f>-.6 and clear(x,z):best=(x,z);break
                if best:break
            Y=np.array(best) if best else X;yy=y
        m=float(np.hypot(*(Y-X)));mv.append((round(m,1),i));row=struct.pack('<4f',round(Y[0]*10,1),round(yy,1),round(Y[1]*10,1),((p[3]+rot-228+180)%360)-180 if p[3]<0 else (p[3]+rot-228)%360)
        for nm,os_ in gg.items():
            for o in os_:N_={('DIPMS.CHK',0x106fc):26,('DIHR.CHK',0x3ac18):23}.get((nm,o),28);out.setdefault(nm,bytearray(RAW[nm]))[o:o+16*N_]=row*N_
    e=S0[c];row=struct.pack('<4f',round(e['E'][0]*10,1),0,round(e['E'][1]*10,1),e['h'])
    for nm,o in T1:out[nm][o:o+448]=row*28
    pre=chr(48+ID[n])
    for nm,b in out.items():
        assert len(b)==len(RAW[nm]);open(f'{Z}/演出/{pre}{nm}','wb').write(b)
    mv.sort(reverse=True);print(c,n,pre,'朝向 %d'%rot,'共用休息室點',int(ok.sum()),'最大挪動',mv[:4],flush=True)
