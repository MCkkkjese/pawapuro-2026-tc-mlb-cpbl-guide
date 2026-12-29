import sys,struct;A=sys.argv[1:];sys.argv=['x'];from refs import *
for r in A:
    l,h=(int(x,16) for x in r.split('-'));print('==',r)
    for a in range(l,h,8):
        v=struct.unpack_from('<Q',b,a)[0]
        s=''
        if 0x2ef0000<v<0x53a0000:
            s=b[v:b.find(b'\0',v)][:140].decode('utf8','replace').replace('\n','/')
        print(hex(a),hex(v),s)
