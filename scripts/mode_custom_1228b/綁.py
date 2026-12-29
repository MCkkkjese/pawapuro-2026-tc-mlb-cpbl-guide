exec(open('燈圖.py').read().split("if __name__=='__main__'")[0])
import collections
for f in('原KOSH',f'燈備/NKOBE.CHK'):
    if f=='原KOSH':
        exec(open('base.py').read());B=J.Body(rd0([e for e in E if e[0]=='NKOSHIEN.CHK'][0]))
    else:B=SB(f)
    C=collections.defaultdict(list)
    for m in B.M['mats']:
        e=m['mesh']
        if not e or e['stride'] not in(60,64,68):continue
        L=[i for i in B.ids(m) if B.tdict(i)['fmt'] in(73,69)];v=vb(B,e)[3];u=v[:,28:32].copy().view('<f2').astype(float)
        C[tuple((i,B.T[i]['name'][-24:]) for i in L)].append((e['name'][e['name'].find('_p'):][:22],e['v_cnt'],u.min(0).round(2).tolist(),u.max(0).round(2).tolist(),np.median(u,0).round(3).tolist()))
    print('====',f)
    for k,v in C.items():print(k,len(v));[print('    ',x) for x in sorted(v,key=lambda x:-x[1])[:7]]
