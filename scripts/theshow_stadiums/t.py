from romfs import read;from tex26 import *
from PIL import Image
Z='/Volumes/威中Mac/實況野球2026/工作區/'
t=read('NSW/STADIUMS/BOS/TEXTURES_COLOR.TEX');E=entries(t);bad=[e['name'] for e in E if len(raw(t,e))!=e['size']];print(len(E),'bad',len(bad),bad[:5])
S=[e for e in E if e['fmt'] in(7,13) and 'rough' not in e['name'] and 'metal' not in e['name'] and e['w']>=256][:48]
W=Image.new('RGB',(1600,1200))
for k,e in enumerate(S):W.paste(Image.fromarray(image(t,e)[...,:3]).resize((198,198)),(k%8*200,k//8*200))
W.save(Z+'t1.jpg')
g=read('NSW/STADIUMS/BOS/GRASSPATTERNORTHO.TEX');e=entries(g)[0];print(len(raw(g,e)))
W=Image.new('RGB',(1500,500))
for k,(bs,d) in enumerate(((16,td.decode_bc7),(16,td.decode_bc3),(16,td.decode_bc5))):W.paste(Image.fromarray(image(g,e,(bs,d))[...,:3]).resize((500,500)),(k*500,0))
W.save(Z+'t2.jpg')
