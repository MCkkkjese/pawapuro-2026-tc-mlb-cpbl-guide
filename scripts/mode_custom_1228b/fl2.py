exec(open('fld.py').read().split("print('=====T')")[0].split('# 逐段')[0])
ta=np.array([(np.frombuffer(tm,'u1',0x7a98,mp[x[39+t]]*0x7a98) if x[39+t]<0x80 else np.frombuffer(x,'u1',0x7a98,E0+(x[39+t]&15)*EX)) for t in range(30)])
A1=[i for i in A if i<1248];B1=[i for i in B if i<1248];a=tr[A1];b=tr[B1]
# 每 0x14 一筆：看歸零組各 byte 欄位的值域
for o in list(range(0,0x14*3))+[0xf0+k for k in range(8)]:
  v=np.unique(a[:,o]);w=np.unique(b[:,o]);print(hex(o),'A',v[:8].tolist(),len(v),'B',w[:6].tolist(),len(w),end=' | ')
print()
for i in A1[:2]+B1[:1]:
  r=tr[i];print(pool[i,:12].tobytes().split(b'\0')[0]);print('\n'.join(f'{o:x} '+r[o:o+0x28].tobytes().hex() for o in range(0,0x1774,0x28) if r[o:o+0x28].any())[:2600])
o=[t for t in range(30) if t in OLD];n=[t for t in range(30) if t not in OLD]
z=(ta[n]!=0).any(0);y=(ta[o]!=0).any(0)
print('TEAM A 有非零的隊：',[ (n[k],hex(int(np.nonzero(ta[n[k]][0x3f00:0x7800])[0].min()+0x3f00)) if ta[n[k]][0x3f00:0x7800].any() else None,int((ta[n[k]][0x3f00:0x7800]!=0).sum())) for k in range(16)])
q=np.nonzero(y)[0];q=q[q>0x1300];s=q[0];p=s;R=[]
for v in q[1:]:
  if v-p>0x90:R.append((hex(s),hex(p+1)));s=v
  p=v
print(R,hex(s),hex(p+1));q=np.nonzero(z)[0];q=q[q>0x1300];s=q[0];p=s;R=[]
for v in q[1:]:
  if v-p>0x90:R.append((hex(s),hex(p+1)));s=v
  p=v
print('A',R,hex(s),hex(p+1))
