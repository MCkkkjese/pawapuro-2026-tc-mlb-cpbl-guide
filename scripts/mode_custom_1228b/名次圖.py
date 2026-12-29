"""python 名次圖.py <cdvdroot> [apply]：在兩張共用圖的空白處加畫 10～15（30 隊季賽的真名次用），寫進 RES10 空位"""
import sys,os
B='/Volumes/威中Mac/實況野球2026'
sys.path[:0]=[B+'/TheShow球場',B+'/libs']
import 空位 as K,struct,zlib,numpy as np,cv2,etcpak,txlib,hashlib,shutil,time,json
from 空位 import rdblib,crypt
D=sys.argv[1];K.D=D;p,r=D+'/RES00.RDI',D+'/RES10.RDB'
def main(n):
  d,eo,E=K.rdi(p);d=bytearray(d);i,e=next((i,e) for i,e in enumerate(E) if e[0]==n);k=rdblib.RDI_KEY^rdblib.generate_key(n);f=open(r,'rb')
  def rd(e):
    f.seek((e[1]-rdblib.RES10_SECTOR_BASE)*512);h=bytes(crypt(f.read(32),k));c=struct.unpack_from('<I',h,24)[0];f.seek((e[1]-rdblib.RES10_SECTOR_BASE)*512);t=32+c;t+=-t%4;s=bytes(crypt(f.read(t),k));return h,zlib.decompress(s[32:32+c]) if e[3]==32 else s[32:32+c]
  h0,b=rd(e);b=bytearray(b);tag={'COMMON_2D.CHK':'number_s_01','PEN_RANK.CHK':'ranklist_00_02'}[n];t,o=next(x for x in txlib.locate(bytes(b)) if tag in x[0]['name'])
  a=np.asarray(txlib.decode_bc7(bytes(b),t,o)).copy();A=a.copy();W,HH=t['w'],t['h']
  if n=='COMMON_2D.CHK':
    A[:,312:]=0;A[:,312:,:3]=255;g=lambda c:(a[0:44,28*c:28*c+28] if c<9 else a[56:100,0:28]);pos=lambda q:(312+q*28,0);H1,w9=44,(8,17,1);free=np.s_[:,312:]
  else:
    g=lambda c:a[178:212,258+32*c:286+32*c] if c<5 else a[218:252,258+32*(c-5):286+32*(c-5)];pos=lambda q:(418+32*(q%3),178+40*(q//3));H1,w9=34,(11,18,-1);free=np.s_[172:,416:]
  if a[free][...,3].max()>0:print(n,'已經加過');return
  crop=lambda z:z[:,np.flatnonzero(z[:,:,3].max(0)>40)[0]:np.flatnonzero(z[:,:,3].max(0)>40)[-1]+1]
  def rs(z,w):
    f=z.astype(np.float32);f[:,:,:3]*=f[:,:,3:]/255;f=cv2.resize(f,(w,H1),interpolation=cv2.INTER_AREA);return f
  for q in range(6):
    w1,w2,gap=w9;w2=w1 if q==1 else w2;c=np.zeros((H1,28,4),np.float32);x0=(28-w1-w2-gap)//2
    for z,x,w in((rs(crop(g(1)),w1),x0,w1),(rs(crop(g(q)),w2),x0+w1+gap,w2)):
      d_=c[:,x:x+w];c[:,x:x+w]=z+d_*(1-z[:,:,3:]/255)
    al=c[:,:,3:];c[:,:,:3]=np.where(al>0,c[:,:,:3]*255/np.maximum(al,1e-3),255);X,Y=pos(q);A[Y:Y+H1,X:X+28]=np.clip(c+.5,0,255).astype(np.uint8)
  wb,hb=W//4,HH//4;lin=np.array(txlib.unswizzle(bytes(b[o:o+t['blob']]),wb*16,hb,1<<t['bh']));N=np.frombuffer(etcpak.compress_bc7(np.ascontiguousarray(A).tobytes(),W,HH),np.uint8).reshape(hb,wb,16);L=lin.reshape(hb,wb,16);ch=(A!=a).any(2).reshape(hb,4,wb,4).any((1,3));L[ch]=N[ch]
  b[o:o+t['blob']]=txlib.swizzle(L.reshape(hb,wb*16),wb*16,hb,1<<t['bh'],t['blob'])
  v=np.asarray(txlib.decode_bc7(bytes(b),t,o));m=np.repeat(np.repeat(ch,4,0),4,1);assert (v[~m]==a[~m]).all();im=v[free];al=im[:,:,3:]/255.;cv2.imwrite(Zp+n[:3]+'.jpg',cv2.resize((im[:,:,2::-1]*al+90*(1-al)).astype(np.uint8),None,fx=4,fy=4))
  z=zlib.compress(bytes(b),6);print('解開',len(b),'壓縮後',len(z),'索引',e)
  size=os.path.getsize(r);S=K.segs(E,f);assert all(s[3] for s in S);j=json.load(open(B+'/libs/stamp_slot.json'));q=j['sector'];q=(q-rdblib.RES10_SECTOR_BASE if q>=rdblib.RES10_SECTOR_BASE else q)*512;S.append((q,q+j['size'],'stamp',True,0,0));S.sort()
  s=bytearray(32);s[:len(n)]=n.encode();struct.pack_into('<II',s,24,len(z),0);s+=z;s+=b'\0'*(-len(s)%4);L_=-(-len(s)//512)*512
  H=[(-(-x//512)*512,y) for x,y in K.holes(S,size)];h=min((h for h in H if h[1]-h[0]>=L_),key=lambda h:h[1]-h[0]);cur=h[0];print('空位',h,'長',L_)
  struct.pack_into('<I',s,28,cur//512);enc=bytes(crypt(bytes(s),k));enc+=b'\0'*(L_-len(enc));struct.pack_into('<IIB',d,eo+9*i,rdblib.RES10_SECTOR_BASE+cur//512,(len(b)+3)&~3,32)
  if 'apply' in sys.argv:
    bk=p+'.bak_before_rankfont_'+n[:3];shutil.copy2(p,bk)
    with open(r,'r+b') as w:w.seek(cur);w.write(enc);w.flush();os.fsync(w.fileno())
    open(p+'.tmp','wb').write(bytes(crypt(bytes(d),rdblib.RDI_KEY)));os.replace(p+'.tmp',p)
    _,_,E2=K.rdi(p);assert [x for x in E2 if x[0]!=n]==[x for x in E if x[0]!=n];assert rd(E2[i])[1]==bytes(b);assert os.path.getsize(r)==size and K.shift(r)==9;print('已寫入、回讀一致')

Zp=os.path.dirname(os.path.abspath(__file__))+'/字_'
for n in('COMMON_2D.CHK','PEN_RANK.CHK'):main(n)
