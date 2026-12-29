# 把所有修改寫進測試副本的主程式（從 1227a 原檔重做）
import hashlib,hot
A='/Volumes/威中Mac/實況野球2026/libs/模式自訂/基底/main.patched.bin.before-1227b';B='/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b/out.bin'
d=bytearray(open(A,'rb').read());assert hashlib.md5(d).hexdigest()=='faad497e04cea0f08c39edd2152032d4'
V=sorted((a,a+len(c),i) for i,(a,c) in enumerate(hot.P))
for x,y in zip(V,V[1:]):
  if y[0]<x[1] and x[1]-x[0]>8 and y[1]-y[0]>8:raise SystemExit('重疊 %#x-%#x 與 %#x-%#x'%(x[0],x[1],y[0],y[1]))
for a,c in hot.P:d[a:a+len(c)]=c
import numpy as np,os
if os.path.exists('活碼.npy'):   # 新借的大塊空間必須整段沒人用（找空位.py 產生）
  L=np.load('活碼.npy');OK=set(open('借用白名單.txt').read().split()) if os.path.exists('借用白名單.txt') else set()
  for a,c in hot.P:
    if len(c)>=64 and a<0x2e83740 and L[a//4:(a+len(c))//4].any() and hex(a) not in OK:print('注意：這塊是使用中的程式',hex(a),len(c))
import os;open(B+'.t','wb').write(d);os.replace(B+'.t',B);print(len(hot.P),hashlib.md5(d).hexdigest())
