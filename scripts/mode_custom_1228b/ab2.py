import xa,numpy as np
raw=xa.raw;b=raw.tobytes()
def s(p):
  p=int(p);return b[p:b.find(b'\0',p)].decode('utf8','replace') if 0x2e00000<p<0x5200000 else hex(p)
a=0x5acb5a8
# 往前往後找同結構
def ent(q):return [s(raw[q//8+k]) for k in range(-11,3)]
for d in range(-3,40):
  q=a+d*0x70;e=ent(q);print(hex(q),[z[:12] for z in e])
