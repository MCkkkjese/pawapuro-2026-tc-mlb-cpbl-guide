import subprocess,mem,sea,sys,time
t=time.time();last=None
while time.time()-t<float(sys.argv[1]):
  if subprocess.run(['./k.sh','DOWN','w250','A','w900','LEFT','w300','A','w900','LEFT','w250','A','w900','MINUS','w400']).returncode:print('停');break
  S=sea.S();d=mem.u32(S+0x69ff18)&0xffff;y=mem.u32(S+0x69ff10)
  if d!=last:print(y,d,flush=True);last=d
  if 84<=d<120:break
