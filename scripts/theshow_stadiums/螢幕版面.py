"""The Show 球場大螢幕版面（SCOREBOARD/*.NSW）解析與繪製"""
import struct,sys,numpy as np
from romfs import read,IDX
TY={0x18:'rect',0x0f:'group',0x22:'text',0x1d:'list',0x13:'image',0x1e:'x1e'}
def screens(b):
    n=struct.unpack_from('<I',b,32)[0];o=struct.unpack_from('<I',b,40)[0];return [(struct.unpack_from('<I',b,o+i*16)[0],struct.unpack_from('<I',b,o+i*16+8)[0]) for i in range(n)]
def names(b):
    n=struct.unpack_from('<I',b,16)[0];D={}
    for i in range(n):
        h,_,o,_=struct.unpack_from('<4I',b,32+16*i);e=b.find(b'\0',o);D[h]=b[o:e].decode('utf8','replace')
    return D
def isnode(b,o):
    if o+0x50>len(b):return False
    f=struct.unpack_from('<10I',b,o);return f[8]&0xffff000f in(0x00800005,0x0080000d,0x0080000f,0x00800000,0x00800007) and f[9]&0xffff==0x80 and ((f[9]>>16)&255) in TY
def node(b,o,end):
    c,x,y,z,w,h=struct.unpack_from('<I5f',b,o);f=struct.unpack_from('<20I',b,o);n=dict(o=o,c=c,x=x,y=y,w=w,h=h,t=(f[9]>>16)&255,fl=f[9]>>24,f=f,kids=[],cnt=0,tex=0,s=0);t=n['t']
    if t==0x22:n['f']=f=struct.unpack_from('<32I',b,o);n['s']=f[19];n['end']=o+0x80;return n
    if t==0x18:n['tex']=f[12];n['end']=o+0x50;return n
    p=o+0x50
    if t==0x0f:
        n['cnt']=f[19]&0x7f;e=end
    else:n['tex']=f[14] if t==0x13 else 0;n['end']=min(end,o+f[12]) if 0x50<f[12]<0x20000 else o+0x50;n['tpl']=None;return n
    while p<e and len(n['kids'])<n['cnt']:
        if isnode(b,p):k=node(b,p,e);n['kids'].append(k);p=max(k['end'],p+8)
        else:p+=8
    n['end']=p;return n
def dump(n,S,d=0,mx=99):
    print('  '*d+f"{TY[n['t']]} fl{n['fl']:02x} c{n['c']:08x} ({n['x']:.0f},{n['y']:.0f}) {n['w']:.0f}x{n['h']:.0f}",f"子{n['cnt']}/{len(n['kids'])}" if n['t']!=0x18 else '',S.get(n['tex'],hex(n['tex'])) if n['tex'] else '',repr(S.get(n['s'],hex(n['s']))) if n['s'] else '')
    if d<mx:
        for k in n['kids']:dump(k,S,d+1,mx)
def load(c):
    q=f'NSW/STADIUMS/{c}/SCOREBOARD/{c}.';b=read(q+'NSW');S=names(read(q+'LANG_EN'));R={}
    for h,o in screens(b):R[S.get(h,hex(h))]=node(b,o+0xa0,o+struct.unpack_from('<I',b,o+12)[0])
    return R,S,b
if __name__=='__main__':
    for c in sys.argv[2:]:
        R,S,b=load(c)
        for k,r in R.items():
            print('=====',c,k,int(r['w']),int(r['h']))
            if int(sys.argv[1]):dump(r,S,0,int(sys.argv[1]))
