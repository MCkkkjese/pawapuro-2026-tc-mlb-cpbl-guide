from live import *;from dec import *;import pickle;from PIL import Image
R=[r for r in pickle.load(open('tex.pkl','rb')) if len(r)>2];L=Live();O=[]
for f in(0,17,255,2,6,36,69,66):
    s=[r for r in R if r[4]==f and r[2]>=64][:400];s=s[::max(1,len(s)//8)][:8];row=Image.new('RGB',(1600,200),(90,0,90))
    for i,r in enumerate(s):
        im=Image.fromarray(flat(decode(L.read(r[0]),r)));im.thumbnail((195,195));row.paste(im,(i*200,0))
    O.append(row)
W=Image.new('RGB',(1600,200*len(O)));[W.paste(x,(0,i*200)) for i,x in enumerate(O)];W.save('/Volumes/威中Mac/實況野球2026/工作區/fmt.png')
