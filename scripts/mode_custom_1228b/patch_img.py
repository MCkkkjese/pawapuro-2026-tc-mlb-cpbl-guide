# 依模式換用聯盟標題圖：檔名前加 M／C／F（日職用原檔）
import struct,cc
from asm import asm
LO,HI=0x3f0f20,0x3f10e0
NAMES=['PEN_MAIN_MENU','PEN_RANK','D2D_COMMON','D2D_START','D2D_GT_01','D2D_GT_06','D2D_GT_07','D2D_GT_08','D2D_GT_09','PEN_AL_RST','PEN_EV_TTL','REC_MN','REC_TEAM_TOP','REC_MON_MVP','REC_CS','REC_BEST9']
def adrp(pc,t,rd):d=((t>>12)-(pc>>12))&0x1fffff;return 0x90000000|((d&3)<<29)|((d>>2)<<5)|rd
def patches():
  a=LO;g=asm(a,'.word %#x\nadd x0,x0,#0x240\nret'%adrp(a,0x11333240,0));AD=a;r=[(a,g)];a+=len(g)
  c=cc.build('/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b/menu/alt.c',a,dict(AD=AD,orig=0x2b2dd20));r+=[(a,c),(0x2b2f030,asm(0x2b2f030,'bl %#x'%a))];a+=len(c)
  # 找到檔案時：呼叫端先放 1 → 回傳索引裡的檔名（遊戲用它算解密金鑰，和原本的別名機制相同）
  assert a<=HI,hex(a);patches.end=a;a=0x3f01b0   # 夜間時鐘（patch_night）後面的空位
  s=asm(a,"""ldr x8,[sp,#0x18]
ldr x9,[x8]
cmp x9,#1
b.ne L1
ldur x9,[x29,#-0x10]
ldr w10,[x24,x27,lsl #2]
add x9,x9,x10
str x9,[x8]
L1: ldr x9,[sp,#0x10]
b 0x2b2dfbc""");r+=[(a,s),(0x2b2dfb8,asm(0x2b2dfb8,'b %#x'%a)),(0x2b2dd80,asm(0x2b2dd80,'nop'))];a+=len(s)
  assert a<=0x3f01f0,hex(a);return r
if __name__=='__main__':print(len(patches()),hex(patches.end))
