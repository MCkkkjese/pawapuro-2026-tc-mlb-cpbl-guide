"""和整檔備份比：我們裝的檔案以外，每一筆索引與內容都必須逐位元組相同；另列出日職球場檔案"""
import sys,hashlib;sys.argv=['x','t','BOS,NYY,LAD,CHC,SF,ATL,PHI,NYM,SD,SEA,HOU,LAA,BAL,COL,ARZ,CLE,MIL,PIT,DET,TOR,TEX,MIN,STL,CIN,KC'];from 裝球場 import *
B=H+'/備份_整檔_1224i';_,_,a=rdi(B+'/RES00.RDI');_,_,b=rdi();fa=open(B+'/RES10.RDB','rb');fb=open(D+'/RES10.RDB','rb');A={e[0]:e for e in a};b_={e[0]:e for e in b};assert set(A)==set(b_)
ch=[n for n in A if n not in FILES and A[n]!=b_[n]];print('清單外索引改變',ch)
bad=[];jp=[];S=[s for s in segs(a,fa) if s[2] not in FILES]
for x,y,n,*_ in S:
    fa.seek(x);fb.seek(x);o=0;same=True
    while o<y-x:
        k=min(8<<20,y-x-o)
        if fa.read(k)!=fb.read(k):same=False;break
        o+=k
    if not same:bad.append(n)
OURS={v[0] for v in ST.values()}
print('比對',len(S),'筆 內容改變',bad);print('日職等未替換球場',sorted(n for _,_,n,*_ in S if n[:1] in'DN' and n[-4:]=='.CHK' and n[1:-4] not in OURS and any(n[1:-4]==q for q in 'TOKYO JINGU YOKOHAMA NAGOYA KOSHIEN HIROSHIMA SAPPORO MIYAGI SEIBU CHIBA OSAKA FUKUOKA NAMBA NISHINOMIYA'.split())))
print('光線組改了',sorted({n[4:6] for n in FILES if n[:3]=='SCN'}))
from 空位 import shift;print('開頭次方值',shift())
