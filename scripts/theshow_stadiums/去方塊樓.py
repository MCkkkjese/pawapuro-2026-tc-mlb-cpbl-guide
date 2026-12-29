"""python 去方塊樓.py 列|拿 CODE…  看台後面 The Show 附的低畫質方塊樓（遠、獨立、面數少）→ 收起來，露出城市景。直接改 輸出/D、N"""
import sys,os;_a=sys.argv[1:];sys.argv=['x'];sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))];from 清場調光 import *
RULE=dict(BOS=lambda a,b:a[0]>120 and b[1]>24 and b[1]<60 and b[2]<60 and b[2]-a[2]<90,NYY=lambda a,b:b[0]<-110 and b[1]>30 and b[1]<75)
def run(f,c,do):
    r=open(f,'rb').read();B=J.Body(r);J.I.detect_flags(B.M);N=0
    for m in B.M['mats']:
        e=m['mesh']
        if not e or e['stride'] not in(60,64,68) or not re.search('_p0[0-7]_',e['name']) or '_p01_' in e['name']:continue
        k,o,b,v=vb(B,e);p=v[:,:12].copy().view('<f4').astype(float)
        if np.ptp(p[:,0])>700:continue
        t=tris(B,e);t=t[(p[t][...,1]>-50).all(1)]
        if not len(t):continue
        L=E.comps(p[t]);ch=0
        for u in np.unique(L):
            q=p[t[L==u]].reshape(-1,3);a,b_=q.min(0),q.max(0);s=b_-a
            if np.hypot(*((a+b_)/2)[[0,2]])<115 or min(s[0],s[2])<8 or s[1]<4 or not RULE[c](a,b_):continue
            N+=1;print(c,f[-14:],e['name'].split('__')[-1],a.round().tolist(),b_.round().tolist(),'三角',int((L==u).sum()))
            if do:i=np.unique(t[L==u]);p[i]=[p[i[0],0],-500,p[i[0],2]];ch=1
        if ch:v[:,:12]=p.astype('<f4').view(np.uint8).reshape(-1,12);b=bytearray(B.gpu[k]);b[o:o+v.size]=v.tobytes();B.gpu[k]=bytes(b)
    if do and N:b=B.done();assert len(b)==len(r);open(f,'wb').write(b)
if __name__=='__main__':
    for c in _a[1:]:
        for d in('D' if _a[0]=='列' else 'DN'):run(f'{H}/輸出/{d}{ST[c][0]}.CHK',c,_a[0]=='拿')
