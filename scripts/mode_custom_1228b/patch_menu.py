# 季賽開始前的模式選單：大聯盟（30 隊全顯示）／日職／中職／自由＋難度
import struct,cc
from asm import asm
Z='/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b/'
LO,HI=0x3ef1c0,0x3f1100
TT=0x5315a00   # 選單字串表（說明文字後面的空位）
AL=[1,2,24,8,27, 25,28,29,30,41,3,23,10,36,39] ; NL=[7,5,6,37,38, 26,9,34,35,33,0,4,31,27,40]
def ids():
  i=dict(lad=0xfb,nyy=0xfc,bos=0xfd,hou=0xfe,sd=0xff,nym=0x100,phi=0x101,atl=0x102,bal=0x103,chc=0x104,tex=0x105,sea=0x112,tor=0x113,cle=0x114,mil=0x115,ari=0x116,min=0x117,kc=0x118,det=0x119,sf=0x11a,tb=0x11b,cin=0x11c,stl=0x11d,pit=0x11e,laa=0x11f,mia=0x120,wsh=0x121,oak=0x122,col=0x123,chw=0x124)
  a='nyy bos tor bal tb cle min det kc chw hou sea tex laa oak'.split();n='atl nym phi mia wsh mil chc stl pit cin lad sd sf ari col'.split()
  assert len(set(a+n))==30;return bytes(i[k]-0xfb for k in a+n)
S=['選擇要玩的聯盟，下一頁再選球隊。','選擇聯盟','','大 聯 盟','日 本 職 棒','中 華 職 棒','自 由 組 隊','','全３０隊　１６２場','全１２隊　１４３場','全６隊　１２０場','４～１６隊　自己混搭','','','','','　','中華職棒　６隊','美國聯盟　東區・中區','美國聯盟　中區・西區','國家聯盟　東區・中區','國家聯盟　中區・西區','選擇球隊（大聯盟）','　美聯','　國聯','東區','中區','西區']
X=0xffff
SHOWN=[0xfc,0xfb,0xfd,0x102,0x104,0xfe,0x11a,0x101, 0,1,2,3,4,5,6,7, 0xf5,0xf6,0xf7,0xf8,0xf9,0xfa,X,X, 0xfc,0,0xfb,1,0xf5,0xfd,2,0xf6]
def table():
  h=bytearray(108);h[:30]=ids();h[96:108]=bytes([5,4,0,1,2,3,0xb,7,9,6,8,0xa]);t=b''
  assert 32+2*len(S)<=96;pass
  for i,s in enumerate(S):struct.pack_into('<H',h,32+2*i,len(h)+len(t));t+=s.encode()+b'\0'
  return bytes(h)+t
def adrp(pc,t,rd):
  d=((t>>12)-(pc>>12))&0x1fffff;return '.word %#x'%(0x90000000|((d&3)<<29)|((d>>2)<<5)|rd)
def patches():
  T=table();assert TT+len(T)<=0x5316000;r=[(TT,T)];a=LO
  # G(n)
  L=[];pc=a
  def e(x):
    nonlocal pc
    L.append(x);pc+=4
  tg=[(0x6727a58,1),(0xc5340f8,1),(0x5451070,3),(TT,0),(0x59dc680,0),(0x5a53ed0,0),(0x5a53ed4,0),(0x11296d80,0),(0x36a2f19,0),(0x33c8a61,0),(0x11333244,0)]
  for i,(t,d) in enumerate(tg):
    e('cmp w0,#%d'%i);e('b.ne L%d'%i);e(adrp(pc,t,0));e('add x0,x0,#%#x'%(t&0xfff))
    if d:e('ldr x0,[x0]')
    if d==3:e('ldr x0,[x0]');e('ldr x0,[x0,#0x10]')
    e('ret');L.append('L%d:'%i)
  e('ret');g=asm(a,'\n'.join(L));G=a;r.append((a,g));a+=len(g)
  main=a;a=0x2e83e10
  p=asm(a,'ldr x8,[x0,#0x58]!\nldr x8,[x8,#0x20]\nscvtf s0,w1\nscvtf s1,w2\nbr x8');pos=a;r.append((a,p));a+=len(p)
  s=asm(a,'''sub sp,sp,#0x20
  stp x29,x30,[sp,#0x10]
  mov w1,wzr
  mov w2,wzr
  mov w3,wzr
  mov w4,wzr
  mov w5,wzr
  mov x6,xzr
  mov x7,xzr
  str wzr,[sp]
  str wzr,[sp,#8]
  bl 0x2e6d730
  ldp x29,x30,[sp,#0x10]
  add sp,sp,#0x20
  ret''');snd=a;r.append((a,s));a+=len(s)
  cave=a;a=main
  sy=dict(G=G,pos=pos,snd=snd,alloc=0x2b37570,task_del=0x27f0240,view_new=0x1c8b034,sel_build=0x1c8a340,grid_new=0x1e708f0,grid_init=0x1e70170,grid_cell=0x1e70c68,node1=0x2db8d20,node2=0x2db99f0,tname=0xd16770,anim=0x275c860,chk=0x2e5de40,win=0x2743eb8,upd=0x2745ee0)
  import re,os
  src=open(Z+'menu/menu.c').read();i=src.index('void kill2');parts={}
  # 一次編譯，函式位址由標籤求得：各函式各自編成一段
  for n in('kill2','menu','lev'):
    t=src
    for o in('kill2','menu','lev'):
      if o!=n:t=re.sub(r'\n(void|int) %s\(u8\*sc\)'%o,lambda m:'\nstatic inline '+m[1]+' %s_(u8*sc)'%o if o!='kill2' else '\nextern void kill2(u8*);static inline void kill2_(u8*sc)',t)
    f=Z+'menu/_%s.c'%n;open(f,'w').write(t)
    c=cc.build(f,a,sy);sy[n]=a;r.append((a,c));a+=len(c)
  main=a;a=cave
  st=asm(a,'''stp x29,x30,[sp,#-0x20]!
  str x0,[sp,#0x10]
  bl %#x
  mov w8,w0
  ldr x0,[sp,#0x10]
  ldp x29,x30,[sp],#0x20
  cbz w8,L1
  mov w0,#1
  ret
  L1:
  ldr w8,[x0,#0x68]
  b 0x1c8b104'''%sy['menu']);hk=a;r.append((a,st));a+=len(st)
  de=asm(a,'''stp x29,x30,[sp,#-0x20]!
  stp x20,x19,[sp,#0x10]
  mov x19,x0
  bl %#x
  mov x0,x19
  b 0x1c8af94'''%sy['kill2']);kd=a;r.append((a,de));a+=len(de)
  lv=asm(a,'''stp x29,x30,[sp,#-0x10]!
  bl 0x1efe470
  mov x0,x28
  bl %#x
  ldp x29,x30,[sp],#0x10
  ret'''%sy['lev']);lk=a;r.append((a,lv));a+=len(lv)
  z=asm(a,'str xzr,[x20,#0x320]\nstr xzr,[x20,#0x328]\nstr xzr,[x20,#0x330]\nstr xzr,[x20,#0x338]\nstr xzr,[x20,#0x340]\nret');zk=a;r.append((a,z));a+=len(z)
  assert a<=0x2e83f00,hex(a);a=main
  assert a<=0x3f01f0,hex(a);patches.end=a
  J=lambda x,s:r.append((x,asm(x,s)))
  J(0x1c8b100,'b %#x'%hk);J(0x1c8af8c,'b %#x'%kd);J(0x1c8b9e8,'bl %#x'%lk);J(0x1c8a218,'str xzr,[x19,#0x5d0]');J(0x1c8b0d4,'bl %#x'%zk);J(0x1c8b058,'mov w0,#0x348')
  return r
if __name__=='__main__':
  import sys;r=patches();print('用到',hex(patches.end),'剩',HI-patches.end)
  if len(sys.argv)>1:
    import mem;b=mem.b()
    for x,c in r:mem.code(b+x,c)
    print('已套')
