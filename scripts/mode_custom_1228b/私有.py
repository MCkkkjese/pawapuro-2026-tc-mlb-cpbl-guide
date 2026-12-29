import ctypes,os,struct,sys
c=ctypes.CDLL(None,use_errno=True)
class AL(ctypes.Structure):_fields_=[('b',ctypes.c_ushort),('r',ctypes.c_ushort),('c',ctypes.c_uint32),('v',ctypes.c_uint32),('d',ctypes.c_uint32),('f',ctypes.c_uint32),('k',ctypes.c_uint32)]
def priv(p):
    a=AL(5,0,0,0,0,0,8);b=ctypes.create_string_buffer(64)
    if c.getattrlist(os.fsencode(p),ctypes.byref(a),b,64,0x20):return None
    return struct.unpack_from('<Q',b.raw,4)[0]
for d in sys.argv[1:]:
    t=q=0;n=0;new=0
    for r,_,F in (os.walk(d) if os.path.isdir(d) else [(os.path.dirname(d),[],[os.path.basename(d)])]):
        for f in F:
            p=os.path.join(r,f)
            if os.path.islink(p):continue
            s=os.lstat(p);t+=s.st_blocks*512;new=max(new,s.st_mtime);x=priv(p);q+=x if x is not None else 0;n+=1
    import time;print('%-34s %6.1fG 獨占 %6.1fG %6d檔 最後 %s'%(os.path.relpath(d,'/Volumes/威中Mac')[-44:],t/2**30,q/2**30,n,time.strftime('%m-%d %H:%M',time.localtime(new))))
