"""Tegra X1 block-linear 解/加扰 + BC7 貼圖定位（CHK NX SUR）"""
import numpy as np, struct
import chklib

def _addr(w_bytes, h_rows, bh):
    pitch=(w_bytes+63)//64*64
    xs=np.arange(pitch,dtype=np.uint64)[None,:]; ys=np.arange(h_rows,dtype=np.uint64)[:,None]
    gobs_w=pitch//64
    gob=(ys//(8*bh))*(512*bh*gobs_w)+(xs//64)*(512*bh)+((ys%(8*bh))//8)*512
    a=gob+((xs%64)//32)*256+((ys%8)//2)*64+((xs%32)//16)*32+(ys%2)*16+(xs%16)
    return a,pitch

def unswizzle(raw,w_bytes,h_rows,bh):
    a,pitch=_addr(w_bytes,h_rows,bh)
    src=np.frombuffer(raw,dtype=np.uint8)
    out=np.zeros((h_rows,pitch),dtype=np.uint8)
    m=a<len(src)
    out[m]=src[a[m].astype(np.int64)]
    return out[:, :w_bytes]

def swizzle(lin,w_bytes,h_rows,bh,total):
    a,pitch=_addr(w_bytes,h_rows,bh)
    dst=np.zeros(total,dtype=np.uint8)
    pad=np.zeros((h_rows,pitch),dtype=np.uint8); pad[:,:w_bytes]=lin
    m=np.zeros((h_rows,pitch),bool); m[:,:w_bytes]=True
    dst[a[m].astype(np.int64)]=pad[m]
    return dst.tobytes()

def locate(body):
    """→ [(texture dict, blob_offset)]  依序在 sizes[] 裡匹配 blob 大小"""
    P,T=chklib.textures(body)
    sizes=P['sizes'];start=P['start_off']
    offs=[];acc=start
    for s in sizes:
        offs.append(acc);acc+=s
    j=0;res=[]
    for t in T:
        while j<len(sizes) and sizes[j]!=t['blob']: j+=1
        if j>=len(sizes): raise ValueError('no match '+t['name'])
        res.append((t,offs[j]));j+=1
    return res

def decode_bc7(body,t,off):
    import texture2ddecoder as td
    wb=((t['w']+3)//4)*16; hb=(t['h']+3)//4
    lin=unswizzle(body[off:off+t['blob']],wb,hb,1<<t['bh'])
    rgba=td.decode_bc7(lin.tobytes(),t['w'],t['h'])  # BGRA
    arr=np.frombuffer(rgba,dtype=np.uint8).reshape(t['h'],t['w'],4)[:,:,[2,1,0,3]]
    return arr
