"""找空位.py [最小位元組] — 嚴格找「整個函式都沒人用」的程式空間。
入口：資料指標、adr/adrp 取址（寬窗）、bl/b/條件跳轉、查表；原廠與 1227a 基底（含模擬器改寫、擴充區）兩份都算。解不出的查表所在函式整段視為使用中。"""
import sys,numpy as np,jt2mod as J
MIN=int(sys.argv[1]) if len(sys.argv)>1 else 600
w0=np.load('原廠text.npy');n0=len(w0);O=open('../基底/main.patched.bin.before-1227b','rb').read();M=open('out.bin','rb').read();N=0x2e84000//4
wb=np.frombuffer(O[:N*4],'<u4');w0=np.r_[w0,np.zeros(max(0,N-n0),'<u4')][:N];i=np.arange(N);E=[];roots=[np.array([0,0x2b29d30//4])]
def edges(w):
    def T(m,b,s):
        q=i[m];o=((w[m]>>s)&((1<<b)-1)).astype('i8');o=np.where(o>>(b-1),o-(1<<b),o);t=q+o;k=(t>=0)&(t<N);E.append((q[k],t[k]))
    T((w&0x7c000000)==0x14000000,26,0);T((w&0xff000010)==0x54000000,19,5);T((w&0x7e000000)==0x34000000,19,5);T((w&0x7e000000)==0x36000000,14,5)
    m=np.flatnonzero((w&0x9f000000)==0x10000000);v=w[m].astype('i8');im=((v>>5&0x7ffff)<<2)|(v>>29&3);im-=(im>>20)<<21;t=(m*4+im)//4;k=(t>=0)&(t<N);E.append((m[k],t[k]))
    m=np.flatnonzero((w&0x9f000000)==0x90000000);v=w[m].astype('i8');im=((v>>5&0x7ffff)<<2)|(v>>29&3);im-=(im>>20)<<21;pg=((m*4>>12)+im)<<12;rd=v&31;h0=(pg>=0)&(pg<N*4);m,pg,rd=m[h0],pg[h0],rd[h0]
    for k in range(1,80):
        j=np.minimum(m+k,N-1);h=((w[j]&0xffc00000)==0x91000000)&((w[j]>>5&31)==rd);t=(pg[h]+(w[j][h]>>10&0xfff).astype('i8'))//4;q=m[h];z=t<N;E.append((q[z],t[z]))
stop=((w0&0xfc000000)==0x14000000)|((w0&0xfffffc1f)==0xd65f0000)|((w0&0xfffffc1f)==0xd61f0000)|(w0==0)|((w0&0xffe0001f)==0xd4200000)
q=i[:-1][~stop[:-1]];E.append((q,q+1));edges(w0);edges(wb)
Tb,miss=J.tables(w0[:n0],O);E.append((np.array([k//4 for k in Tb.values()]),np.array([t//4 for t in Tb])))
# 解不出的 br：虛擬尾呼叫佔多數；只有前面 40 指令內讀過表（ldrb/ldrh/ldrsw 帶索引）的才危險 → 前後 3000 指令都當使用中的候選
dang=[]
for k in miss:
    k//=4;x=w0[max(0,k-40):k]
    if (((x&0xffe0ec00)==0x38606800)|((x&0xffe0ec00)==0x78606800)|((x&0xffe0ec00)==0xb8a06800)|((x&0xffe0ec00)==0xb8606800)).any():dang.append(k)
s=np.concatenate([e[0] for e in E]);d=np.concatenate([e[1] for e in E]);o=np.argsort(s,kind='stable');s,d=s[o],d[o];st=np.searchsorted(s,np.arange(N+1))
dat=np.frombuffer(O[0x2e84000:len(O)&~7],'<u8');roots.append((dat[(dat<N*4)&(dat%4==0)&(dat>=0x40)]//4).astype('i8'))
live=np.zeros(N,bool)
def go(f):
    f=np.unique(f);f=f[~live[f]];live[f]=True
    while len(f):
        a,b=st[f],st[f+1];c=b-a;tot=int(c.sum())
        if not tot:break
        ix=np.repeat(a-np.r_[0,np.cumsum(c)[:-1]],c)+np.arange(tot);t=np.unique(d[ix]);t=t[~live[t]];live[t]=True;f=t
go(np.concatenate(roots));print('使用中比例',round(live.mean(),4),'危險跳轉',len(dang))
ch=np.frombuffer(M[:N*4],'<u4')!=wb;dead=~live;g=np.flatnonzero(np.diff(np.r_[0,dead.astype('i1'),0]));R=[]
for a,b in zip(g[::2],g[1::2]):
    if (b-a)*4<MIN:continue
    used=int(ch[a:b].sum());near=[k for k in dang if a-3000<=k<b+200 and live[k]]
    R.append((int(b-a)*4,hex(a*4),hex(b*4),'已改',used*4,'附近危險跳轉',len(near),'開頭前一指令',hex(int(w0[a-1])),'全零',bool((w0[a:b]==0).all())))
R.sort(reverse=True)
for r in R[:40]:print(*r)
np.save('活碼.npy',live)
