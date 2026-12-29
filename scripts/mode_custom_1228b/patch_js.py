# 季後賽用語：同長度直接換字，日職／大聯盟／中職／自由四種模式都說得通
import re
SRC='/Volumes/威中Mac/實況野球2026/libs/模式自訂/基底/main.patched.bin.before-1227b'
T={'日本大賽系列賽':'總冠軍系列賽事','日本大賽':'總冠軍賽','季後高潮系列賽':'季後賽系列賽事','高潮系列賽':'季後系列賽','季後高潮賽':'季後冠軍賽','高潮賽':'季後賽','日本一':'總冠軍'}
def patches():
  b=open(SRC,'rb').read(0x4300000);r=[];x=re.compile(b'|'.join(k.encode() for k in T))
  for m in x.finditer(b,0x2ec0000):
    if 0x312bd3e<=m.start()<0x312bd54:continue
    n=T[m[0].decode()].encode();assert len(n)==len(m[0]),m[0].decode();r.append((m.start(),n))
  n='季後系列賽 央聯'.encode();assert b[0x312bd3e+22]==0 and len(n)==22;r.append((0x312bd3e,n));return r
if __name__=='__main__':print(len(patches()))
