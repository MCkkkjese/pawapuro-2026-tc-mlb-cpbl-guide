import sys,struct,re;i0,n0=int(sys.argv[1]),int(sys.argv[2]);exec(open('base.py').read())
P=[struct.pack('<3f',149.,0,-7.),struct.pack('<3f',-149.,0,-7.),struct.pack('<2f',149.,-7.),struct.pack('<3h',149,0,-7)]
t0=time.time();k=0
S=[e for e in E if not re.match(rb'x' if isinstance(E[0][0],bytes) else 'D2D|PEN|.*TEX',e[0])]
for e in S[i0::n0]:
    try:b=rd0(e)
    except Exception:continue
    k+=1
    for p in P[:3]:
        j=b.find(p)
        if j>=0:print(e[0],hex(j),b.count(p),len(b),P.index(p),flush=True)
print('完',i0,k,round(time.time()-t0),flush=True)
