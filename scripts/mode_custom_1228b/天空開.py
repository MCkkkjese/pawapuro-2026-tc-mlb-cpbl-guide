"""python 天空開.py CODE…  夜間：環景只留城市天際線以下，上面剪掉露出原廠天空。讀 $Z/燈/N*.CHK（沒有就讀 輸出/）→ 寫回 $Z/燈/"""
import sys,os;Z='/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b';H='/Volumes/威中Mac/實況野球2026/TheShow球場';_a=sys.argv[1:];sys.argv=['x'];os.chdir(H);sys.path[:0]=[H,H+'/../球場工具v2',H+'/../libs',H+'/../球場預覽']
import struct,numpy as np,cv2;import 清場調光 as Q;from 清場調光 import ST,J,E,vb,tris;HS=E.HS
def run(c):
    s=ST[c][0];src=f'{Z}/燈/N{s}.CHK' if os.path.exists(f'{Z}/燈/N{s}.CHK') else f'輸出/N{s}.CHK'
    BD=J.Body(open(f'輸出/D{s}.CHK','rb').read()) if os.path.exists(f'輸出/D{s}.CHK') else None
    B=J.Body(open(src,'rb').read());m,p,v=Q.domeof(B);e=m['mesh'];im=B.img(B.ids(m)[0]).copy();day=(BD.img(BD.ids(Q.domeof(BD)[0])[0]) if BD else im)
    for o_ in range(12,v.shape[1]-3,4):
        t=v[:,o_:o_+4].copy().view('<f2').astype(float)
        if np.isfinite(t).all() and t.min()>=0 and .9<t[:,1].max()<=1.01 and np.ptp(t[:,0])>.9:break
    else:raise SystemExit('找不到 uv')
    S=im.shape[0];T=tris(B,e);P=p.astype(float)
    # 球心與半徑：最小平方
    A=np.c_[2*P,np.ones(len(P))];x=np.linalg.lstsq(A,(P**2).sum(1),rcond=None)[0];C=x[:3];R=np.sqrt(x[3]+C@C);assert np.abs(np.linalg.norm(P-C,axis=1)-R).max()<2,(C,R)
    el=np.degrees(np.arcsin(np.clip((P[:,1]-C[1])/R,-1,1)));az=np.degrees(np.arctan2(P[:,0]-C[0],-(P[:,2]-C[2])))%360
    row=t[:,1]*S;k=(row<4*HS)&(el>-14)&(el<88);g=(row//HS).astype(int);r=row-g*HS;w=k&(r>2)&(r<HS-3);a_,b_=np.polyfit(r[w],el[w],1);emax=b_;err=np.abs(np.polyval((a_,b_),r[w])-el[w]).max()
    sk=np.zeros((4,S),int)
    for q in range(4):
        d=day[q*HS:(q+1)*HS,:,:3].astype(int);mx=d.max(2);dark=(mx<128)|((d[...,0]>d[...,2]+12)&(mx<200));f=np.where(dark.any(0),dark.argmax(0),HS-1);sk[q]=cv2.medianBlur(f.astype('f4').reshape(1,-1),3).ravel().astype(int)
    n=4;Vt=[];Tt=[];tpl=v[0].copy();uvat=o_;el_of=lambda rr:a_*rr+b_
    lowrow=HS-3
    def vert(q,col,rr):
        an=np.radians((q+col/S)*90);ee=np.radians(el_of(rr));y=tpl.copy();y[:12]=np.array([C[0]+R*np.sin(an)*np.cos(ee),C[1]+R*np.sin(ee),C[2]-R*np.cos(an)*np.cos(ee)],'<f4').view(np.uint8);y[uvat:uvat+4]=np.array([np.clip(col/S,.3/S,1-.3/S),(q*HS+rr)/S],'<f2').view(np.uint8);Vt.append(y);return len(Vt)-1
    # 方位對應：檢查第 q 列的方位＝(q+u)*90
    j=np.flatnonzero(w)[::37];chk=np.abs(((g[j]+t[j,0])*90-az[j]+180)%360-180).max()
    for q in range(4):
        prev=None;cols=list(range(0,S+1,n))
        for i in range(len(cols)-1):
            c0,c1=cols[i],cols[i+1];top=max(0,int(np.median(sk[q,c0:c1]))-0);a0=vert(q,c0,top);a1=vert(q,c1,top);a2=vert(q,c1,lowrow);a3=vert(q,c0,lowrow)
            Tt+=[(a0,a1,a2),(a0,a2,a3)]
    # 地平線以下整圈沿用原本的三角形
    keep=[u for u in T if el[u].max()<=el_of(lowrow)+.6];off=len(Vt);Vt=np.concatenate([np.array(Vt),v]);Tt=np.concatenate([np.array(Tt),np.array(keep).reshape(-1,3)+off]);
    # 朝向與原本一致（從裡面看得到）
    pp=Vt[:,:12].copy().view('<f4').astype(float);fn=lambda T_:np.einsum('ij,ij->i',np.cross(pp[T_[:,1]]-pp[T_[:,0]],pp[T_[:,2]]-pp[T_[:,0]]),C-pp[T_[:,0]])
    ref=np.sign(np.median(fn(T+off)));z=np.sign(fn(Tt))!=ref;Tt[z]=Tt[z][:,::-1]
    assert len(Vt)<65000;B.mesh(e,Vt.tobytes(),Tt,pp.min(0)-.1,pp.max(0)+.1)
    # 夜圖：霧帶（日圖不暗的地方）改成深藍，避免邊緣亮線
    for q in range(4):
        yy=np.arange(HS)[:,None];m_=yy<=sk[q][None]+1;im[q*HS:(q+1)*HS][m_]=[14,16,24,255]
    B.setimg(B.ids(m)[0],im)
    o=B.done();open(f'{Z}/燈/N{s}.CHK','wb').write(o);print(c,'半徑',round(R),'仰角誤差',round(err,2),'方位誤差',round(chk,2),'天際線仰角',round(el_of(np.median(sk)),1),round(el_of(sk.min()),1),'頂點',len(Vt),flush=True)
if __name__=='__main__':
    for c in _a:run(c)
