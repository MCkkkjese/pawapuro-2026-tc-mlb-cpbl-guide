exec(open('wz1.py').read().split("for r,c in((12,12)")[0])
import subprocess,numpy as np
mp="/Volumes/威中Mac/實況野球2026/應援曲/MP3/中華隊用曲/已剪開頭/041 中職元年主題曲_from12s_0.mp3"
def load(i):
  o,s=PA[i];fa.seek(o);d=fa.read(s);
  if d[:4]!=b'RIFF':return None
  p=12;fm=None
  while p<len(d)-8:
    t,z=d[p:p+4],struct.unpack_from('<I',d,p+4)[0]
    if t==b'fmt ':fm=struct.unpack_from('<HHI',d,p+8)
    if t==b'data':
      if fm[0] not in(1,0xfffe):return fm[0]
      x=np.frombuffer(d[p+8:p+8+z//4*4],'<i2').reshape(-1,fm[1]).mean(1)/32768;st=fm[2]//6000;n=len(x)//st*st;return x[:n].reshape(-1,st).mean(1)
    p+=8+z+(z&1)
q=load(0x948401a);print('元年長',len(q)/6000)
def match(x):
  n=1<<int(np.ceil(np.log2(len(x)+len(q))));f=np.fft.irfft(np.fft.rfft(x-x.mean(),n)*np.conj(np.fft.rfft(q-q.mean(),n)),n);return float(np.abs(f).max()/np.sqrt((x**2).sum()*(q**2).sum()+1e-9)*np.sqrt(max(len(q),len(x))/min(len(q),len(x))))
hit=[]
big=[i for i in PA if PA[i][1]>2000000];print('大檔',len(big))
for i in big:
  x=load(i)
  if x is None or isinstance(x,int):continue
  m=match(x)
  if m>.25:hit.append((round(m,2),hex(i),round(len(x)/6000,1)))
print(sorted(hit)[::-1][:12])
us={}
for r in range(17):
  for c in range(24):
    e=struct.unpack_from('<I',b,T+r*96+c*4)[0]
    if e in A:
      for s in srcs(A,e):us.setdefault(s,[]).append((r,c))
for m,i,l in sorted(hit)[::-1]:print(i,l,us.get(int(i,16),'不在情境表')[:12])
