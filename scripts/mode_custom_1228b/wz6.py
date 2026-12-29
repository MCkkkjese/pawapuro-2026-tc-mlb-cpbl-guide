s=open('wz3.py').read();exec(s[:s.index("hit=[]")])
import glob,sys
def wh(P,f,i):
  o,z=P[i];f.seek(o);d=f.read(120);p=12;return d[:4],struct.unpack_from('<HHIIHHHHI',d,20),d[38:60].hex(),z
print('原',wh(PZ,fz,0x3fbf4105));print('現',wh(PA,fa,0x3fbf4105))
x=load(0x3fbf4105);print('長',len(x)/6000,'RMS',float(np.sqrt((x**2).mean())))
fs=[]
for r,d,n in __import__('os').walk('/Volumes/威中Mac/實況野球2026/應援曲/MP3'):
  fs+=[r+'/'+y for y in n if y.endswith('.mp3') and not y.startswith('.')]
print(len(fs))
def rd(p):return np.frombuffer(subprocess.run(['ffmpeg','-v','quiet','-i',p,'-ac','1','-ar','6000','-f','f4le','-'],capture_output=True).stdout,'<f4')
from concurrent.futures import ThreadPoolExecutor
def mm(p):
  global q
  y=rd(p)
  if len(y)<6000:return 0,p
  n=1<<int(np.ceil(np.log2(len(x)+len(y))));f=np.fft.irfft(np.fft.rfft(y,n)*np.conj(np.fft.rfft(x,n)),n);k=int(np.argmax(np.abs(f)));k=k if k<len(y) else 0;seg=y[k:k+len(x)];return float(np.abs(f).max()/np.sqrt((x[:len(seg)]**2).sum()*(seg**2).sum()+1e-6)),p
with ThreadPoolExecutor(6) as e:R=sorted(e.map(mm,fs))[::-1]
for v,p in R[:6]:print(round(v,3),p[-60:])
