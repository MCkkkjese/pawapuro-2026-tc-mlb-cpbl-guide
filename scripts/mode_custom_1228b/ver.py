import sys,os,json;H='/Volumes/威中Mac/實況野球2026/TheShow球場';sys.path[:0]=[H,H+'/../libs'];os.chdir(H);sys.argv=['x']
import 裝球場 as I,rdblib
T=os.path.abspath(H+'/../模式測試/mods/S2Arm_Stadium_Mod/romfs/cdvdroot');print('正式',I.D)
_,_,A=I.rdi(I.D+'/RES00.RDI');_,_,B=I.rdi(T+'/RES00.RDI');a={e[0]:e for e in A};b={e[0]:e for e in B};assert a.keys()==b.keys()
fa=open(I.D+'/RES10.RDB','rb');fb=open(T+'/RES10.RDB','rb');print('大小',os.path.getsize(fa.name),os.path.getsize(fb.name),os.path.getsize(I.D+'/RES00.RDI'),os.path.getsize(T+'/RES00.RDI'))
mv={n for n in a if a[n]!=b[n]};print('索引不同',len(mv))
S=I.segs(B,fb);assert all(s[3] for s in S),'表頭';S.sort();print('重疊',[(x[2],y[2]) for x,y in zip(S,S[1:]) if y[0]<x[1] and y[0]!=x[0]][:5])
df=set();n=0
for s in I.segs(A,fa):
    if s[2] in mv:continue
    fa.seek(s[0]);fb.seek(s[0]);l=s[1]-s[0]
    while l>0:
        k=min(l,1<<22);x=fa.read(k);n+=k;l-=k
        if x!=fb.read(k):df.add(s[2]);break
print('比對 MB',n/1e6);ch=mv|df
j=json.load(open(H+'/../libs/stamp_slot.json'));o=(j['sector']-rdblib.RES10_SECTOR_BASE)*0x200 if j['sector']>=rdblib.RES10_SECTOR_BASE else j['sector']*0x200
print('版本圖區撞到',[s[2] for s in S if s[0]<o+j['size'] and s[1]>o]);fa.seek(0);fb.seek(0);print('開頭1MB相同',fa.read(1<<20)==fb.read(1<<20))
src={}
for n in ch:
    src[n]=next((p for p in(f'輸出/{n}',f'輸出/光線/{n}',f'輸出/選單/{n}') if os.path.exists(p)),None)
bad=[n for n in ch if not src[n] or I.read(None,B,fb,n)!=open(src[n],'rb').read()];print('改動檔',len(ch),'內容不符成品：',bad)
exp={d+s[0]+'.CHK' for s in I.ST.values() for d in'DN'}|set(x for x in os.listdir('輸出/光線') if x.endswith('CHK'))|{'PEN_MAIN_MENU.CHK'};print('應改未改',sorted(n for n in exp-ch if I.read(None,B,fb,n)!=open(next(p for p in(f'輸出/{n}',f'輸出/光線/{n}',f'輸出/選單/{n}') if os.path.exists(p)),'rb').read()),'意外',sorted(ch-exp))
