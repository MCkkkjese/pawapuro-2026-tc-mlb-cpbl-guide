# 解開 nsp → 逐檔核對 → 做索引，準備試跑
import os,sys,subprocess,struct,hashlib,shutil,time
sys.path.insert(0,'.');import rfs
S='/Volumes/威中Mac/實況野球2026/打包暫存_1228b/';V=S+'verify/';t0=time.time()
KY='/Volumes/威中Mac/Switch模擬器相關/ProdKeys資料夾/ProdKeys.-v22.5.0龍神模擬器/prod.keys'
N=[S+'nsp/'+x for x in os.listdir(S+'nsp') if x.endswith('.nsp')][0]
subprocess.check_call(['/Applications/S2Arm.app/Contents/Resources/Engine/Binaries/Reader/nx_unpack',KY,V,N]);print(open(V+'unpack.tsv').read(),round(time.time()-t0),flush=True)
for x in os.listdir(S+'exefs'):print(x,open(S+'exefs/'+x,'rb').read()==open(V+'exefs/'+x,'rb').read())
A=rfs.ls(V+'romfs.std');f=open(V+'romfs.std','rb');bad=[]
for p,o,s in A:
  q=S+'romfs/'+p
  if not os.path.exists(q) or os.path.getsize(q)!=s:bad.append(p);continue
  with open(q,'rb') as g:
    f.seek(o);l=s
    while l:
      n=min(l,1<<24)
      if f.read(n)!=g.read(n):bad.append(p);break
      l-=n
have=sum(len(n) for _,_,n in os.walk(S+'romfs'));print('檔數',len(A),have,'不同',bad,round(time.time()-t0),flush=True)
sz=os.path.getsize(V+'romfs.std');A.sort(key=lambda x:x[1]);seg=[];p=0
for _,o,s in A+[('',sz,0)]:
  if o>p:
    f.seek(p);b=f.read(o-p);c=b.rstrip(b'\0')
    if c:seg.append((p,c))
  p=max(p,o+s)
pa=b'';E=b''
for n,o,s in A:e=n.encode();E+=struct.pack('<qqii',o,s,len(pa),len(e));pa+=e
open(V+'romfs.s2aidx','wb').write(b'S2ARFS01'+struct.pack('<qi',sz,len(A))+E+struct.pack('<i',len(pa))+pa+struct.pack('<i',len(seg))+b''.join(struct.pack('<qi',o,len(b)) for o,b in seg)+b''.join(b for _,b in seg));print('索引段',len(seg),'OK')
