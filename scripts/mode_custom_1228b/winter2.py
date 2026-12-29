import subprocess,mem,sea,sys,time
t=time.time();last=None
while time.time()-t<float(sys.argv[1]):
  if subprocess.run(['./k.sh','LEFT','w350','A','w1200','LEFT','w350','A','w1200','MINUS','w500']).returncode:print('停');break
  S=sea.S();h=mem.rd(S+0xc859c0,84).split(b'\0')[0].decode('utf8','replace');d=mem.u32(S+0x69ff18)&0xffff;y=mem.u32(S+0x69ff10)
  if (d,h)!=last:print(y,d,h,flush=True);last=(d,h)
  if 84<=d<120:break
