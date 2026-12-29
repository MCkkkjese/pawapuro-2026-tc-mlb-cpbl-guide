"""芬威：白線縮到標竿為止（內野看台收起來後，多出來的線才不會露出）；重建 BOS 後跑"""
import re,struct,numpy as np;from 注入 import Body
exec(re.search(r'^def stretch.*?(?=^def )',open('造球場.py').read(),re.S|re.M)[0])
W=np.load('輸出/牆_KOBE.npy')
for d in 'DN':
    p=f'輸出/{d}KOBE.CHK';r=open(p,'rb').read();B=Body(r)
    for m in B.M['mats']:
        if m['mesh'] and '_p01_' in m['mesh']['name'] and 'line' in m['mesh']['name'].split('__')[-1]:stretch(B,r,m,None,W)
    b=B.done();assert len(b)==len(r);open(p,'wb').write(b)
