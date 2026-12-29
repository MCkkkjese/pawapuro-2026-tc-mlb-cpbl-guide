import subprocess,mem,sea,sys,time,random
random.seed(5);t=time.time();last=None;n=0
while time.time()-t<float(sys.argv[1]):
  q=['LEFT','w300','A','w1000']*2+['MINUS','w400'] if n<5 else [x for _ in range(4) for x in (random.choice(['UP','DOWN','LEFT','LEFT','DOWN']),'w250','A','w900')]
  if subprocess.run(['./k.sh']+q).returncode:print('停');break
  S=sea.S();d=mem.u32(S+0x69ff18)&0xffff;y=mem.u32(S+0x69ff10);n+=1
  if d!=last:print(y,d,int(time.time()-t),flush=True);last=d;n=0
  if 84<=d<120:break
