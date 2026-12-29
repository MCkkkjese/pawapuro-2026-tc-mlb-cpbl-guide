import sys,glob,os,random;from obox import V;from PIL import Image;import numpy as np;from dec import *;from live import Live
L=Live();random.seed(int(sys.argv[2]) if len(sys.argv)>2 else 1)
b=[m for m in V if V[m][0].startswith(sys.argv[1]) and os.path.exists(f'new/{m}.npy')];W=Image.new('RGB',(1560,1200),(90,0,90))
n_=0
for m in random.sample(b,min(len(b),72)):
    n=n_;n_+=1;a=np.vstack([flat(decode(L.read(V[m][0]),V[m])),flat(np.load(f'new/{m}.npy'))])[:, :620];i=Image.fromarray(a);i.thumbnail((255,190));W.paste(i,(n%6*260,n//6*108))
W.save('cmp/w.png')
