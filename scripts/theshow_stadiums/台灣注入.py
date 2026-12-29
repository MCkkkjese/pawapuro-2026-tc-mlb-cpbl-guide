"""python 台灣注入.py 洲際 AZUMA  把台灣球場（台灣球場/球場.py）做成遊戲檔"""
import sys,os,re,time,pickle,numpy as np,cv2;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/../台灣球場']
import 注入 as J
DONOR=dict(AZUMA=dict(turf='01_turfgreen.geo',soil='01_turfred.geo',hide=('02_base_soil','07_standturf','02_bbox','09_mound'),keep_r=0.,merge='09_mound'))
def skyline(g,seg=1024):
    """透明天際線 → 沿輪廓切出的實體面（遊戲外野不處理透明）"""
    im=g['img'].copy();h,w=im.shape[:2];a=im[...,3]>127;top=np.where(a.any(0),a.argmax(0),h);k=w//(seg//2);top=top[:w//k*k].reshape(-1,k).min(1)
    r=np.where(a,np.arange(h)[:,None],-1);r=np.maximum.accumulate(r,0);f=np.where(a.any(0),a.argmax(0),h-1);r=np.where(r<0,f[None],r);im[...,:3]=np.take_along_axis(im[...,:3],r[...,None],0);im[...,3]=255
    P=g['pos'];U=g['uv'];y0,y1=P[...,1].min(),P[...,1].max();v0,v1=U[...,1].min(),U[...,1].max();b=P[...,1]<y0+1e-3;A=np.degrees(np.arctan2(P[b][:,0],-(P[b][:,2]+45)));o=np.argsort(A);R=np.hypot(P[b][:,0],P[b][:,2]+45);R0=np.median(R);u=U[b][:,0];t=np.radians(A)
    s=np.polyfit(np.cos(t*1),u,0) if 0 else None;Q=[];N=[];V=[];i=np.argsort(t);tt,uu=t[i],np.unwrap(u[i]*np.pi)/np.pi;K=np.polyfit(tt,uu,1);res=np.abs(np.polyval(K,tt)-uu).max();assert res<.02,('天際線貼圖座標不是線性',res)
    for j in range(seg):
        t0,t1=-np.pi+2*np.pi*j/seg,-np.pi+2*np.pi*(j+1)/seg;a0,a1=np.polyval(K,t0),np.polyval(K,t1);m=((a0+a1)/2)%1;c=top[min(int(m*len(top)),len(top)-1)]/h
        if c>=.995:continue
        y=y0+(y1-y0)*(v1-max(c,v0))/(v1-v0);x=lambda q:(np.sin(q)*R0,-45-np.cos(q)*R0);p=[(x(t0)[0],y0,x(t0)[1]),(x(t1)[0],y0,x(t1)[1]),(x(t1)[0],y,x(t1)[1]),(x(t0)[0],y,x(t0)[1])];e=[(a0,v1),(a1,v1),(a1,max(c,v0)),(a0,max(c,v0))];n=(-np.sin((t0+t1)/2),0,np.cos((t0+t1)/2))
        for q in((0,1,2),(0,2,3)):Q.append([p[z] for z in q]);V.append([e[z] for z in q]);N.append([n]*3)
    return dict(g,pos=np.array(Q,'f4'),norm=np.array(N,'f4'),uv=np.array(V,float),img=im)
def main(name,stem,cache=None):
    t0=time.time()
    if cache:d=pickle.load(open(cache,'rb'))
    else:
        import 球場;s=球場.make(name);d=dict(g=s.g,tex=s.tex,alpha=s.alpha,glow=s.glow,seats=s.seats,fence=s.fence,names=s.names,fh=s.fh)
    J.FLAT=9.;gs=[]
    for n in d['names']:
        if n.startswith('crowd') or n=='gd':continue
        A=np.concatenate(d['g'][n]).astype(float);im=d['tex'][n].copy();far=n=='pano';glow=n in d['glow'] or n in('lamps','ol') or bool(re.fullmatch(r'sb\d?|b\d',n));A=A[J.area(A[...,:3])>1e-6]
        if n=='pave':A[...,1]-=.6
        g=dict(key=n,names=['foul_pole' if n=='yellow' else 'tw_'+n],pos=A[...,:3].astype('f4'),norm=A[...,3:6].astype('f4'),uv=A[...,6:8],img=im,glow=glow,far=far,gain=.85);al=bool(d['alpha'][n]) and J.cutout(im,g['uv'],g['pos'])>.01
        if not al:im[...,3]=255
        if n=='pano':g=skyline(g);im=g['img'];al=False
        elif al:g['fill']=d['tex'][n+'_conc'][...,:3].reshape(-1,3).mean(0).round() if n+'_conc' in d['tex'] else (90,90,92)
        h,w=im.shape[:2]
        if w/h>=2.4 and np.ptp(g['uv'][...,0],axis=1).max()>.8:
            k=int(2**round(np.log2(w/h)));g['img']=np.concatenate([im]*k);g['uv'][...,1]=np.clip(g['uv'][...,1],.5/h,1-.5/h)/k
        elif w/h>=2.4:k=max(2,int(2**round(np.log2(w/h)/2)));g=J.folded(g,k)
        gs.append(dict(g,src=g['img'],alpha=al))
    m=cv2.resize(d['tex']['map'],(2048,2048),interpolation=cv2.INTER_AREA)[...,:3].astype(int);G=((m[...,1]>m[...,0]*1.04)*255).astype(np.uint8);G=cv2.medianBlur(G,9);n=int(190/.5)+1;g_=cv2.resize(cv2.GaussianBlur(G,(9,9),0),(n,n),interpolation=cv2.INTER_AREA)/255.
    gd=np.concatenate(d['g']['gd'])[...,:3].astype(float);import cv2 as c2;M=np.zeros((n,n),np.uint8)
    for t in gd:c2.fillConvexPoly(M,((t[:,[0,2]]-[-95,-140])/.5).round().astype(int),1)
    M=cv2.dilate(M,np.ones((3,3),np.uint8));grass=J.polys(np.where(M>0,g_,0),-95,-140,.5);dirt=J.polys(np.where(M>0,1-g_,0),-95,-140,.5)
    f=d['fence'];a=np.degrees(np.arctan2(f[:,0],-f[:,1]));o=np.argsort(a);q=np.arange(-45,45.1,1.5);r=np.interp(q,a[o],np.hypot(*f.T)[o]);poly=[(float(R*np.sin(np.radians(b))),float(R*np.cos(np.radians(b))),float(d.get('fh',2.9))) for b,R in zip(q,r)];J.atari(stem,poly,name);np.save(f'{J.OUT}/牆_{stem}.npy',poly)
    import build_cpbl_mod as BM;S=np.array(d['seats'],float);P=S[:,:3];Y=np.arctan2(S[:,3],S[:,4]);Q=J.seatplanes(P,Y);b,k=J.crowd(BM.RepackRdiIndex().read_chk('SPECTTK.CHK')[1],P,Y,Q);open(f'{J.OUT}/SPECT_{stem}.CHK','wb').write(b);print('觀眾',k,'／座位',len(P),'斜面',len(Q),'草皮三角',len(grass),'場地',len(gd))
    occ=np.concatenate([g['pos'] for g in gs if not g['alpha'] and not g['far']])
    def mow(x,z):
        a=lambda ang,w:np.tanh(6*np.sin(np.pi*(x*np.cos(ang)+z*np.sin(ang))/w));return 1+.05*a(np.radians(45),9.)+.05*a(np.radians(-45),9.)
    J.finish(gs,occ,stem,name,(.30,.85,.42),grass,dirt,mow,**DONOR[stem]);print('秒',round(time.time()-t0,1))
if __name__=='__main__':main(*sys.argv[1:4])
