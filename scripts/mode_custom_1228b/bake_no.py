# 把所有修改寫進測試副本的主程式（從 1227a 原檔重做）
import hashlib,hot_no as hot
A='/Volumes/威中Mac/實況野球2026/libs/模式自訂/基底/main.patched.bin.before-1227b';B='/Volumes/威中Mac/實況野球2026/模式測試/mac/main.patched.bin'
d=bytearray(open(A,'rb').read());assert hashlib.md5(d).hexdigest()=='faad497e04cea0f08c39edd2152032d4'
for a,c in hot.P:d[a:a+len(c)]=c
import os;open(B+'.t','wb').write(d);os.replace(B+'.t',B);print(len(hot.P),hashlib.md5(d).hexdigest())
