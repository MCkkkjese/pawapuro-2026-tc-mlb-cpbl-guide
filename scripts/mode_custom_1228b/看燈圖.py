exec(open('燈圖.py').read().split("if __name__=='__main__'")[0])
def rawlv(B,i):
    t=B.tdict(i);return t
for f in ('原KOSHIEN','燈備/NKOBE.CHK','燈備/NBOCCYAN.CHK'):
    if f[0]=='原':
        exec(open('base.py').read());B=J.Body(rd0([e for e in E if e[0]=='NKOSHIEN.CHK'][0]))
    else:B=SB(f)
    print('==',str(f)[:30])
    for i,t in B.T.items():
        if 'ngt' in t['name'] and ('lm_' in t['name'] or 'ls_' in t['name']):
            d=B.tdict(i);s='';
            s=len(B.gpu[t["slot"]])
            print(i,d['name'][-30:],d['w'],d['h'],d['fmt'],s)
