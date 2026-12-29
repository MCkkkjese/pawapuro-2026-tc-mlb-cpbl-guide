"""python 位次圖.py <cdvdroot> [apply]：對戰畫面「第幾位」補 9位～15位（PEN_MAIN_MENU.CHK：貼圖空白處加畫＋影格表改 17 格）"""
import sys,os
B='/Volumes/威中Mac/實況野球2026'
sys.path[:0]=[B+'/TheShow球場',B+'/libs']
import 空位 as K,struct,zlib,numpy as np,cv2,etcpak,txlib,shutil,json
from 空位 import rdblib,crypt
from PIL import Image,ImageDraw,ImageFont
N='PEN_MAIN_MENU.CHK'
POS=[(132,196),(260,196),(388,196),(132,292),(260,292),(388,292),(4,388)]
def patch(b):
  b=bytearray(b);t,o=next(x for x in txlib.locate(bytes(b)) if 'MENU_PEN_main_tx.tsr' in x[0]['name'])
  a=np.asarray(txlib.decode_bc7(bytes(b),t,o)).copy();A=a.copy();W,H=t['w'],t['h']
  if a[200:480,140:500,3].max()>0:return None
  cell=lambda r:a[4+96*((r-1)%2):92+96*((r-1)%2),4+128*((r-1)//2):124+128*((r-1)//2)]
  pm=lambda z:np.dstack([z[:,:,:3].astype(np.float32)*(z[:,:,3:]/255.),z[:,:,3].astype(np.float32)])
  def dig(r):
    z=pm(cell(r))[:,:59].copy()
    if r==1:g=z[:,:,:3].mean(2)*1.12;z[:,:,:3]=np.minimum(g[:,:,None],z[:,:,3:]*.98)
    k=np.flatnonzero(z[:,:,3].max(0)>30);return z[:,k[0]:k[-1]+1]
  wei=pm(cell(2))[:,56:].copy()
  def six9():
    z=dig(6);k=np.flatnonzero(z[:,:,3].max(1)>30);y0,y1=k[0],k[-1]+1;q=z.copy();q[y0:y1]=z[y0:y1][::-1,::-1];f=q[:,:,3]>250;L=q[:,:,:3].mean(2)
    e=dig(8);F=e[:,:,3]>250;M=e[:,:,:3].mean(2)
    for y in range(q.shape[0]):  # 亮面漸層改用 8 的
      s=M[y][F[y]&(M[y]>200)];m=f[y]&(L[y]>200)
      if len(s) and m.any():q[y,m,:3]=s.mean()
    return q
  def zero():
    k=8;f=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf',62*k);I=Image.new('L',(90*k,88*k));ImageDraw.Draw(I).text((22*k,5*k),'0',font=f,fill=255,stroke_width=3*k,stroke_fill=255)
    m=np.asarray(I);m=cv2.warpAffine(m,np.float32([[1,-.14,6*k],[0,1,0]]),(90*k,88*k));e=dig(8);r=np.flatnonzero(e[:,:,3].max(1)>30);y=np.flatnonzero(m.max(1)>0);x=np.flatnonzero(m.max(0)>0)
    m=m[y[0]:y[-1]+1,x[0]:x[-1]+1];h=r[-1]-r[0]-6;m=cv2.resize(m,(48*4,h*4),interpolation=cv2.INTER_AREA);out=np.zeros((88*4,60*4),np.uint8);out[(r[0]+3)*4:(r[0]+3+h)*4,6*4:54*4]=m
    ol=cv2.dilate(out,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25)));fi=cv2.resize(out,(60,88),interpolation=cv2.INTER_AREA)/255.;oa=cv2.resize(ol,(60,88),interpolation=cv2.INTER_AREA)/255.
    M=np.full(88,235.);ee=e[:,:,:3].mean(2)
    for y_ in range(88):
      s=ee[y_][(e[y_,:,3]>250)&(ee[y_]>200)]
      if len(s):M[y_]=s.mean()
    z=np.zeros((88,60,4),np.float32);z[:,:,3]=oa*255;z[:,:,:3]=(fi*M[:,None]+(oa-fi*oa)*55)[:,:,None].clip(0,255);k_=np.flatnonzero(z[:,:,3].max(0)>30);return z[:,k_[0]:k_[-1]+1]
  over=lambda c,z,x:c.__setitem__((slice(None),slice(x,x+z.shape[1])),z+c[:,x:x+z.shape[1]]*(1-z[:,:,3:]/255))
  sq=lambda z,w:cv2.resize(z,(w,88),interpolation=cv2.INTER_AREA)
  for n,(X,Y) in zip(range(9,16),POS):
    c=np.zeros((88,120,4),np.float32);over(c,wei,56)
    if n==9:z=six9();over(c,z,2)
    else:
      over(c,sq(dig(1),21),1);over(c,sq({10:zero}.get(n,lambda:dig(n-10))(),21 if n==11 else 36),23 if n==11 else 20)
    al=c[:,:,3:];c[:,:,:3]=np.where(al>0,c[:,:,:3]*255/np.maximum(al,1e-3),0);A[Y:Y+88,X:X+120]=np.clip(c+.5,0,255).astype(np.uint8)
  wb,hb=W//4,H//4;L=np.array(txlib.unswizzle(bytes(b[o:o+t['blob']]),wb*16,hb,1<<t['bh'])).reshape(hb,wb,16);E=np.frombuffer(etcpak.compress_bc7(np.ascontiguousarray(A).tobytes(),W,H),np.uint8).reshape(hb,wb,16);ch=(A!=a).any(2).reshape(hb,4,wb,4).any((1,3));L[ch]=E[ch]
  b[o:o+t['blob']]=txlib.swizzle(L.reshape(hb,wb*16),wb*16,hb,1<<t['bh'],t['blob'])
  v=np.asarray(txlib.decode_bc7(bytes(b),t,o));m=np.repeat(np.repeat(ch,4,0),4,1);assert (v[~m]==a[~m]).all()
  al=v[:,:,3:]/255.;cv2.imwrite(os.path.dirname(os.path.abspath(__file__))+'/字_位次.jpg',(v[:,:,2::-1]*al+90*(1-al)).astype(np.uint8))
  # 影格表：搬到該塊尾端，10 格 → 17 格
  k=bytes(b).find(b'TXCPACK2');c=k-32;assert b[c+16:c+20]==b'TXC0' or b[k-16:k-12]==b'TXC0';h=k-16;hdr,size,used=struct.unpack_from('<3I',b,h+4)
  cnt,off=struct.unpack_from('<2I',b,k+12);assert (cnt,off)==(10,68),(cnt,off)
  base=h  # used 由 TXC0 起算
  end=h+used;p=(end-k+3)&~3;tb=bytes(b[k+off:k+off+120])+b''.join(struct.pack('<6H',X,Y,X+120,Y+88,0,0) for X,Y in POS)
  body=bytes(b[k:end])+b'\0'*(p-(end-k))+tb;nu=used+len(body)-(end-k);ns=size+((nu-used+31)&~31)
  if ns<nu:ns+=32
  new=bytearray(b[h:k])+body;new+=b'\xcc'*(ns-len(new));struct.pack_into('<2I',new,8,ns,nu);struct.pack_into('<2I',new,k-h+12,17,p)
  b[h:h+size]=new;d=ns-size;struct.pack_into('<I',b,12,struct.unpack_from('<I',b,12)[0]+d);struct.pack_into('<I',b,20,struct.unpack_from('<I',b,20)[0]+d)
  assert struct.unpack_from('<I',b,12)[0]==len(b);assert [(x[0]['name'],x[1]-d) for x in txlib.locate(bytes(b))]==[(x[0]['name'],x[1]) for x in txlib.locate(OLD)]
  print('塊',size,'→',ns,'影格表 +%#x'%p);return bytes(b)
def main(D):
  global OLD;K.D=D;p,r=D+'/RES00.RDI',D+'/RES10.RDB';d,eo,E=K.rdi(p);d=bytearray(d);i,e=next((i,e) for i,e in enumerate(E) if e[0]==N);k=rdblib.RDI_KEY^rdblib.generate_key(N);f=open(r,'rb')
  def rd(e):
    f.seek((e[1]-rdblib.RES10_SECTOR_BASE)*512);h=bytes(crypt(f.read(32),k));c=struct.unpack_from('<I',h,24)[0];f.seek((e[1]-rdblib.RES10_SECTOR_BASE)*512);t=32+c;t+=-t%4;s=bytes(crypt(f.read(t),k));return zlib.decompress(s[32:32+c]) if e[3]==32 else s[32:32+c]
  print('索引',e);OLD=rd(e) if e[1]>=rdblib.RES10_SECTOR_BASE else __import__('pu').body(N);b=patch(OLD)
  if b is None:print('已經加過');return
  z=zlib.compress(b,6);size=os.path.getsize(r);S=K.segs(E,f);assert all(s[3] for s in S);j=json.load(open(B+'/libs/stamp_slot.json'));q=j['sector'];q=(q-rdblib.RES10_SECTOR_BASE if q>=rdblib.RES10_SECTOR_BASE else q)*512;S.append((q,q+j['size'],'stamp',True,0,0));S.sort()
  s=bytearray(32);s[:len(N)]=N.encode();struct.pack_into('<II',s,24,len(z),0);s+=z;s+=b'\0'*(-len(s)%4);L_=-(-len(s)//512)*512
  H=[(-(-x//512)*512,y) for x,y in K.holes(S,size)];h=min((h for h in H if h[1]-h[0]>=L_),key=lambda h:h[1]-h[0]);cur=h[0];print('空位',h,'長',L_)
  struct.pack_into('<I',s,28,cur//512);enc=bytes(crypt(bytes(s),k));enc+=b'\0'*(L_-len(enc));struct.pack_into('<IIB',d,eo+9*i,rdblib.RES10_SECTOR_BASE+cur//512,(len(b)+3)&~3,32)
  if 'apply' in sys.argv:
    shutil.copy2(p,p+'.bak_before_rankpos')
    with open(r,'r+b') as w:w.seek(cur);w.write(enc);w.flush();os.fsync(w.fileno())
    open(p+'.tmp','wb').write(bytes(crypt(bytes(d),rdblib.RDI_KEY)));os.replace(p+'.tmp',p)
    _,_,E2=K.rdi(p);assert [x for x in E2 if x[0]!=N]==[x for x in E if x[0]!=N];assert rd(E2[i])==b;assert os.path.getsize(r)==size and K.shift(r)==9;print('已寫入、回讀一致')
if __name__=='__main__':main(sys.argv[1])
