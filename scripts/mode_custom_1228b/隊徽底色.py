"""python 隊徽底色.py <cdvdroot> [apply]：隊徽與底色太接近的大聯盟球隊，換成看得清楚的底色"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from 圖檔 import *
from PIL import Image,ImageDraw
import cpbl_assets
W=(245,245,245)
# (檔案, 編號, 小圖位移, 隊徽來源, 底色, 斜邊色)
T=[('FLAG_ATB.CHK',i,15,'ATB_LOGO_%02d.CHK'%(i+1),a,b) for i,a,b in(
 (6,W,(0,70,135)),(8,(30,30,30),(253,90,30)),(9,W,(143,188,230)),(10,W,(198,1,31)),(11,W,(196,30,58)),(12,(30,30,30),(253,184,39)))]
T+=[('FLAG_JPN.CHK',0,6,'REKIDAI_LOGO_00.CHK',W,(171,0,3))]
T+=[('FLAG_SCS.CHK',i,None,'SCS_LOGO_%02d.CHK'%(i+1),a,b) for i,a,b in(
 (6,W,(0,90,156)),(7,W,(12,35,64)),(8,W,(189,48,57)),(10,(255,196,37),(47,36,29)),(12,W,(232,24,40)))]
def draw(lg,w,h,box,a,b):
  c=Image.new('RGBA',(w,h),a+(255,));d=ImageDraw.Draw(c)
  d.polygon([(0,0),(int(w*.16),0),(int(w*.08),h),(0,h)],fill=b+(255,));d.polygon([(int(w*.92),0),(w,0),(w,h),(int(w*.84),h)],fill=b+(255,))
  q=max(2,h//32);d.rectangle((q,q,w-q-1,h-q-1),outline=(255,255,255,210) if sum(a)<600 else (170,175,185,255),width=q)
  x0,y0,x1,y1=box;s=min((x1-x0)/lg.width,(y1-y0)/lg.height);n=(round(lg.width*s),round(lg.height*s));r=lg.resize(n,Image.LANCZOS)
  c.alpha_composite(r,(x0+(x1-x0-n[0])//2,y0+(y1-y0-n[1])//2));return np.array(c,np.uint8)
D=sys.argv[1];ap='apply' in sys.argv;pv=[]
for f in('FLAG_ATB.CHK','FLAG_JPN.CHK','FLAG_SCS.CHK'):
  o=read(D,f);b=bytearray(o);L=txlib.locate(o)
  for g,i,sm,src,a,c in T:
    if g!=f:continue
    s=read(D,src);t,q=max(txlib.locate(s),key=lambda x:x[0]['w']);im=Image.fromarray(np.asarray(txlib.decode_bc7(s,t,q)));lg=im.crop(im.getchannel('A').point(lambda v:255*(v>8)).getbbox())
    for j,box in((i,(48,8,208,120)),(i+(sm or len(L)//2),(24,4,104,60))):
      t,q=L[j];x=draw(lg,t['w'],t['h'],box,a,c);z=cpbl_assets.encode_bc7_swizzle(x,t,orig_body=o);b[q:q+len(z)]=z
    v=np.asarray(txlib.decode_bc7(bytes(b),*L[i]));pv.append(cv2.resize(v[:,:,2::-1],(256,128)))
  assert len(b)==len(o);write(D,f,b,'logobg',ap)
while len(pv)%4:pv.append(pv[0]*0)
cv2.imwrite(os.path.dirname(os.path.abspath(__file__))+'/隊徽.jpg',np.vstack([np.hstack(pv[k:k+4]) for k in range(0,len(pv),4)]))
