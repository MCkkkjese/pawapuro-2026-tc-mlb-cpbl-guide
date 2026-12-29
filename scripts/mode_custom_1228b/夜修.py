"""python 夜修.py CODE…  接在 燈修→天空開 之後（改 $Z/燈/N*.CHK）：1 看台、牆面貼圖換回日間版原色 （夜空靠 SCN 檔的時鐘 20:00–22:00）"""
import sys,os;src=open(os.path.dirname(os.path.abspath(__file__))+'/燈修.py').read().split("if __name__")[0];exec(src.replace("os.path.dirname(os.path.abspath(__file__))","'/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b'"))
import 清場調光 as Q
TOP,HOR=np.array([5,8,20.]),np.array([20,27,52.])
def run2(c):
    s=ST[c][0];f=f'{Z}/燈/N{s}.CHK';b=open(f,'rb').read();N=J.Body(b);day=f'輸出/D{s}.CHK'
    D=J.Body(open(day,'rb').read());dn={};dome=Q.domeof(J.Body(open(f'輸出/N{s}.CHK','rb').read()))[0];done={}
    for m in D.M['mats']:
        e=m['mesh']
        if e and e['stride'] in(60,64,68):dn.setdefault((e['v_cnt'],e['i_cnt'],e['stride']),[]).append(m)
    cp=sc=0
    for m in N.M['mats']:
        e=m['mesh']
        if not e or e['stride'] not in(60,64,68) or m['off']==dome['off'] or '_p01_' in e['name']:continue
        if vb(N,e)[3][:,4:8].copy().view('<f4').max()<-50:continue
        i=N.ids(m)[0];t=N.tdict(i)
        if i in done or t['fmt']!=75:continue
        a=N.img(i);best=None
        for q in dn.get((e['v_cnt'],e['i_cnt'],e['stride']),[]):
            j=D.ids(q)[0];u=D.tdict(j)
            if u['fmt']!=75 or (u['w'],u['h'])!=(t['w'],t['h']) or u['blob']!=t['blob']:continue
            x=D.img(j);k=(x[...,:3].astype(int).sum(2)>60)&(x[...,3]>100)
            if k.mean()<.01:continue
            r=(a[...,:3].astype(float).sum(2)[k]+1)/(x[...,:3].astype(float).sum(2)[k]+1);v=float(np.median(r));sp=float(np.percentile(np.abs(r-v),60))
            if .9<v<2.3 and sp<.45 and (best is None or sp<best[0]):best=(sp,v,j,u)
        if best and best[1]>1.2:N.gpu[t['slot']]=D.gpu[best[3]['slot']];cp+=1
        elif best is None:
            y=a.astype(float);y[...,:3]/=1.45;N.setimg(i,y.clip(0,255).astype(np.uint8));sc+=1
        done[i]=1
    lm=[]
    o=N.done();open(f,'wb').write(o);print(c,'換回日間貼圖',cp,'等比調暗',sc,'天幕網格',len(lm),'大小差',len(o)-len(b),flush=True)
if __name__=='__main__':
    for c in _a:run2(c)
