import sys,time;sys.path.insert(0,'.');from 場景26 import *;from PIL import Image
t=time.time();s=Show(sys.argv[1]);print('讀',round(time.time()-t,1),'範圍',len(s.V))
C=[((0,2.2,6.5),(0,4,-100),50),((0,22,34),(0,2,-60),62),((0,9,-105),(0,8,20),62),((-28,3,-16),(60,12,-80),60),((28,3,-16),(-60,12,-60),60),((0,120,-190),(0,0,-35),52)]
im=Image.new('RGB',(1920,1620));[im.paste(Image.fromarray(s.render(*c)),(k%2*960,k//2*540)) for k,c in enumerate(C)];im.save(sys.argv[2],quality=90);print('共',round(time.time()-t,1))
