import socket,struct,os,numpy as np
Z='/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b';T='/Volumes/威中Mac/實況野球2026/模式測試'
s=socket.socket(socket.AF_UNIX);s.connect(Z+'/mem.sock')
def rx(n):
  b=bytearray()
  while len(b)<n:
    k=s.recv(min(1<<20,n-len(b)))
    if not k:raise EOFError
    b+=k
  return bytes(b)
def rd(a,n):
  s.sendall(struct.pack('<IIQQ',1,0,a,n));rx(8);return rx(n)
def wr(a,b):
  s.sendall(struct.pack('<IIQQ',2,0,a,len(b))+b);return struct.unpack('<Q',rx(8))[0]
def regs():
  s.sendall(struct.pack('<IIQQ',3,0,0,0));o=[]
  while 1:
    v=struct.unpack('<QQQ',rx(24))
    if v==(0,0,0):return o
    o.append(v)
u64=lambda a:struct.unpack('<Q',rd(a,8))[0];u32=lambda a:struct.unpack('<I',rd(a,4))[0];u8=lambda a:rd(a,1)[0]
def base():
  f=open(T+'/mac/main.patched.bin','rb');f.seek(0x1f28110);k=f.read(64)
  for a,z,p in regs():
    if a>0x100000000 and z>=0x100000 and p&1:
      for off in (0x1f28110,):
        pass
  # 找整段：程式區連續映射，逐區試
  R=[r for r in regs() if r[2]&5==5 or r[2]&1]
  for a,z,p in R:
    if a<=0x7f0000000000 and rd(a+0x1f28110,64)==k:return a
B=None
def b():
  global B
  if B is None:
    c=Z+'/base.txt';pid=open(Z+'/host.pid').read()
    if os.path.exists(c) and open(c).read().split()[0]==pid:B=int(open(c).read().split()[1])
    else:
      B=base();open(c,'w').write(pid+' '+str(B))
  return B

def call(f,*a):
  s.sendall(struct.pack('<IIQQ',4,0,f,len(a))+struct.pack('<%dQ'%len(a),*[x&(1<<64)-1 for x in a]));return struct.unpack('<Q',rx(8))[0]
def alloc(n):
  s.sendall(struct.pack('<IIQQ',5,0,0,n));return struct.unpack('<Q',rx(8))[0]
def code(a,b):
  s.sendall(struct.pack('<IIQQ',6,0,a,len(b))+b);return struct.unpack('<Q',rx(8))[0]

def hook():
  import asm
  x=b()
  if rd(x+0x2e83fe0,4)!=bytes(4):return
  s.sendall(struct.pack('<IIQQ',7,0,x+0x2e80660,0));h=struct.unpack('<Q',rx(8))[0]
  code(x+0x2e83fe0,asm.asm(0x2e83fe0,'ldr x16,L_q; br x16; L_q: .quad %d'%h));code(x+0x2b2a04c,asm.asm(0x2b2a04c,'bl 0x2e83fe0'))

def watch(a,n,pr=1):
  s.sendall(struct.pack('<IIQQ',8,pr,a,n));k=struct.unpack('<Q',rx(8))[0];r=rx(k*128);return [struct.unpack_from('<16Q',r,i*128) for i in range(k)]
