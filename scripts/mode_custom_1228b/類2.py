import pickle,numpy as np,struct,glob,re
M=open('ios/Tbak/main.patched.bin.new','rb').read();A=np.array([struct.unpack_from('<3f',M,0x42FAC78+24*k) for k in range(25)])
exec(open('base.py').read())
R={}
_r=rd0
def rd0(e):return open('原演出/DIGAMEOP.CHK','rb').read() if e[0]=='DIGAMEOP.CHK' else _r(e)
E=[e for e in E if e[0]!='DIGAMEOP.CHK']+[('DIGAMEOP.CHK',0,0,0)]
for e in E:
    if not re.match('DI[A-Z]',e[0]):continue
    try:b=rd0(e)
    except Exception:continue
    d=np.frombuffer(b,'<f4',len(b)//4)
    for a in range(0,len(d)-26*4):
        q=d[a:a+44].reshape(11,4)
        if not np.isfinite(q).all() or np.abs(q[:,1]).max()>150 or np.abs(q[:,[0,2]]).max()>900 or np.abs(q[:,3]).max()>361 or q[:,3].std()>40 and np.abs(np.cos(np.radians(q[:,3]))).std()>.4:continue
        if np.ptp(q[:,0])<30 or np.ptp(q[:,2])<30:continue
        x=np.corrcoef(q[:,0],A[:11,0])[0,1];z=np.corrcoef(q[:,2],A[:11,2])[0,1]
        if x>.55 and z>.55:R.setdefault((q.tobytes()),[]).append((e[0],a*4,round(x,2),round(z,2)))
out=[]
for k,l in sorted(R.items(),key=lambda t:t[1][0][:2]):
    n,o,x,z=l[0];b=rd0([e for e in E if e[0]==n][0]);q=np.frombuffer(b,'<f4',112,o).reshape(28,4) if o+448<=len(b) else None
    g={};[g.__setitem__(t[0],g.get(t[0],[])+[t[1]]) for t in l]
    out.append((q,g));dd=q[:11,[0,2]]-A[:11][:,[0,2]]
    print(len(out)-1,{a:len(v) for a,v in g.items()},hex(o),'相關',x,z,'位移',dd.mean(0).round(0),'散',dd.std(0).round(0),'高',round(float(q[:26,1].min()),1),round(float(q[:26,1].max()),1),'列0,6,15,22,25,27',[tuple(int(v) for v in q[i]) for i in(0,6,15,22,25,27)])
pickle.dump(out,open('cz/類2.pkl','wb'))
