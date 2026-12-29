from live import *;from dec import *;import pickle,re,time,runpy,sys;from PIL import Image;from multiprocessing import Pool
def w(rs):
    L=Live();c=(None,None)
    for r in rs:
        p=f'jpg/{r[9]}.jpg'
        if os.path.exists(p):continue
        try:
            if c[0]!=r[0]:c=(r[0],L.read(r[0]))
            im=Image.fromarray(flat(decode(c[1],r)))
            s=max(1,min(3,round(96/im.height+.3))) if im.height<96 else 1
            if s>1:im=im.resize((im.width*s,im.height*s),3)
            im.save(p,quality=88)
        except Exception as e:print(r[0],r[1],repr(e)[:80])
if __name__=='__main__':
    t=time.time();U=runpy.run_path('t3.py')['U'];V=[r for r in U.values() if r[4]!=69];V.sort();pickle.dump(V,open('uni.pkl','wb'))
    with Pool(8) as p:list(p.imap_unordered(w,[V[i:i+30] for i in range(0,len(V),30)]))
    F=sorted(os.listdir('jpg'));print(len(V),len(F),time.time()-t)
    for k in range(4):open(f'list{k}.txt','w').write('\n'.join('jpg/'+f for f in F[k::4]))
