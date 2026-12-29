import live;import numpy as np,texture2ddecoder as td,txlib
def decode(body,r):
    """r=(chk,name,w,h,fmt,blob,bh,off,chunk,md5) → RGBA"""
    w,h,f,bl,bh,off=r[2:8];raw=body[off:off+bl];g=1<<bh
    if f in(75,36,69,66,73,77):
        bs=8 if f==66 else 16;hb=(h+3)//4;wb=(w+3)//4*bs;lin=txlib.unswizzle(raw,wb,hb,g).tobytes()
        fn={75:td.decode_bc7,77:td.decode_bc7,36:td.decode_bc3,69:td.decode_bc3,66:td.decode_bc1,73:td.decode_bc3}[f]
        return np.frombuffer(fn(lin,w,h),np.uint8).reshape(h,w,4)[:,:,[2,1,0,3]].copy()
    bpp=4 if f in(0,255) else 2;lin=txlib.unswizzle(raw,w*bpp,h,g)
    if bpp==4:return lin.reshape(h,w,4).copy()
    v=np.ascontiguousarray(lin).view('<u2').reshape(h,w)
    return np.stack([(v>>s&15)*17 for s in(0,4,8,12)],2).astype(np.uint8)
def flat(a):
    """透明底 → 依內容亮度選對比底色"""
    al=a[...,3:].astype(float)/255;m=al[...,0]>.6
    L=(a[...,:3]@[.299,.587,.114]);l=L[m].mean() if m.any() else 128
    bg=40. if l>128 else 235.
    return (a[...,:3]*al+bg*(1-al)).astype(np.uint8)
