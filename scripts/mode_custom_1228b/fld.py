import sys;sys.path[:0]=['.','t30']
import numpy as np,struct,collections
OFF=39;EX=0x7a98+0x120+0x30+0x18+0x3bb8;E0=14384
pool=np.load('pool27.npy');tr=np.load('tr27.npy');x=open('x27.bin','rb').read();tm=open('tm27.bin','rb').read();mp=tm[16*0x7a98:]
P={int.from_bytes(pool[i,0xc54:0xc58].tobytes(),'little'):i for i in range(1363)}
A=[];B=[]
for j in range(16):
  for q in range(70):
    k=struct.unpack_from('<I',tm,j*0x7a98+0xc+12*q)[0]
    if k in P and k:A.append(P[k])
B2=[];OLD={4,8,9,10,11,12,13,15,16,17,18,19,20,28}
A=[];B=[]
for t in range(30):
  w=x[39+t];b=tm[mp[w]*0x7a98:] if w<0x80 else x[E0+(w&15)*EX:]
  for q in range(70):
    k=struct.unpack_from('<I',b,0xc+12*q)[0]
    if k in P and k:(B if t in OLD else A).append(P[k])
A=np.array(A);B=np.array(B);a=pool[A];b=pool[B]
# 逐段：歸零組「全為同值」而漏掉組不是
c=np.array([(a[:,o]==np.bincount(a[:,o]).argmax()).mean() for o in range(0x1278)]);m=np.array([np.bincount(a[:,o]).argmax() for o in range(0x1278)])
db=np.array([(b[:,o]!=m[o]).mean() for o in range(0x1278)])
i=0
while i<0x1278:
  if c[i]>.995 and db[i]>.02:
    j=i;l=i
    while j<0x1278 and j-l<9:
      if c[j]>.995 and db[j]>.02:l=j
      elif c[j]<=.995:break
      j+=1
    print('P',hex(i),hex(l+1),'值',sorted(set(m[i:l+1].tolist()))[:6],'漏%.2f'%db[i:l+1].max());i=l+1
  else:i+=1
for o,n in((0x5fc,8),(0x6e0,8),(0x8b0,8),(0x8c8,8),(0xc58,12),(0xc7c,8),(0xde0,8),(0xdd4,4),(0xe20,2),(0xe2c,8),(0xe44,4),(0xe58,8),(0x1c8,0x18)):
  print(hex(o),'A',collections.Counter(r[o:o+n].tobytes().hex() for r in a).most_common(4),'B',collections.Counter(r[o:o+n].tobytes().hex() for r in b).most_common(4))
print('=====T')
a=tr[A[A<1248]];b=tr[B[B<1248]];nz=(a!=0).mean(0);i=0
print('A 整列全零比例',(a==0).all(1).mean(),'B',(b==0).all(1).mean(), 'A 非零位元組數分布',collections.Counter((a!=0).sum(1).tolist()).most_common(8))
r=np.nonzero(nz>.005)[0];print([hex(v) for v in r][:80],len(r))
Az=A[A<1248][(a!=0).any(1)];print('有值者姓名',[pool[k,:14].tobytes().split(b'\0')[0].decode('utf8','replace') for k in Az[:12]])
print('=====TEAM')
ta=np.stack([np.frombuffer(tm,'u1',0x7a98,mp[x[39+t]]*0x7a98) for t in range(30) if x[39+t]<0x80])
new=[t for t in range(30) if x[39+t]>=0x80]
ex=lambda t:np.frombuffer(x,'u1',EX,E0+(x[39+t]&15)*EX)
ta=np.array([ (np.frombuffer(tm,'u1',0x7a98,mp[x[39+t]]*0x7a98) if x[39+t]<0x80 else ex(t)[:0x7a98]) for t in range(30)])
o=np.array(sorted(OLD));n=np.array([t for t in range(30) if t not in OLD]);d0=ta[n];d1=ta[o]
fa=(d0!=0).mean(0);fb=(d1!=0).mean(0);q=np.abs(fa-fb)>.6;i=0
while i<0x7a98:
  if q[i]:
    j=l=i
    while j<0x7a98 and j-l<24:
      if q[j]:l=j
      j+=1
    print(hex(i),hex(l+1),'A%.2f B%.2f'%(fa[i:l+1][q[i:l+1]].mean(),fb[i:l+1][q[i:l+1]].mean()),d0[0,i:i+12].tobytes().hex(),d1[0,i:i+12].tobytes().hex());i=l+1
  else:i+=1
