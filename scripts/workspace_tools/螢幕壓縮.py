import os,zlib,struct,hashlib,glob
from concurrent.futures import ProcessPoolExecutor
S='螢幕換完_25座';T='暫存_螢幕'
def pk(p):
    n=os.path.basename(p);t=f'{T}/{n}';b=open(p,'rb').read();m=hashlib.md5(b).hexdigest()
    if os.path.exists(t+'.md5') and open(t+'.md5').read()==m:return n,0,len(b)
    c=zlib.compress(b,6);hd=bytearray(32);hd[:len(n[:23])]=n.encode()[:23];struct.pack_into('<II',hd,0x18,len(c),0);s=bytes(hd)+c;open(t,'wb').write(s+b'\0'*(-len(s)%4));open(t+'.md5','w').write(m);return n,len(c),len(b)
if __name__=='__main__':
    os.makedirs(T,exist_ok=True);f=sorted(glob.glob(S+'/*.CHK'));assert len(f)==50
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(pk,f):print(*r,flush=True)
    print('壓縮完')
