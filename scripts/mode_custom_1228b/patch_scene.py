# 演出檔依球場換版（menu/scene.c）→ BF_set_key 的位置（0x462ed0，0x3784260 起的表早已被我們換成座標，該函式不會再被用到）
import struct,cc,re
from asm import asm
Z='/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b/'
LO,HI=0x462ed0,0x463060
def adrp(pc,t,rd):d=((t>>12)-(pc>>12))&0x1fffff;return 0x90000000|((d&3)<<29)|((d>>2)<<5)|rd
def patches(alt):
  a=LO;r=[];S={}
  for n,t in(('AN',0x112966fc),('TA',0x3784260)):
    g=asm(a,'.word %#x\nadd x0,x0,#%#x\nret'%(adrp(a,t,0),t&0xfff));S[n]=a;r.append((a,g));a+=len(g)
  c=cc.build(Z+'menu/scene.c',a,dict(S,alt=alt,orig=0x2b2dd20));r+=[(a,c),(0x2b2f030,asm(0x2b2f030,'bl %#x'%a))];a+=len(c)
  assert a<=HI,hex(a);patches.end=a
  # 打擊準備圈：大聯盟球場一律用標準位置（12.8, 5.8），被擋的挑最近的空位
  ID=eval(re.search(r'ID=(dict\(.*?\))',open('/Volumes/威中Mac/實況野球2026/libs/patch_dugout.py').read(),re.S)[1])
  import json;KK=json.load(open(Z+'cz/圈.json'))
  r+=[(0x42e85c4+4*i,struct.pack('<I',KK[n])) for n,i in ID.items()];return r
if __name__=='__main__':print(len(patches(0x3f0f2c)),hex(patches.end))
