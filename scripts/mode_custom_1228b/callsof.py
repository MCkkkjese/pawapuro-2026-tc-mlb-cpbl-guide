"""callsof.py 位址… — 從原廠程式找：包含該位址的函式範圍、誰呼叫它、資料有沒有指標、adrp 有沒有取它的位址"""
import sys,re,numpy as np,struct
w=np.load('原廠text.npy');n=len(w);O=open('../基底/main.patched.bin.before-1227b','rb').read();i=np.arange(n)
def T(m,b,s):
    q=i[m];o=((w[m]>>s)&((1<<b)-1)).astype('i8');o=np.where(o>>(b-1),o-(1<<b),o);return q,q+o
bl=T((w&0xfc000000)==0x94000000,26,0);bb=T((w&0xfc000000)==0x14000000,26,0);bc=T((w&0xff000010)==0x54000000,19,5);cb=T((w&0x7e000000)==0x34000000,19,5);tb=T((w&0x7e000000)==0x36000000,14,5)
S=np.concatenate([bb[0],bc[0],cb[0],tb[0]]);D=np.concatenate([bb[1],bc[1],cb[1],tb[1]])
dat=np.frombuffer(O[0x2e84000:len(O)&~7],'<u8')
R=np.unique(bl[1][(bl[1]>=0)&(bl[1]<n)])
p=dat[(dat<n*4)&(dat%4==0)&(dat>0x1000)]//4;R=np.unique(np.concatenate([R,p.astype('i8')]))
for a in sys.argv[1:]:
    a=int(a,16)//4;k=np.searchsorted(R,a,'right');s,e=int(R[k-1]),int(R[k]);c=[hex(int(x)*4) for x in bl[0][bl[1]==s]];t=[hex(int(x)*4) for x in S[(D>=s)&(D<e)&((S<s)|(S>=e))]]
    print(hex(a*4),'所在進入點',hex(s*4),'~',hex(e*4),'呼叫者',c[:8],len(c),'指標',int((p==s).sum()),'外部跳入',t[:6],len(t),'範圍內ret',[hex((s+int(q))*4) for q in np.flatnonzero(w[s:e]==0xd65f03c0)][:12])
