# 聯盟名稱：依本季隊伍顯示 太平洋/中央（日職）、國家/美國（大聯盟）、Ａ組/Ｂ組（中職）、第一/第二（自由）
import struct,cc,re
from asm import asm
import numpy as np
Z='/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b/'
LO,HI=0x3f0340,0x3f1100
RW,RWEND=0x11333240,0x11334000
SKIP=('樂天金鷲','俱樂部獅','2027年')
def patches():
  import xa
  b=open(xa.B,'rb').read();E=[];site=[];tot=16
  for m in re.finditer('(?:中央聯盟|太平洋|央聯|洋聯|澤村賞|長嶋賞)'.encode(),b[0x2ef0000:0x4300000]):
    j=b.rfind(b'\0',0,m.start()+0x2ef0000)+1
    if any(j==x[0] for x in E):continue
    z=b[j:b.find(b'\0',j)].decode(errors='replace')
    if len(z)>60 or any(k in z for k in SKIP) or '評價' in z or z=='澤村賞的評價標準。':continue
    p=[int(i)*8 for i in np.flatnonzero(xa.raw==j)];c=[int(x,16) for x,_ in xa.xref(j)] if z in('中央聯盟','太平洋聯盟','澤村賞','長嶋賞') or '高潮' in z else []
    if not p and not c:continue
    E.append((j,z,p,c))
  # 有程式碼引用的放最前面，位址固定、各留 40 bytes
  fix=[e for e in E if e[3]];rest=[e for e in E if not e[3]]
  t=bytearray(128);txt=b''
  N=[('太平洋聯盟','中央聯盟','洋聯','央聯','澤村賞','長嶋賞'),('美國聯盟','國家聯盟','美聯','國聯','賽揚獎','打者獎'),('中華職棒','中華職棒','中職','中職','投手獎','打者獎'),('第二聯盟','第一聯盟','二聯','一聯','投手獎','打者獎')]
  body=[]
  for j,z,p,c in rest:body+=[j|1<<31]+p
  body.append(0);body=struct.pack('<%dI'%len(body),*body)
  for k,q in enumerate(N):
    for i,s in enumerate(q):struct.pack_into('<H',t,k*16+i*2,128+len(body)+len(txt));txt+=s.encode()+b'\0'
  # 四種模式各自算實際長度取最大（英制換字後不會更長的才成立，故逐模式算）
  cv=lambda z,q:re.sub('太平洋(?:聯盟)?|中央聯盟|洋聯|央聯|澤村賞|長嶋賞',lambda m:{'太':q[0],'中':q[1],'洋':q[2],'央':q[3],'澤':q[4],'長':q[5]}[m[0][0]],z)
  size=16+max(sum(len((z if i==0 else cv(z,q)).encode())+1 for _,z,_,_ in rest) for i,q in enumerate(N))
  # 固定槽
  F=RW+0xe00-0x240 if 0 else RWEND-40*len(fix)
  assert RW+size<=min(F,0x11333eb8),(hex(size),len(rest),len(fix))
  import helptxt as HT
  t=bytes(t)+body+txt;r=[(LO,t),(HT.TA,HT.table())];a=(LO+len(t)+3)&~3
  fixt=b''.join(struct.pack('<II',j,F+40*i-RW) for i,(j,z,p,c) in enumerate(fix))+bytes(8);FT=(HT.TA+len(HT.table())+15)&~15;assert FT+len(fixt)<=0x5316000;r.append((FT,fixt))   # 放在說明文字後面的空位
  def adrp(pc,t,rd):d=((t>>12)-(pc>>12))&0x1fffff;return 0x90000000|((d&3)<<29)|((d>>2)<<5)|rd
  L=[];LG=0x3f02d8;pc=LG   # 放在選單程式後面的空位
  for i,x in enumerate((0,LO,RW,FT,HT.TA)):
    L+=['cmp w0,#%d'%i,'b.ne L%d'%i,'.word %#x'%adrp(pc+8,x,0),'add x0,x0,#%#x'%(x&0xfff),'ret','L%d:'%i];pc+=20
  L.append('ret');g=asm(LG,'\n'.join(L));assert LG+len(g)<=0x3f0340;r.append((LG,g))
  f=Z+'menu/_lg.c';s=open(Z+'menu/league.c').read()
  s=s.replace("*d++=0;\n      while(*e&&!(*e>>31)){*(u8**)(b+*e++)=o;}\n    }","*d++=0;\n      if(q){if(*q){d=w+q[1];s=0;}}\n      else while(*e&&!(*e>>31)){*(u8**)(b+*e++)=o;}\n    }") if 0 else s
  open(f,'w').write(s);code=cc.build(f,a,dict(LG=LG,orig=0x27f0340));tick=a;r.append((a,code));a+=len(code)
  assert a<=0x3f0d10,hex(a);patches.end=a
  r.append((0x27f0438,asm(0x27f0438,'bl %#x'%tick)))
  # 程式碼引用 → 固定槽；指標表 → 固定槽
  w=xa.w
  for i,(j,z,p,c) in enumerate(fix):
    T=F+40*i
    for q in p:r.append((q,struct.pack('<Q',T)))
    for ad in c:
      rn=int(w[ad//4])>>5&31;k=ad//4-1
      while not((int(w[k])&0x9f000000)==0x90000000 and int(w[k])&31==rn):k-=1
      users=[n for n in range(k+1,k+40) if (int(w[n])&0xffc00000)in(0x91000000,0xf9400000) and int(w[n])>>5&31==rn]
      end=next((n for n in range(k+1,k+40) if (int(w[n])&0x9f000000)==0x90000000 and int(w[n])&31==rn),k+40)
      users=[n for n in users if n<end]
      if users!=[ad//4] and int(w[ad//4])&31!=rn:print('注意 adrp 共用',hex(ad),[hex(u*4) for u in users])
      r.append((k*4,struct.pack('<I',adrp(k*4,T,rn))));y=int(w[ad//4]);r.append((ad,struct.pack('<I',(y&~0x3ffc00)|(T&0xfff)<<10)))
  patches.info=(len(rest),len(fix),sum(len(e[2]) for e in E),sum(len(e[3]) for e in E),hex(size))
  return r
if __name__=='__main__':r=patches();print(len(r),patches.info,hex(patches.end))
