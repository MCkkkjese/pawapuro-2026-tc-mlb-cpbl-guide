exec(open('解燈.py').read().split("\nif __name__")[0]);exec(open('base.py').read())
def hdr(b):
    """BC6H 區塊的基準端點 → RGB 浮點（平坦區塊等於該色）"""
    x=int.from_bytes(bytes(b),'little');m=x&3;n=0;top=0
    if m==0:n=10
    elif m==1:n=7
    else:
        m=x&31;n={2:11,6:11,10:11,14:9,18:8,22:8,26:8,30:6,3:10,7:11,11:12,15:16}.get(m,0)
    if not n:return None
    q=[x>>o&((1<<min(n,10))-1) for o in(5,15,25)]
    if n==11:
        p={2:(40,50,60),6:(39,50,59),10:(39,49,60),7:(44,54,64)}[m];q=[v|(x>>k&1)<<10 for v,k in zip(q,p)]
    if n==12:q=[v|(x>>k+1&1)<<10|(x>>k&1)<<11 for v,k in zip(q,(43,53,63))]
    if n==16:q=[v|sum((x>>(k+5-j)&1)<<(10+j) for j in range(6)) for v,k in zip(q,(39,49,59))]
    o=[]
    for v in q:u=v if n==16 else 0 if v==0 else 0xffff if v==(1<<n)-1 else ((v<<16)+0x8000)>>n;o.append(float(np.uint16(u*31>>6).view(np.float16)))
    return o
def ground(B,nm):
    i=[i for i,t in B.T.items() if 'lm_ground_ngt' in t['name']][0];j=[i for i,t in B.T.items() if 'ls_ground_ngt' in t['name']][0]
    d,w,h=lin(B,i);D=np.frombuffer(d,'u1').reshape(h//4,w//4,16);V=np.full((h//4,w//4),np.nan)
    for y in range(h//4):
        for x in range(w//4):
            q=hdr(D[y,x]);V[y,x]=np.mean(q) if q else np.nan
    l8=lm(B,i,'bc6')[...,0];s8=lm(B,j,'bc4')[...,0];P_=[];U=[];
    for m in B.M['mats']:
        e=m['mesh']
        if not e or '_p01_' not in e['name'] or not any('lm_ground' in B.T[k]['name'] for k in B.ids(m)):continue
        v=vb(B,e)[3];p=v[:,:12].copy().view('<f4').astype(float)
        if p[:,1].max()<-50:continue
        P_.append(p);U.append(v[:,28:32].copy().view('<f2').astype(float))
    P_=np.concatenate(P_);U=np.concatenate(U);y=(U[:,1]*(h//4)).astype(int).clip(0,h//4-1);x=(U[:,0]*(w//4)).astype(int).clip(0,w//4-1);v=V[y,x];sv=s8[(U[:,1]*s8.shape[0]).astype(int).clip(0,s8.shape[0]-1),(U[:,0]*s8.shape[1]).astype(int).clip(0,s8.shape[1]-1)]
    R=np.hypot(P_[:,0],P_[:,2]+18);o=[]
    for a,b in((0,25),(25,45),(45,70),(70,95),(95,130)):
        k=(R>=a)&(R<b);o.append((round(float(np.nanmedian(v[k])),2),round(float(np.nanpercentile(v[k],5)),2),int(np.median(sv[k])))if k.sum()>3 and np.isfinite(v[k]).any() else None)
    print(nm,'可解比例',round(float(np.isfinite(V).mean()),2),'依離投手丘距離(中位,最暗5%,ls):',o,flush=True)
for s in('KOSHIEN','JINGU','YOKOHAMA','CHIBA','MIYAGI','HIROSHIMA'):ground(J.Body(rd0([e for e in E if e[0]=='N'+s+'.CHK'][0])),s)
for c in('KC','BOS','CLE','LAD','SEA','CIN','SF'):ground(SB(f'燈備/N{ST[c][0]}.CHK'),c)
