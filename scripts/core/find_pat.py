import sys,json,multiprocessing as mp,zlib
sys.path.insert(0,'.')
import rdblib
WORDS=['チャンピオンシップ','ホームランアタック','マイ選手リーグ','対決！レジェンドバトル','栄冠ナイン','オフライン','タイトルに戻る','リーガル＆プライバシー']
PATS={}
for w in WORDS:
    for enc in ('utf-8','utf-16-le','utf-16-be','cp932','euc-jp'):
        try: PATS[(w,enc)]=w.encode(enc)
        except: pass
def init():
    global R; R=rdblib.RdiIndex()
def work(i):
    n=R.names[i]
    try:_,b=R.read_chk(n)
    except Exception as e: return []
    out=[]
    for (w,enc),p in PATS.items():
        if len(p)>=6:
            k=b.find(p)
            while k!=-1 and len(out)<50:
                out.append((n,w,enc,k)); k=b.find(p,k+1)
    return out
if __name__=='__main__':
    r=rdblib.RdiIndex()
    todo=[i for i,(v,d,f) in enumerate(r.entries) if f in(0,0x20) and d<=64<<20]
    res=[]
    with mp.Pool(10,initializer=init) as p:
        for o in p.imap_unordered(work,todo,chunksize=8): res+=o
    json.dump(res,open('find_pat.json','w'),ensure_ascii=False)
    import collections
    print(len(res)); print(collections.Counter((a,c) for _,a,c,_ in res).most_common(60))
    for x in res:
        if x[2]!='utf-8': print(x)
