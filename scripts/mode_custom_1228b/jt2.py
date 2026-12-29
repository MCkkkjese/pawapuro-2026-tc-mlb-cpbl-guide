"""jt2.py [主程式] — 補 jt.py 的盲點：用「原廠未改寫」的 exefs/main 找跳轉表（模擬器改寫過的指令 jt.py 看不懂）。
列出：被我們改到的位元組裡，有哪些是 1) 查表跳轉目標 2) 從沒改到的程式直接跳進來的目標 3) 資料裡的函式指標。
借用程式空間後必跑，結果要跟基準一致。"""
import sys,struct,ctypes,os,numpy as np
H='/Volumes/威中Mac/實況野球2026';N='原廠text.npy'
def text():
    if os.path.exists(N):return np.load(N)
    d=open(H+'/模式測試/mac/exefs/main','rb').read();assert d[:4]==b'NSO0';fl=struct.unpack_from('<I',d,0xc)[0];fo,mo,sz=struct.unpack_from('<3I',d,0x10);assert mo==0
    if fl&1:
        c=d[fo:fo+struct.unpack_from('<I',d,0x60)[0]];L=ctypes.CDLL('/usr/lib/libcompression.dylib');o=ctypes.create_string_buffer(sz)
        L.compression_decode_buffer.restype=ctypes.c_size_t;L.compression_decode_buffer.argtypes=[ctypes.c_char_p,ctypes.c_size_t,ctypes.c_char_p,ctypes.c_size_t,ctypes.c_void_p,ctypes.c_int];n=L.compression_decode_buffer(o,sz,c,len(c),None,0x101);assert n==sz,(n,sz);b=o.raw
    else:b=d[fo:fo+sz]
    w=np.frombuffer(b[:sz&~3],'<u4');np.save(N,w);return w
def tables(w,O):
    nw=len(w);T={};miss=[]
    for k in np.flatnonzero((w&0xfffffc1f)==0xd61f0000):
        k=int(k);rn=int(w[k])>>5&31;add=None;lds=[];adr={}
        lo=max(0,k-60);cmpn=None
        for j in range(k-1,lo,-1):
            x=int(w[j]);rd=x&31
            if add is None:
                if (x&0xffe00000) in(0x8b000000,0x8b200000) or (x&0xff200000)==0x8b000000:
                    if rd==rn:add=(x>>5&31,x>>16&31,(x>>10&63) if (x&0xff200000)==0x8b000000 else (x>>10&7))
                if (x&0xffe0fc00)==0xf8607800 and rd==rn:add='abs';break
                continue
            if (x&0xffe0ec00) in(0x38606800,0x78606800,0xb8606800,0xb8a06800,0x38a06800,0x78a06800) and rd in add[:2]:lds.append((x&0xffe00000,x>>5&31,rd))
            if (x&0x9f000000)==0x10000000 and rd not in adr:
                im=((x>>5&0x7ffff)<<2)|(x>>29&3);im-=(im>>20)<<21;adr[rd]=j*4+im
            if cmpn is None and (x&0x7f80001f)==0x7100001f:cmpn=(x>>10&0xfff)+1
        if add is None or add=='abs' or not lds:miss.append(k*4);continue
        op,tb,vr=lds[0];base=add[0] if add[1]==vr else add[1]
        def res(r):
            if r in adr:return adr[r]
            ad=None;q=r
            for j in range(k-1,max(0,k-600),-1):
                x=int(w[j])
                if ad is None and (x&0xffc00000)==0x91000000 and x&31==q:ad=x>>10&0xfff;q=x>>5&31;continue
                if ad is not None and (x&0x9f000000)==0x90000000 and x&31==q:
                    im=((x>>5&0x7ffff)<<2)|(x>>29&3);im-=(im>>20)<<21;return ((j*4>>12)+im<<12)+ad
        t=res(tb);b=res(base)
        if t is None or b is None or t+4>len(O):miss.append(k*4);continue
        sz,fm={0x386:(1,'B'),0x786:(2,'H'),0xb86:(4,'i'),0xb8a:(4,'i'),0x38a:(1,'b'),0x78a:(2,'h')}[op>>20];sh=add[2] if add[1]==vr else 0
        for i in range(min(cmpn or 64,1024)):
            if t+i*sz+sz>len(O):break
            v=struct.unpack_from('<'+fm,O,t+i*sz)[0];g=b+(v<<sh)
            if not(0<=g<nw*4) or abs(g-k*4)>0x40000:
                if cmpn is None:break
                continue
            T.setdefault(g,k*4)
    return T,miss
def main():
    f=sys.argv[1] if len(sys.argv)>1 else 'out.bin';w=text();nw=len(w)
    O=open('../基底/main.patched.bin.before-1227b','rb').read();M=open(f,'rb').read()
    a=np.frombuffer(O[:nw*4],'<u4');b=np.frombuffer(M[:nw*4],'<u4');ch=a!=b
    T,miss=tables(w,O);print('查表跳轉目標',len(T),'解不出的跳轉',len(miss))
    # 改到的連續區段（隔 8 指令內算同段，長度>=6 指令才算借用空間）
    x=np.flatnonzero(ch);g=np.split(x,np.flatnonzero(np.diff(x)>8)+1);R=[(int(i[0]),int(i[-1])) for i in g if i[-1]-i[0]>=5]
    inr=np.zeros(nw,bool)
    for s,e in R:inr[s:e+1]=True
    i=np.arange(nw);E=[]
    def br(m,bits,sh):
        s=i[m];o=((w[m]>>sh)&((1<<bits)-1)).astype('i8');o=np.where(o>>(bits-1),o-(1<<bits),o);t=s+o;ok=(t>=0)&(t<nw);s,t=s[ok],t[ok];h=inr[t]&~inr[s]&~ch[s];E.extend(zip(s[h].tolist(),t[h].tolist()))
    br((w&0x7c000000)==0x14000000,26,0);br((w&0xff000010)==0x54000000,19,5);br((w&0x7e000000)==0x34000000,19,5);br((w&0x7e000000)==0x36000000,14,5)
    dat=np.frombuffer(O[0x2e84000:len(O)&~7],'<u8') if (0x2e84000%8==0) else None;pt=set((dat[(dat<nw*4)&(dat%4==0)&(dat>0x1000)]//4).tolist())
    tot=0
    for s,e in R:
        J=[(hex(t),hex(k)) for t,k in T.items() if s*4<=t<=e*4 and not inr[k//4]];D=[(hex(t*4),hex(q*4)) for q,t in E if s<=t<=e];P=[hex(p*4) for p in range(s,e+1) if p in pt]
        if J or D or P:tot+=1;print(f'{s*4:#x}-{e*4+4:#x} 查表 {J[:6]}{len(J)} 直接 {D[:4]}{len(D)} 指標 {P[:3]}{len(P)}')
    print('借用／改寫區段',len(R),'其中有外來入口',tot)
main()
