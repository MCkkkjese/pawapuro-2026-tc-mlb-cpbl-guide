import sys,os,re,struct;Z='/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b';sys.path.insert(0,Z);os.chdir(Z)
import cc,asm
CAVES=[(0x62f344,0xcb4),(0x1a5196c,0x980),(0x4802e0,0x830),(0x4bc1e8,0x828),(0x2653830,0x66c),(0x95d4c8,0x568),(0x1f42d94,0x520),(0x2a4944,0x450)]
EXT=dict(mcpy=0x2e821c0,mset=0x2e821d0,F_start=0x1f2f5ac,orig_fill=0x1f00f10,orig_rank=0x1f15810,rank_all=0x1f1547c)
def adrp(pc,t,rd):
  d=(t>>12)-(pc>>12);d&=(1<<21)-1;return 0x90000000|((d&3)<<29)|((d>>2)<<5)|rd
def A(addr,txt):
  # ADRP xN,目標 → 自行編碼
  out=[];pc=addr
  for l in txt.strip().splitlines():
    for q in l.split('//')[0].split(';'):
      q=q.strip()
      if not q:continue
      m=re.match(r'ADRP x(\d+),(0x[0-9a-f]+)$',q)
      if m:q='.word %#x'%adrp(pc,int(m[2],16),int(m[1]))
      out.append(q);pc+=4
  return asm.asm(addr,'\n'.join(out))
SM={ # 小段組合語言
 'X30':open('t30/X30.s').read(),
 'T_of':'ADRP x8,0x5453b90;ldr x8,[x8,#0xb90];ldr x8,[x8];cbz x8,L0;ldr x9,[x8,#8];cbz x9,L0;ldr x10,[x9,#8];cbnz x10,L0;ldr x0,[x9];ret;L0: mov x0,xzr;ret',
 'orig_team':'sub sp,sp,#0x60;b 0x1edbae8','orig_day':'sub sp,sp,#0x60;b 0x1edbd8c',
 'pickA':'''stp x29,x30,[sp,#-0x20]!; stp x0,x1,[sp,#0x10]; blr x8; mov x1,x0; ldr x9,[sp,#0x10]; ldrb w2,[x9,#0xb5]; cbz w2,L1
  ADRP x8,0x544b650;ldr x8,[x8,#0x650];ldr x8,[x8];ldr x8,[x8];ldrb w8,[x8,#1];ubfx w8,w8,#4,#1;eor w2,w8,#1
  L1: ldr x0,[sp,#0x18];bl {pick30};ldp x29,x30,[sp],#0x20;ret''',
 'genA':'''stp x29,x30,[sp,#-0x20]!;str x0,[sp,#0x10];bl {X30};cbz x0,L1;mov x1,x0;ldr x0,[sp,#0x10];bl {gen30};ldp x29,x30,[sp],#0x20;ret
  L1: ldr x0,[sp,#0x10];ldp x29,x30,[sp],#0x20;b 0x2e83740''',
 'remA':'''stp x29,x30,[sp,#-0x20]!;str x0,[sp,#0x10];bl {X30};cbnz x0,L1;ldr x0,[sp,#0x10];bl 0x2e83db8;L1: ldp x29,x30,[sp],#0x20;ret''',
}
CS=['swp','hide','swap1','dump','load','flip','rnk','arrange','pairs','gen30','fill30','final30','rank30','pick30','team30','day30']
def code(n,addr,sy):
  if n in SM:return A(addr,re.sub(r'\{(\w+)\}',lambda m:'%#x'%sy.get(m[1],addr),SM[n]))
  open('t30/_%s.c'%n,'w').write('#include "h.h"\n'+open('t30/%s.c'%n).read())
  return cc.build('t30/_%s.c'%n,addr,{k:v for k,v in sy.items() if k!=n})
def build():
  N=list(SM)+CS;sy={**{k:0x1000000 for k in N},**EXT}
  sz={n:len(code(n,0x1000000,sy)) for n in N};free=[list(c) for c in CAVES];pl={}
  for n in sorted(N,key=lambda n:-sz[n]):
    for c in sorted(free,key=lambda c:c[1]):
      if c[1]>=sz[n]:pl[n]=c[0];c[0]+=sz[n];c[1]-=sz[n];break
    else:raise SystemExit('放不下 %s %d'%(n,sz[n]))
  sy={**pl,**EXT};r=[]
  for n in N:
    c=code(n,pl[n],sy);assert len(c)==sz[n],n;r.append((pl[n],c))
  H=lambda a,s:r.append((a,asm.asm(a,s)))
  H(0x1effa10,'bl %#x'%pl['fill30']);H(0x1f00bd4,'bl %#x'%pl['final30']);H(0x1f1559c,'bl %#x'%pl['rank30'])
  H(0x1eb55f8,'bl %#x'%pl['pickA']);H(0x1edbae4,'b %#x'%pl['team30']);H(0x1edbd88,'b %#x'%pl['day30'])
  H(0x1f28978,'bl %#x'%pl['genA']);H(0x1effdf0,'bl %#x'%pl['remA']);H(0x2098ffc,'bl %#x'%pl['remA'])
  H(0x1f010d0,'cmp w8,#0x12')
  return r,pl,sz
def patches():return build()[0]
if __name__=='__main__':
  r,pl,sz=build();print({k:(hex(pl[k]),v) for k,v in sz.items()},sum(sz.values()))
