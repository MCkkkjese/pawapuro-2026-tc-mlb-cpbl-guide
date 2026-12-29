import sys;sys.path[:0]=['.','t30']
import st,mem,struct,collections
S,T,X=st.get();p=st.P()
def chk(q):
  try:return q>0x1000 and q%8==0 and mem.u64(q+8)==S and mem.u64(q+0x120d0)==q+0x10
  except Exception:return 0
def find():
  L0=struct.unpack('<32Q',mem.rd(p,256))
  for i,a in enumerate(L0):
    if chk(a):return a,(i,)
  for i,a in enumerate(L0):
    try:L1=struct.unpack('<64Q',mem.rd(a,512))
    except Exception:continue
    for j,b in enumerate(L1):
      if b>>32 and b<1<<48 and chk(b):return b,(i,j)
  sys.exit('沒找到')
t,w=find();print('位置',w)
R=mem.rd(t+0x10,140*0x20c);I=struct.unpack('<140i',mem.rd(t+0x11ea0,560));D=mem.rd(t+0x120d0,140*16)
nm=lambda r:r[:84].split(b'\0')[0].decode('utf8','replace')
if __name__=='__main__':
  C=collections.Counter()
  for k in range(140):
    r=R[k*524:k*524+524];d=D[k*16+8:k*16+14];C[(d[1],d[4])]+=1;v=int.from_bytes(r[0x12e:0x136],'little');q=int.from_bytes(r[0x137:0x13b],'little')
    if k%int(sys.argv[1])==0:print(k,I[k],nm(r),list(d),'生',r[0x128],'能',[v>>(2+i*7)&127 for i in range(6)],'投',(q>>7&255)//2+80,q>>15&127,q>>22&127,'守',v>>44&15,r[0x154:0x164].hex())
  print(sorted(C.items()))
