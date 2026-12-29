"""休息室定位點、座位表和休息室地板的相對位置（原廠／我們）"""
import sys,re,numpy as np,gds,環境 as E;from 守備鏡頭 import G,H
def info(n,src):
    b=gds.raw(f'GDS{n}.CHK',0) if src=='原廠' else open(f'{H}/輸出/GDS{n}.CHK','rb').read();T=gds.text(b).decode('latin1');a=np.array([float(re.search(r'BENCH_POS_%s (\S+)'%k,T)[1]) for k in 'XZ'])/10
    N,t,q,A=E.table(b);s=np.r_[0,np.cumsum(t)];sl={k:slice(s[i],s[i+1]) for i,k in enumerate(N)};o={}
    for sg,h in((1,'h'),(-1,'v')):
        for k in(f'{h}_bench_pawa',f'bench_{h}_sit',f'bench_{h}_stand',f'benchexits_{h}'):
            m=[x for x in sl if x==k or x.startswith(k)]
            if m:p=A[sl[m[0]]];p=p[p[:,1]>-900];o[k]=p
    return a,o,N
if __name__=='__main__':
    for n in sys.argv[2:]:
        a,o,N=info(n,sys.argv[1]);print('==',n,'定位點',a.round(1).tolist())
        for k,p in o.items():
            if len(p):print('  ',k,len(p),'x',(p[:,0]/10).min().round(1),(p[:,0]/10).max().round(1),'z',(p[:,2]/10).min().round(1),(p[:,2]/10).max().round(1),'y',(p[:,1]/10).min().round(2),(p[:,1]/10).max().round(2),'面向',np.unique(p[:,4].round(0))[:6].tolist())
        k='N' if n=='PFONE4' else 'D';g=G(gds.raw(k+n+'.CHK',0) if sys.argv[1]=='原廠' else open(f'{H}/輸出/{k}{n}.CHK','rb').read());V=np.concatenate([g.V,g.F]).astype(float)
        try:
            for sg,d in E.pits(V).items():r=np.array([a[0]*sg,a[1]])-d['c'];print('   地板',sg,'中心',d['c'].round(1).tolist(),'朝場',d['f'].round(2).tolist(),'半長',round(d['half'],1),'前',round(d['front'],1),'後',round(d['back'],1),'高',round(d['y'],2),'｜定位點 沿牆',round(float(r@d['u']),1),'離前緣',round(float(r@d['f']-d['front']),1))
        except Exception as e:print('   地板',repr(e)[:80])
