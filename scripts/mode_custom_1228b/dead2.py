import xa,numpy as np,sys,re
s=open('t30/build30.py').read();C=eval(re.search(r'^CAVES=(\[.*?\])',s,re.M)[1])
n=len(xa.w);i=np.arange(n);w=np.asarray(xa.w)
S=[];T=[]
for m,b,sh in(((w&0x7c000000)==0x14000000,26,0),((w&0xff000010)==0x54000000,19,5),((w&0x7e000000)==0x34000000,19,5),((w&0x7e000000)==0x36000000,14,5)):
  s=i[m];o=((w[m]>>sh)&((1<<b)-1)).astype(np.int64);o=np.where(o>>(b-1),o-(1<<b),o);S.append(s);T.append(s+o)
m=np.flatnonzero((w&0x9f000000)==0x90000000);v=w[m];im=(((v>>5)&0x7ffff)<<2|((v>>29)&3)).astype(np.int64);im=np.where(im>>20,im-(1<<21),im);pg=(m//1024+im)*1024;rd=v&31
for k in range(1,40):
  j=m+k;ok=j<n;a=w[np.minimum(j,n-1)];h=ok&((a&0xffc00000)==0x91000000)&(((a>>5)&31)==rd);S.append(m[h]);T.append(pg[h]+((a[h]>>10)&0xfff).astype(np.int64)//4)
S=np.concatenate(S);T=np.concatenate(T)
P=set((xa.raw[(xa.raw<n*4)&(xa.raw%4==0)]//4).tolist())
dead=np.zeros(n,bool)
for a,z in C:dead[a//4:(a+z)//4]=1
lo,hi=0x3d0000//4,0x410000//4
F=[int(x) for x in xa.st if lo<=x<hi];fe=dict(zip(F,F[1:]+[hi]))
k=(T>=lo)&(T<hi);S2=S[k];T2=T[k];ch=1;out=[]
while ch:
  ch=0
  for f in F:
    e=fe[f]
    if dead[f:e].all():continue
    q=(T2>=f)&(T2<e)&((S2<f)|(S2>=e))
    if any(p in P for p in range(f,e)):continue
    src=S2[q]
    if len(src) and dead[src].all():
      pv=int(w[f-1])
      if not((pv&0xfffffc1f)in(0xd65f0000,0xd61f0000) or pv&0xfc000000==0x14000000 or pv==0):continue
      dead[f:e]=1;ch=1;out.append((f*4,(e-f)*4,[hex(int(x)*4) for x in src[:3]]))
q=[int(l.split('\t')[0],16) for l in open('/Volumes/威中Mac/實況野球2026/模式測試/mac/main.sites.tsv') if l.strip()]
for a,z,s in out:print(hex(a),hex(z),s,'sites',sum(a<=x<a+z for x in q))
