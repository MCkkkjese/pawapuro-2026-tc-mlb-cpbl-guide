# 二軍：每隊載入一軍後，從 SEN_SCS.CHK 尾端（1080 筆起，編號 61000 起）補二軍球員；30 隊模式每隊 11 人，其他每隊最多 28 人
import cc
from asm import asm
LO,HI=0x3f0d10,0x3f10e0;FLAG=0x11333eb8;N=660
def adrp(pc,t,rd):d=((t>>12)-(pc>>12))&0x1fffff;return 0x90000000|((d&3)<<29)|((d>>2)<<5)|rd
def patches():
  L=[];pc=LO
  for i,x in enumerate((0x42b6878,FLAG)):
    L+=['cmp w0,#%d'%i,'b.ne L%d'%i,'.word %#x'%adrp(pc+8,x,0),'add x0,x0,#%#x'%(x&0xfff),'ret','L%d:'%i];pc+=20
  L.append('ret');g=asm(LO,'\n'.join(L));a=LO+len(g)
  Z='/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b/';s=open(Z+'menu/farm.c').read().replace('FARMN',str(N));open(Z+'menu/_farm.c','w').write(s)
  R=0x3f605c;ro=cc.build(Z+'menu/role.c',R,dict(mcpy=0x2e821c0));assert R+len(ro)<=0x3f639c,len(ro)
  WP=0x3ed2f8;wp=cc.build(Z+'menu/wipe.c',WP,dict(mcpy=0x2e821c0));assert WP+len(wp)<=0x3ed3f0,len(wp);print('wipe',len(wp))
  c=cc.build(Z+'menu/_farm.c',a,dict(wipe=WP,role=R,LG=LO,orig=0x1f0cd80,rec=0xc35180,add=0x1f106a0,mcpy=0x2e821c0));assert a+len(c)<=0x3f0f20,hex(a+len(c));patches.end=a+len(c)
  return [(LO,g),(a,c),(R,ro),(WP,wp),(0x1f015c0,asm(0x1f015c0,'bl %#x'%a))]
if __name__=='__main__':r=patches();print(hex(patches.end))
