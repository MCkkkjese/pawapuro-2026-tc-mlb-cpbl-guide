# 投球推進；一出現打者介紹（下方名牌）就認鏡並連拍
import subprocess,time,cv2,numpy as np,sys
P="/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/tex_venv/bin/python";T=float(sys.argv[1]);t=time.time();n=int(sys.argv[2]);i=0
def shot(x):subprocess.run(['./s.sh',x,'480'],stdout=subprocess.DEVNULL);return cv2.imread(x+'.jpg')
def plate(a):b=a[238:262,170:310].reshape(-1,3).astype(int).mean(0);c=a[18:24,14:60].reshape(-1,3).astype(int).mean(0);return b[0]>105 and b[0]-b[2]>45 and not (c[0]>150 and c[0]-c[2]>60)
while time.time()-t<T:
  a=shot('w0')
  if plate(a):
    f=[]
    q=subprocess.Popen([P,'認鏡.py'],stdout=subprocess.PIPE,text=True)
    for j in range(14):f.append(shot(f'in_{n:02d}_{j:02d}'))
    print(n,q.communicate()[0].strip()[-600:],flush=True);cv2.imwrite(f'in_{n:02d}.jpg',np.vstack([np.hstack([cv2.resize(x,(320,188)) for x in f[r:r+7]]) for r in(0,7)]));n+=1
  else:
    subprocess.run(['./k.sh',['B','B','A'][i%3],'w500'],stdout=subprocess.DEVNULL);i+=1
