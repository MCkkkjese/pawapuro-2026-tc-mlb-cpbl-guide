import sys;from eng import *;from dec import *;from live import *;import pickle,json,re;from obox import B
flat_=lambda a:(a[4:60,40:470,3]>200).mean()>.7
L=Live();N={i:(a,b) for i,a,b in json.load(open('nick.json'))};O=[];V=pickle.load(open('uni.pkl','rb'))
rs=[int(x) for x in sys.argv[2:]]
for n in rs:
    r=next(r for r in V if r[0]==f'CSNA{n:03}.CHK');a=decode(L.read(r[0]),r);b=a.copy();x=B[r[9]]
    x=[min(t[2] for t in x),7,max(t[4] for t in x),54] if x else [60,8,450,54]
    replace(b,x,N[n][1],pad=6,font_='黑',pol='亮',h=36,w=5 if flat_(a) else None,maxw=max(x[2]-x[0],min(440,x[2]-x[0]+80)))
    O.append(np.hstack([flat(a),flat(b)]))
Image.fromarray(np.vstack(O)).save(f'/Volumes/威中Mac/實況野球2026/工作區/{sys.argv[1]}.png')
