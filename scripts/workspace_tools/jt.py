# 全程式跳轉表檢查：表跳目標若落在被改過的位元組上就列出（防止把活的程式當空位）
import sys,re,struct,numpy as np
O=open('/Volumes/威中Mac/實況野球2026/libs/模式自訂/基底/main.patched.bin.before-1227b','rb').read()
M=open(sys.argv[1] if len(sys.argv)>1 else 'ios/Tbak/main.patched.bin.new','rb').read()
N=0x2e83740;w=np.frombuffer(O[:N],'<u4')
br=np.flatnonzero((w&0xfffffc1f)==0xd61f0000)
T={};bad=0;seen=0
for k in br:
  k=int(k);rn=int(w[k])>>5&31;reg={};adr=None;ld=None;sh=None
  for j in range(k-1,max(0,k-40),-1):   # add xN,xBase,xI,lsl#2
    x=int(w[j])
    if sh is None and (x&0xff200000)==0x8b000000 and x&31==rn:sh=(x>>5&31,x>>16&31,x>>10&63);continue
    if sh is None and (x&0xffe00000)==0x8b200000 and x&31==rn:sh=(x>>5&31,x>>16&31,x>>10&7);sw=x;continue
    if sh and ld is None:
      if (x&0xffe0fc00) in(0x38606800,0x78607800,0xb8607800,0xb8a07800,0x38a06800,0x78a07800) and x&31==sh[1]:ld=(x&0xffe0fc00,x>>5&31,x>>16&31);continue
    if sh and adr is None and (x&0x9f000000)==0x10000000 and x&31==sh[0]:
      im=((x>>5&0x7ffff)<<2)|(x>>29&3);im-=(im>>20)<<21;adr=j*4+im
    if sh and ld and adr is not None:break
  if not(sh and ld):continue
  # 表位址 adrp+add
  tb=None;ad=None
  for j in range(k-1,max(0,k-400),-1):
    x=int(w[j])
    if ad is None and (x&0xffc00000)==0x91000000 and x&31==ld[1]:ad=(x>>10&0xfff,x>>5&31);continue
    if ad and (x&0x9f000000)==0x90000000 and x&31==ad[1]:
      im=((x>>5&0x7ffff)<<2)|(x>>29&3);im-=(im>>20)<<21;tb=((j*4>>12)+im<<12)+ad[0];break
  if tb is None or tb+8192>len(O):bad+=1;continue
  n=None
  for j in range(k-1,max(0,k-60),-1):
    x=int(w[j])
    if (x&0x7f80001f)==0x7100001f:n=(x>>10&0xfff)+1;break
  n=n or 64;base=adr if adr is not None else tb;seen+=1
  sz,fm={0x38606800:(1,'B'),0x78607800:(2,'H'),0xb8607800:(4,'i'),0xb8a07800:(4,'i'),0x38a06800:(1,'b'),0x78a07800:(2,'h')}[ld[0]]
  for i in range(min(n,1024)):
    v=struct.unpack_from('<'+fm,O,tb+i*sz)[0];t=base+(v<<2 if sz<4 else v)
    if n==64 and abs(t-k*4)>0x8000:break
    if 0<=t<N and abs(t-k*4)<0x40000:T.setdefault(t,k*4)
print('表跳',seen,'解不出',bad,'目標',len(T))
hit=[(hex(t),hex(s)) for t,s in sorted(T.items()) if O[t:t+32]!=M[t:t+32] and not 0x3ee4e0<=s<0x3ef000]
print('被改到的目標',len(hit),hit)
np.save('jt_targets.npy',np.array(sorted(T)))
