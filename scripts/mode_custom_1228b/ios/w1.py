import sys;sys.path.insert(0,'.')
import mem,struct
b=mem.b();q=mem.u64
s=lambda o:mem.rd(b+o,48).split(b'\0')[0]
print(s(0x36a2f19),s(0x33c8a61),s(0x35e61c0),s(0x3550061))
# 找畫面 v：掃 task? 用按鍵處理：從 P(v,0x2d0) 不易；改由 vtable 找
