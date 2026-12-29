from cg import *
# 引用 賽程位移 0x69ff10..0x69ff50 的函式
c1=((w&0xffc00000)==0x91400000)&(((w>>10)&0xfff)==0x69f)   # add x,x,#0x69f,lsl12
c2=((w&0xffe00000)==0x72a00000)&(((w>>5)&0xffff)==0x69)     # movk #0x69,lsl16
F={}
for x in pc[c1|c2]:
    F.setdefault(fn(int(x)),0);F[fn(int(x))]+=1
out=[]
for f,n in F.items():
    s=slice(f//4,end(f)//4);W=w[s]
    strh=int((((W&0xffe00c00)==0x78200800)|((W&0xffc00000)==0x79000000)|((W&0xffe00000)==0x78000000)).sum())
    m22=int((((W&0x7fe00000)==0x52800000)&(((W>>5)&0xffff)==0x22)).sum());m22+=int((((W&0xffc00000)==0x91000000)&(((W>>10)&0xfff)==0x22)).sum())
    m16=int((((W&0x7fe00000)==0x52800000)&np.isin((W>>5)&0xffff,[0x16d,0x16e])).sum()+(((W&0x7fc00000)==0x71000000)&np.isin((W>>10)&0xfff,[0x16d,0x16e])).sum())
    div=int((((W&0x7fe0fc00)==0x1ac00c00)|((W&0x7fe0fc00)==0x1ac00800)).sum())
    out.append((f,end(f)-f,n,strh,m22,m16,div))
for o in sorted(out,key=lambda o:-o[4]*(o[3]>0)):
    if o[3] and o[4]:print(hex(o[0]),'sz',hex(o[1]),'引用%d strh%d 0x22:%d 366:%d div%d'%o[2:],[hex(c) for c in callers(o[0])][:6])
print(len(F))
