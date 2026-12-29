"""python 清斜椅.py CODE… [寫]  舊椅子貼片把相隔很遠的散座連成一條斜帶 → 從 輸出_清場 的 D/N 移除（三角形縮成一點，檔案大小不變）"""
import sys,os;_a=sys.argv[1:];sys.argv=['x'];from 滿座 import *
class KD:
    """離任何座位 1 公尺（高低 1.5）以內＝0，否則 9；0.5 公尺格子"""
    def __init__(s,P):g=np.stack(np.meshgrid(*[np.arange(-2,3)]*3,indexing='ij'),-1).reshape(-1,3);g=g[np.linalg.norm(g,axis=1)<=2.3];q=np.floor(P/.5).astype(int);s.k=np.unique(s.c((q[:,None]+g[None]).reshape(-1,3)))
    def c(s,q):return (q[:,0]+4000)*10**8+(q[:,1]+4000)*10**4+q[:,2]+4000
    def query(s,P):return [np.where(np.isin(s.c(np.floor(P/.5).astype(int)),s.k),0,9)]
def bad(R,p,t):
    d,n=R['d'].astype(float),R['n'];f=np.flatnonzero((np.linalg.norm(d,axis=1)>4)&(n>1));T=p[t];out=np.zeros(len(t),bool);L=np.linalg.norm(T-T[:,[1,2,0]],axis=2).max(1);big=np.flatnonzero(L>1.5)
    for i in f:
        a=W(R['p'][i].astype(float));b=W(R['p'][i].astype(float)+d[i]*(n[i]-1));h_=d[i]*.1524;a=a-h_;b=b+h_;u=b-a;l=np.linalg.norm(u);u/=l;q=T[big]-a;s=q@u;r=np.linalg.norm(q-s[...,None]*u,axis=2);e=T[big][:,[1,2,0]]-T[big];el=np.linalg.norm(e,axis=2);j=el.argmax(1);k=np.arange(len(big));pa=np.abs((e[k,j]@u)/el[k,j])
        out[big[(r.max(1)<1.6)&(s.min(1)>-1.6)&(s.max(1)<l+1.6)&(pa>np.cos(np.radians(12)))&(el.max(1)>min(3,.6*l))]]=1
    c=np.flatnonzero(out)
    if len(c):   # 沿最長邊取 9 點，四成以上離任何真座位超過 1 公尺才算
        q=T[c];e=q[:,[1,2,0]]-q;j=np.linalg.norm(e,axis=2).argmax(1);k=np.arange(len(c));s=q[k,j][:,None]+e[k,j][:,None]*np.linspace(.05,.95,9)[None,:,None];s[...,1]=q[...,1].min(1)[:,None];out[c]=(TR.query(s.reshape(-1,3)*[1,.6,1])[0].reshape(-1,9)>1.).mean(1)>=.4
    return out
if __name__=='__main__':
    wr='寫' in _a
    for c in [x for x in _a if x!='寫']:
        R=座椅.rows(c);r=rows(c);far=r['far'][r['k']];TR=KD(r['P'][~far]*[1,.6,1])
        for d in 'DN':
            f=SRC+d+ST[c][0]+'.CHK';B=J.Body(open(f,'rb').read());I.detect_flags(B.M);o=[];seen=set()
            for m in B.M['mats']:
                e=m['mesh']
                if not e or e['stride'] not in(60,64,68) or e['slot_idx'] in seen or not vis(e,v:=vb(B,e)):continue
                seen.add(e['slot_idx']);p=v[:,:12].copy().view('<f4').astype(float)
                if np.ptp(p[:,0])>700:continue
                of=e['i_off']-e['gpu_off'];x=np.frombuffer(B.gpu[e['slot_idx']],'<u2',e['i_cnt'],of).copy();ti=np.flatnonzero((x[:-2]!=x[1:-1])&(x[1:-1]!=x[2:])&(x[:-2]!=x[2:]));t=np.stack([x[ti],x[ti+1],x[ti+2]],1).astype(int);k=bad(R,p,t)
                if k.sum()<40 or np.ptp(p[t[k]].reshape(-1,3),axis=0).max()<20 or m['flags']&I.FL['abit']==0 and e['stride']!=60 or not re.search('_p0[67]_',e['name']):k[:]=0
                if k.any():
                    vv=np.unique(t[k]);sh=np.isin(t[~k],vv).any();o.append((e['name'].split('__')[-1][-22:],int(k.sum()),'共用' if sh else '',np.ptp(p[t[k]].reshape(-1,3),axis=0).round(0).tolist()))
                    if wr:
                        b=bytearray(B.gpu[e['slot_idx']])
                        vo=e['v_off']-e['gpu_off'];g=~np.isin(np.arange(len(p)),np.unique(t[~k]))&np.isin(np.arange(len(p)),vv)
                        for z in t[k]:
                            for w_ in z:
                                if g[w_]:b[vo+w_*e['stride']:vo+w_*e['stride']+12]=b[vo+z[0]*e['stride']:vo+z[0]*e['stride']+12]
                        B.gpu[e['slot_idx']]=bytes(b)
            print(c,d,o,flush=True)
            if wr and o:
                raw=open(f,'rb').read();b=B.done();J.check(b,raw);assert len(b)==len(raw);open(f,'wb').write(b)
# 檢查用：python - → 沒有殘留時 bad() 全為 0
