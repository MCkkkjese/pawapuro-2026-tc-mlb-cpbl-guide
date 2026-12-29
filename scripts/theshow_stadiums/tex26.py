"""TX12NSW (.TEX) → RGBA numpy。entry 0x140：名稱、長寬、壓縮後大小、位移、格式；資料＝4 位元組塊長＋LZ4"""
import struct,ctypes,numpy as np,texture2ddecoder as td
import os
_l=ctypes.CDLL(os.path.dirname(os.path.abspath(__file__))+'/lz4h.dylib').lz4h;_l.restype=ctypes.c_long;_l.argtypes=[ctypes.c_char_p,ctypes.c_long,ctypes.c_void_p,ctypes.c_long,ctypes.c_long]
def unpack(b,n):
    """先當單一 LZ4 區塊；不行再當『4 位元組長度＋區塊』串接（後塊可引用前塊）"""
    d=ctypes.create_string_buffer(n);r=_l(b,len(b),d,0,n)
    if r==n:return d.raw[:n]
    p=o=0
    while p+4<=len(b) and o<n:
        z=struct.unpack_from('<I',b,p)[0];p+=4
        if z==0 or p+z>len(b):break
        r=_l(b[p:p+z],z,d,o,n);p+=z
        if r<0:break
        o=r
    return d.raw[:o]
def entries(t):
    n=struct.unpack_from('<I',t,0x14)[0];o=[]
    for i in range(n):
        e=0x30+i*0x140;w,h=struct.unpack_from('<HH',t,e+0x54)
        o.append(dict(i=i,name=t[e:e+64].split(b'\0')[0].decode('latin1'),w=w,h=h,mips=struct.unpack_from('<I',t,e+0x5c)[0],size=struct.unpack_from('<I',t,e+0xc0)[0],csize=struct.unpack_from('<I',t,e+0xc4)[0],off=struct.unpack_from('<I',t,e+0x124)[0],fmt=struct.unpack_from('<H',t,e+0x12c)[0],kind=struct.unpack_from('<H',t,e+0x12e)[0],avg=struct.unpack_from('<4f',t,e+0x110)))
    return o
def raw(t,e):
    b=t[e['off']:e['off']+e['csize']]
    if e['csize']>=e['size']:return b[:e['size']]
    return unpack(b,e['size'])
def offs(bw,bh,bs):
    H=1
    while H<16 and H*8<bh:H*=2
    gx=(bw*bs+63)//64;y,x=np.mgrid[0:bh,0:bw];X=x*bs;gy=y//(8*H)
    o=(gy*gx+X//64)*512*H+((y%(8*H))//8)*512;lx=X%64;ly=y%8
    o=o+((lx>>5)<<8|(ly>>1)<<6|(lx&16)<<1|(ly&1)<<4|(lx&15))
    return o
def untile(b,bw,bh,bs):
    """原檔可能少了尾端資料：缺的區塊改用同一列左側的有效區塊接續（不可把壞區塊送進解碼器，會當機或變洋紅）"""
    o=offs(bw,bh,bs);m=o+bs>len(b)
    if m.any():
        assert not m[0,0],'貼圖沒有資料'
        for y in range(bh):
            c=np.flatnonzero(m[y])
            if len(c):k=c[0];y_=y if k else y-1;o[y,k:]=o[y_,np.arange(k,bw)%k] if k else o[y_]
    a=np.frombuffer(b,np.uint8);return a[o[...,None]+np.arange(bs)].tobytes()
def bc1a(r,w,h):
    """BC1 帶鏤空：c0<=c1 時索引 3 為透明"""
    a=np.frombuffer(td.decode_bc1(r,w,h),np.uint8).reshape(h,w,4).copy();q=np.frombuffer(r,'<u2').reshape(-1,4)[:(w//4)*(h//4)];x=q[:,2].astype(np.uint32)|q[:,3].astype(np.uint32)<<16;t=(q[:,0]<=q[:,1])[:,None]&((x[:,None]>>(2*np.arange(16,dtype=np.uint32))&3)==3);a[...,3]=np.where(t.reshape(h//4,w//4,4,4).transpose(0,2,1,3).reshape(h,w),0,255);return a.tobytes()
F={5:(8,bc1a),13:(8,td.decode_bc1),7:(16,td.decode_bc3),89:(16,'astc6'),22:(16,td.decode_bc7)}
def image(t,e,dec=None):
    bs,d=dec or F[e['fmt']];w,h=e['w'],e['h'];q=6 if d=='astc6' else 4;bw,bh=(w+q-1)//q,(h+q-1)//q
    r=untile(raw(t,e),bw,bh,bs)
    if q==6:return np.frombuffer(td.decode_astc(r,w,h,6,6),np.uint8).reshape(h,w,4)[...,[2,1,0,3]].copy()
    return np.frombuffer(d(r,bw*4,bh*4),np.uint8).reshape(bh*4,bw*4,4)[:h,:w,[2,1,0,3]].copy()
