import struct
b=open('ios/Tbak/main.patched.bin.new','rb').read();T=0x5CAF410;O=0x5CBEF64
L='/Volumes/威中Mac/實況野球2026/模式測試/mods/S2Arm_Stadium_Mod/romfs/cdvdroot/sound/Music_Ouen.';S0='/Volumes/威中Mac/實況野球2026/拆包遊戲/pawapuro2026/repack_romfs/cdvdroot/sound/Music_Ouen.'
def hirc(p):
  d=open(p,'rb').read();o=0
  while o<len(d):
    t,s=d[o:o+4],struct.unpack_from('<I',d,o+4)[0]
    if t==b'HIRC':
      n=struct.unpack_from('<I',d,o+8)[0];q=o+12;R={}
      for _ in range(n):
        ty,sz,i=struct.unpack_from('<BII',d,q);R[i]=(ty,d[q+9:q+5+sz]);q+=5+sz
      return R
    o+=8+s
def pck(p):
  f=open(p,'rb');m,hs,ver,l1,l2,l3=struct.unpack('<4s5I',f.read(24));l4=struct.unpack('<I',f.read(4))[0];h=f.read(hs+8)[:l1+l2+l3+l4];n=struct.unpack_from('<I',h,l1+l2)[0];R={}
  for i in range(n):
    a=struct.unpack_from('<5I',h,l1+l2+4+20*i);R[a[0]]=(a[3]*a[1] if False else a[3]*a[1],a[2])
  return f,R
