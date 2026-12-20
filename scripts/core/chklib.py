"""CHK 容器解析（依 KR 專案 ARCHITECTURE.md §4）：列出 chunk 與 NX SUR 貼圖"""
import struct

def parse(body):
    assert body[:4]==b'CHK ', body[:8]
    info_off,start_off,count=struct.unpack_from('<III',body,16)
    sizes=list(struct.unpack_from(f'<{count}I',body,28))
    # chunks live in [info_off, start_off)
    chunks=[];p=info_off
    while p<start_off:
        tot=struct.unpack_from('<I',body,p+8)[0]
        ctype=body[p+16:p+24]
        if tot<16: break
        chunks.append((p,tot,ctype)); p+=tot
    return dict(info_off=info_off,start_off=start_off,count=count,sizes=sizes,chunks=chunks)

def textures(body):
    P=parse(body);out=[]
    for p,tot,ct in P['chunks']:
        if ct==b'NX  SUR ':
            name=body[p+32:p+64].split(b'\0')[0].decode('ascii','replace')
            w,h=struct.unpack_from('<II',body,p+64)
            fmt=body[p+0x54]; blob=struct.unpack_from('<I',body,p+0x70)[0]; bh=struct.unpack_from('<I',body,p+0xDC)[0]
            out.append(dict(chunk=p,total=tot,name=name,w=w,h=h,fmt=fmt,blob=blob,bh=bh))
    return P,out
