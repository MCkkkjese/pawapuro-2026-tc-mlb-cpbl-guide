"""把 new/、out/ 的繁中圖編回 CHK（只重編有改到的 4x4 區塊）→ stage/<CHK>.z（壓縮後）＋stage.json。不碰遊戲檔。"""
import live,os,sys,glob,json,pickle,zlib,hashlib,shutil,numpy as np,etcpak,txlib
from live import Live;from dec import decode;from multiprocessing import Pool
tx=[r for r in pickle.load(open('tex.pkl','rb')) if len(r)>=10]
def plan():
    from work import V
    src={p[4:-4]:p for p in glob.glob('new/*.npy') if not V[p[4:-4]][0].startswith('COL_IMG')}
    nk={os.path.basename(p)[:-4]+'.CHK':p for p in glob.glob('out/CSN[AB]*.npy')}
    G={}
    for r in tx:
        p=nk.get(r[0]) if r[0] in nk else src.get(r[9])
        if p and r[4] in(75,36,66,0,255,17,2,6):G.setdefault(r[0],[]).append((r,p))
    return G
def enc(a,b,r,raw):
    w,h,f,bl,bh=r[2:7];g=1<<bh
    if f in(75,36,66):
        bs=8 if f==66 else 16;wb=(w+3)//4;hb=(h+3)//4;lin=np.array(txlib.unswizzle(raw,wb*bs,hb,g))
        pd=lambda x:np.pad(x,((0,hb*4-h),(0,wb*4-w),(0,0)),'edge')
        A,B=pd(a),pd(b);ch=(A!=B).any(2).reshape(hb,4,wb,4).any((1,3))
        c={75:etcpak.compress_bc7,36:etcpak.compress_bc3,66:etcpak.compress_bc1}[f](np.ascontiguousarray(B).tobytes(),wb*4,hb*4)
        n=np.frombuffer(c,np.uint8).reshape(hb,wb,bs);L=lin.reshape(hb,wb,bs);L[ch]=n[ch];lin=L.reshape(hb,wb*bs);wbytes,rows=wb*bs,hb
    elif f in(0,255):lin=b.reshape(h,w*4);wbytes,rows=w*4,h
    else:
        q=((b.astype(int)+8)//17).clip(0,15);lin=(q[...,0]|q[...,1]<<4|q[...,2]<<8|q[...,3]<<12).astype('<u2').view(np.uint8).reshape(h,w*2);wbytes,rows=w*2,h
    new=np.frombuffer(txlib.swizzle(lin,wbytes,rows,g,bl),np.uint8).copy();mask=np.frombuffer(txlib.swizzle(np.ones_like(lin),wbytes,rows,g,bl),np.uint8)>0
    o=np.frombuffer(raw,np.uint8);new[~mask]=o[~mask];return new.tobytes()
def one(a):
    k,ls=a;L=Live();old=L.read(k);body=bytearray(old);w=[];
    for r,p in ls:
        s=bytes(old[r[7]:r[7]+r[5]])
        A=decode(old,r);B=np.load(p)
        if A.shape!=B.shape:w.append(('尺寸',r[1]));continue
        n=enc(A,B,r,s);body[r[7]:r[7]+r[5]]=n;D=decode(bytes(body),r).astype(int);v=(B[...,3]>40)
        e=float(np.abs(D-B)[...,:3][v].mean()) if v.any() else 0;ea=float(np.abs(D-B)[...,3].mean())
        if e>7 or ea>5:w.append((r[1],r[4],round(e,1),round(ea,1)))
    assert len(body)==len(old)
    if bytes(body)==old:return k,0,0,None,w
    z=zlib.compress(bytes(body),6);open(f'stage/{k}.z','wb').write(z)
    return k,len(z),len(body),hashlib.md5(old).hexdigest(),w
if __name__=='__main__':
    shutil.rmtree('stage',ignore_errors=True);os.makedirs('stage');G=plan()
    with Pool(8) as p:R=p.map(one,list(G.items()),chunksize=4)
    json.dump({r[0]:[r[2],r[3]] for r in R if r[1]},open('stage.json','w'))
    print('CHK',len(G),'有改',sum(r[1]>0 for r in R),'MB',round(sum(r[1] for r in R)/1e6),'貼圖',sum(map(len,G.values())));W=[(r[0],r[4]) for r in R if r[4]];print('警告',len(W),W[:15])
    print(sorted([(r[1]//1000000,r[0]) for r in R])[-12:])
