"""Z=… python 掃開頭.py CODE i/n：每段切鏡密集取樣（含開頭），列出人物被擋／鏡頭塞在東西裡的格數比例"""
import sys,os,pickle;c_,part=sys.argv[1:3];Z0='/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b';os.environ.setdefault('Z',Z0+'/cz');H='/Volumes/威中Mac/實況野球2026/TheShow球場';os.chdir(H);sys.path[:0]=[H,H+'/../球場預覽',H+'/../libs'];sys.argv=['x','無']
import numpy as np
from 轉鏡頭 import A,B,JP,U
import scene as SC
from 裝球場 import ST
src=open('真看.py').read();i0=src.index('W,h_=96,54');exec(src[i0:src.index("if __name__")])
i,n=map(int,part.split('/'))
raw=open(f'輸出/D{ST[c_][0]}.CHK','rb').read() if c_ in ST else __import__('rdblib').RdiIndex().read_chk(f'D{c_}.CHK')[1]
S=SC.Scene(raw);R=[]
ks=sorted(B)[i::n]
for k in ks:
    F=B[k]
    if len(F)<30:continue
    js=np.unique(np.linspace(0,len(F)-1,min(26,len(F)//6+2)).astype(int))
    for m in(1,-1):
        b=[]
        for j in js:
            if not U.ok(F[j:j+1])[0]:b.append(0.);continue
            v,o=look(S,F[j],m)
            # 鏡頭貼著東西：畫面中央深度
            b.append(max(v*1.,o))
        b=np.array(b)
        if (b>.35).mean()>.08:R.append((k,m,len(F),round(float((b>.35).mean()),2),''.join('#' if x>.35 else '.' for x in b)))
pickle.dump(R,open(f'{Z0}/cz/sc_{c_}_{i}.pkl','wb'))
for r in sorted(R,key=lambda r:-r[3]):print(*r)
