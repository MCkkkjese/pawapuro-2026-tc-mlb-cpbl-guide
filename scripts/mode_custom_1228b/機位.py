"""python 機位.py CODE…  主程式 0x42d9b8c＋編號×0x170：每座球場 23 個轉播機位（0.1m）。被我們看台擋住的才移 → cz/pos_CODE.json"""
import sys,os,re,json,struct,time;Z0='/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b';H='/Volumes/威中Mac/實況野球2026/TheShow球場';_a=sys.argv[1:];os.chdir(H);sys.path[:0]=[H,H+'/../球場預覽',H+'/../libs']
import numpy as np,scene as SC
ST=eval(re.search(r'^ST=(dict\(.*?\))\n',open('裝球場.py').read(),re.M)[1]);from patch_dugout import ID
M=open(Z0+'/mac_new2.bin','rb').read(0x4300000);HOME,MND=np.array([0,1.,0]),np.array([0,1.,-18.4])
def run(c):
    s=ST[c][0];S=SC.Scene(open(f'輸出/D{s}.CHK','rb').read(),open(f'{Z0}/小販/SPECT_{s}.CHK','rb').read());S.cu=[False]*len(S.cu);t=time.time()
    P=np.frombuffer(M,'<f4',92,0x42d9b8c+ID[s]*0x170).reshape(23,4)[:,:3].astype(float)/10;N=P.copy();log=[]
    def bad(p,wide=True):
        w=0
        for g,q in((HOME,1.),(MND,.6)):
            D=np.linalg.norm(g-p)
            if D<3:continue
            f=float(np.degrees(2*np.arctan(1.5/D)));_,_,i,z=S.render(p,g,f,W=24,H=14,ss=1,raw=True);w=max(w,q*float(((i>=0)&(z<D-2.6))[:8].mean()))
        if wide:_,_,i,z=S.render(p,HOME,26.,W=40,H=23,ss=1,raw=True);w=max(w,1.5*float(((i>=0)&(z<3.5))[:11].mean()))
        return w
    def over(p):   # 低機位：腳下必須是場地、周圍 1.2 公尺沒有東西
        o=0
        _,_,i,z=S.render(p,p+[0,-1,.02],70.,W=16,H=16,ss=1,raw=True);o=max(o,float(((i>=0)&(z<p[1]-.35)).mean()))
        for a in range(0,360,60):
            d=np.array([np.sin(np.radians(a)),0,np.cos(np.radians(a))]);_,_,i,z=S.render(p,p+d,62.,W=20,H=12,ss=1,raw=True);o=max(o,float(((i>=0)&(z<1.1)&(np.arange(12)[:,None]<7)).mean()))
        return o
    for e in range(23):
        p=P[e]
        if not np.isfinite(p).all() or np.hypot(p[0],p[2])<8 or np.abs(p).max()>200:continue
        low=p[1]<2;b0=max(bad(p),over(p)) if low else bad(p)
        if b0<=(.02 if low else .05):continue
        best=(1e9,p,b0);dr=p*[1,0,1]
        for k in((1,.96,.92,.88,.84,.8,.76,.72,.68,.64,.6,.55,.5,.45,.4) if low else (1,.96,.92,.88,.84,.8,.76,.72,.68,.64,.6,.55,.5,.45)):
            for y in((0,.3,.6) if low else (0,.4,.8,1.3,2,3,4.5,6.5)):
                q=dr*k+[0,p[1]+y,0];cost=(1-k)*1.6+y*.09
                if cost>=best[0]-1e-9 and best[2]<=.05:continue
                b=max(bad(q),over(q)) if low else bad(q)
                if b<=.05:
                    if cost<best[0] or best[2]>.05:best=(cost,q,b)
                elif best[2]>.05 and b+cost*.1<best[2]:best=(cost,q,b)
        N[e]=best[1];log.append((e,p.round(1).tolist(),best[1].round(1).tolist(),round(b0,2),round(best[2],2)))
    json.dump(dict(id=ID[s],pos=(N*10).round(1).tolist(),log=log),open(f'{Z0}/cz/pos_{c}.json','w'));print(c,'移動',len(log),'仍不乾淨',[l for l in log if l[4]>.05],round(time.time()-t),'秒',flush=True);return log
if __name__=='__main__':
    for c in _a:
        L=run(c)
        if len(_a)==1:[print(' ',*l) for l in L]
