import sys;_b=sys.argv[1:];sys.argv=['x']
src=open('燈修.py').read().split("if __name__")[0];exec(src.replace("os.path.dirname(os.path.abspath(__file__))","'/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b'"))
os.chdir(Z);exec(open('base.py').read())
for s in _b:
    D=J.Body(rd0([e for e in E if e[0]=='D'+s+'.CHK'][0]));N=J.Body(rd0([e for e in E if e[0]=='N'+s+'.CHK'][0]))
    print(s,len(D.M['mats']),len(N.M['mats']),list(N.M['mats'][0].keys()),list((N.M['mats'][0]['mesh'] or {}).keys()))
    dn={}
    for m in D.M['mats']:
        e=m['mesh']
        if e:dn.setdefault((e['v_cnt'],e['i_cnt'],e['stride']),[]).append(m)
    k=0
    for m in sorted(N.M['mats'],key=lambda m:-(m['mesh'] or {'v_cnt':0})['v_cnt'])[:34]:
        e=m['mesh'];
        if not e:continue
        q=dn.get((e['v_cnt'],e['i_cnt'],e['stride']),[None])[0]
        try:
            a=N.img(N.ids(m)[0])[...,:3].mean((0,1)).round(0).tolist()
        except Exception as x:a=str(x)[:20]
        try:a2=D.img(D.ids(q)[0])[...,:3].mean((0,1)).round(0).tolist() if q else None
        except Exception as x:a2=str(x)[:20]
        V=vb(N,e);cv=V[3][:, :] if len(V)>3 else None
        print(e['name'][:34],e['v_cnt'],e['stride'],'夜圖',a,'日圖',a2,'張數',len(N.ids(m)),len(D.ids(q)) if q else None)
    print('== 每張圖')
    def inf(B,m):
        o=[]
        for i in B.ids(m):
            t=B.tdict(i)
            try:x=B.img(i);v=x.reshape(-1,x.shape[-1]).mean(0).round(0).astype(int).tolist()
            except Exception as z:v='?'
            o.append((t['w'],t['fmt'],v))
        return o
    for nm in('E_stand_c','E_GAIYA_R1','stand_2fc','bench_1st2'):
        for B,l in((D,'日'),(N,'夜')):
            m=[m for m in B.M['mats'] if m['mesh'] and nm in m['mesh']['name']]
            if m:
                e=m[0]['mesh'];o=open('/dev/null');raw=vb(B,e)[3];print(nm,l,inf(B,m[0]),'頂點色等',[ (j,raw[:,j:j+4].mean(0).round(0).astype(int).tolist()) for j in range(e['stride']-60+24,e['stride'],4)] if 0 else [raw[:,j:j+4].mean(0).round(0).astype(int).tolist() for j in range(0,raw.shape[1],4)])
    for B,l in((D,'日'),(N,'夜')):
        import collections;print(l,collections.Counter((e.split(b'\0')[0])[:0] for e in []))
