"""CROWD_*.MOD → 每排座位：起點、步長、座位數、椅子款式；seats() 給逐席座標"""
import numpy as np,struct,cv2,colorsys
from romfs import read,IDX;from model26 import chunks;import tex26 as T
def rows(code):
    p=f'NSW/STADIUMS/{code}/CROWD_NIGHT.MOD'
    if p not in IDX:p=[q for q in IDX if q.startswith(f'NSW/STADIUMS/{code}/CROWD') and q.endswith('.MOD')][0]
    b=read(p);C={n:f for n,q,z,f in chunks(b)};g=lambda k,w:np.frombuffer(b,'<u4',struct.unpack_from('<I',b,C[k])[0]*w,C[k]+16).reshape(-1,w)
    S=g('VOIDCWDS',20);R=g('VOIDCWDR',32);f=R[:,:7].copy().view('<f4');n=S[:,16]&0xffff;tot=S[:,16]>>16
    sec=np.repeat(np.arange(len(S)),n)[:len(R)];cnt=R[:,3]&0xff
    return dict(sec=sec,p=f[:,:3],d=f[:,4:7],n=cnt.astype(int),chair=(S[sec,18]&255).astype(int),chk=(int(n.sum()),len(R),int(tot.sum()),int(cnt.sum()),struct.unpack_from('<I',b,C['VOIDCDLS'])[0]))
def color(code,k):
    """椅面主色：取貼圖裡最大塊、有飽和度的顏色"""
    p=f'NSW/STADIUMS/{code}/CROWD/CHAIRS/CHAIR_{k}-COLOR.TEX'
    if p not in IDX:p=f'NSW/STADIUMS/COMMON/CROWD/CHAIRS/CHAIR_{k}-COLOR.TEX'
    if p not in IDX:return (70,80,95)
    b=read(p);a=T.image(b,T.entries(b)[0])[...,:3]
    if (code,k)==('BOS',0):a=a[50:115,185:250]
    if (code,k)==('BOS',1):a=a[165:245,45:155]
    v=cv2.GaussianBlur(a,(5,5),0).reshape(-1,3).astype(int);v=v[v.max(1)>25]
    if not len(v):return (30,40,40)
    q=v//24;u,i,c=np.unique(q,axis=0,return_inverse=True,return_counts=True);sat=np.array([(x.max()-x.min())/(x.max()+1) for x in u]);w=c*(.25+sat);return tuple(int(z) for z in np.median(v[i.ravel()==w.argmax()],axis=0))
def tile(c):
    """一張椅子的正面（上半椅背、下半椅面），可橫向重複"""
    a=np.zeros((128,64,4),np.uint8);k=lambda m:tuple(int(min(255,x*m)) for x in c)+(255,)
    cv2.rectangle(a,(5,4),(58,62),k(1),-1);cv2.rectangle(a,(5,4),(58,10),k(1.2),-1);cv2.rectangle(a,(5,50),(58,62),k(.72),-1);cv2.rectangle(a,(4,66),(59,124),k(.92),-1);cv2.rectangle(a,(4,112),(59,124),k(1.15),-1);cv2.rectangle(a,(0,40),(4,127),k(.45),-1);return a
if __name__=='__main__':
    for c in 'BOS NYY LAA ARZ PHI ATL SEA LAD'.split():r=rows(c);print(c,'段排/排/段座/排座/座表',r['chk'],{k:(int(r['n'][r['chair']==k].sum()),color(c,k)) for k in set(r['chair'].tolist())})
