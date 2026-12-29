# 把所有修改寫進測試副本的主程式（從 1227a 原檔重做）
import hashlib,hot
A='/Volumes/威中Mac/實況野球2026/libs/模式自訂/基底/main.patched.bin.before-1227b';B='/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b/out.bin'
d=bytearray(open(A,'rb').read());assert hashlib.md5(d).hexdigest()=='faad497e04cea0f08c39edd2152032d4'
V=sorted((a,a+len(c),i) for i,(a,c) in enumerate(hot.P))
for x,y in zip(V,V[1:]):
  if y[0]<x[1] and x[1]-x[0]>8 and y[1]-y[0]>8:raise SystemExit('重疊 %#x-%#x 與 %#x-%#x'%(x[0],x[1],y[0],y[1]))
for a,c in hot.P:d[a:a+len(c)]=c
import os;open(B+'.t','wb').write(d);os.replace(B+'.t',B);print(len(hot.P),hashlib.md5(d).hexdigest())
