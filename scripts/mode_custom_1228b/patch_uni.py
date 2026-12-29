from asm import asm
import struct
# 大聯盟借用的「OB 隊」格：主客場與球衣1/2/3 一律用該隊自己的球衣（原本客場會穿到南海、阪急等舊球衣）
def patches():
  P=[(1508,1509),(1514,1549),(1511,1548),(1501,1500),(1504,1503),(1506,1505),(1523,1553),(1528,1526),(1521,1520),(1516,1550),(1524,1554),(1518,1551),(1530,1556),(1532,1557),(1535,1534),(1536,1537),(1538,1539),(1540,1541),(1542,1543)]
  raw=open('/Volumes/威中Mac/實況野球2026/libs/模式自訂/基底/main.patched.bin.before-1227b','rb');raw.seek(0x42b6638);t=raw.read(0x49*8);r=[]
  for h,v in P:
    k=[i for i in range(0x49) if struct.unpack_from('<II',t,i*8)==(h,v)];assert len(k)==1,(h,v,k)
    r.append((0x42b6638+k[0]*8+4,struct.pack('<I',h)))
  r.append((0x42b1dec,bytes(0x3c0)))
  r+=[(0x1a94870,asm(0,'nop')),(0x1a94878,asm(0,'nop'))]
  return r
if __name__=='__main__':
  import sys,mem;b=mem.b();p=patches()
  for a,c in p:mem.code(b+a,c)
  print(len(p),all(mem.rd(b+a,len(c))==c for a,c in p))
