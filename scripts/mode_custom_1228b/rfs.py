# 列出標準 RomFS 檔案：路徑、位移、大小
import struct
def ls(p,base=0):
  f=open(p,'rb');f.seek(base);h=struct.unpack('<10Q',f.read(80));do,ds,fo,fs,data=h[3],h[4],h[7],h[8],h[9]
  f.seek(base+do);D=f.read(ds);f.seek(base+fo);F=f.read(fs);R=[];st=[(0,'')]
  while st:
    o,pre=st.pop();par,sib,ch,fl,hsh,nl=struct.unpack_from('<6I',D,o);nm=D[o+24:o+24+nl].decode();me=pre+nm+('/' if nm else '')
    if sib!=0xffffffff:st.append((sib,pre))
    if ch!=0xffffffff:st.append((ch,me))
    while fl!=0xffffffff:
      pa,sb,off,sz,hh,n=struct.unpack_from('<IIQQII',F,fl);R.append((me+F[fl+32:fl+32+n].decode(),base+data+off,sz));fl=sb
  return R
if __name__=='__main__':
  import sys,os
  A=ls(sys.argv[1]);T='/Volumes/威中Mac/實況野球2026/拆包遊戲/pawapuro2026/repack_romfs/';M='/Volumes/威中Mac/實況野球2026/模式測試/mods/S2Arm_Stadium_Mod/romfs/'
  f=open(sys.argv[1],'rb')
  for p,o,s in sorted(A):
    q=T+p;st='缺'
    if os.path.exists(q):
      if os.path.getsize(q)!=s:st='大小不同 %d'%os.path.getsize(q)
      else:
        g=open(q,'rb');ok=True
        for k in {0,s//2,max(0,s-65536)}:
          f.seek(o+k);g.seek(k);ok&=f.read(65536)==g.read(65536)
        st='同' if ok else '內容不同'
    print(p,s,st,'| mod' if os.path.exists(M+p) else '')
  print(len(A),sum(x[2] for x in A)/1e9)
