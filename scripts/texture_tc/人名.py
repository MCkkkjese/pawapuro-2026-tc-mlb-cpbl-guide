import os,json,re,sys,numpy as np,cv2,glob
import live;from live import Live;from dec import *;from obox import V;from eng import replace,render,mk,stamp;from PIL import Image
from multiprocessing import Pool
Z=os.path.dirname(os.path.abspath(__file__))+'/ssc_ocr/';N={}
for l in open('人名對照.txt'):
    if '=' in l:
        i=l.index('=') if not l.startswith('大西ハ') else l.index('筋金=')+2;N[l[:i]]=l[i+1:].strip()
O={}
for k in range(4):
    for l in open(Z+f'o{k}.jsonl'):
        d=json.loads(l);O[d['f'].split('/')[-1].split('.')[0]]=d['t']
SH={}
def kan(t):
    return ''.join(SH.get(c,c) for c in t)
import opencc_t
MAN={};KANA='091b4b 33ea36 369160 3c1934 3f4e9d 410339 56e02e 6f3ac4 753c3a 75e348 8667f2 978670 9911b6 a50640 b16852 bc8538 cee592 d17696 e27ae7 e60ae7 ebb5a3 f9a09c'.split()
if os.path.exists('人名圖.txt'):
    for l in open('人名圖.txt'):
        if '|' in l:MAN[l.split('|')[0]]=l.strip().split('|')[1]
def job(m):
  try:return job_(m)
  except Exception as e:return m,[f'!{m[:6]} {e!r}'],0
def job_(m):
    r=V[m];L=Live();ts=O.get(m,[]);log=[]
    if r[0].startswith('SSC'):
        if len(ts)<20:
            if os.path.exists(f'new/{m}.npy'):os.remove(f'new/{m}.npy')
            return m,log,0
        b=np.load(Z+m+'.npy')
        for t in ts:
            s=t[0].replace(' ','');x=N.get(s) or (opencc_t.c(s) if not re.search('[ぁ-んァ-ヶ]',s) else None)
            if not x:log.append(s);continue
            if x==s:continue
            x0,y0,x1,y1=[int(v) for v in t[2:6]];x=gap(b[y0:y1,x0:x1],x,s);pad=3;q=b[max(0,y0-pad):y1+pad,max(0,x0-pad):x1+pad];al=q[...,3]>90;ys=np.where(al.any(1))[0]
            if not len(ys):continue
            cx=(x0+x1)/2;cy=max(0,y0-pad)+(ys[0]+ys[-1])/2;h=min(34,ys[-1]-ys[0]+1);q[:]=0
            stamp(b,(cx,cy),x,mk([255,255,255],[]),h,max(x1-x0,250),font_='細圓',weight=.012)
    else:
        a=decode(L.read(r[0]),r);b=a.copy();big=[t for t in ts if not re.fullmatch('[ぁ-んー] ?|[ぁ-んー ！」】【]+',t[0]) or (t[5]-t[3])/2>42]
        al=a[...,3]>90;ys=np.where(al.any(1))[0]
        if not len(ys):return m,log,0
        if m[:6] in MAN:big=[['?',1,*[v*2 for v in (np.where(al.any(0))[0][0],ys[0] if ys[0]>=27 else 33,np.where(al.any(0))[0][-1],ys[-1])],0]]
        if not big:log.append('#'+m[:6])
        if big:
            t=max(big,key=lambda t:(t[4]-t[2])*(t[5]-t[3]));y0=int(t[3]/2);s=t[0].replace(' ','');kana=[u for u in ts if u is not t and u[3]<t[3]]
            x=N.get(s) or (opencc_t.c(s) if not re.search('[ぁ-んァ-ヶ]',s) else None)
            x=MAN.get(m[:6],x);name=t[2]/2>60
            if name and not re.search('[ぁ-んァ-ヶ?]',s):x=s
            f=a.copy()
            if name and m[:6] in MAN and m[:6] not in KANA:x=s
            if name and ys[0]<27:f[:31]=0
            if x and x!=s:
                g=f[...,3]>90;yy=np.where(g.any(1))[0];xx=np.where(g.any(0))[0];x=gap(f[int(t[3]/2)+2:int(t[5]/2),int(t[2]/2):int(t[4]/2)],x,s);w=7 if name else 4;H=yy[-1]-yy[0]+1-2*w
                b[:]=0;W_=xx[-1]-xx[0]+1
                stamp(b,((xx[0]+xx[-1])/2,(yy[0]+yy[-1])/2) if name else (xx[0],(yy[0]+yy[-1])/2),x,mk([20,42,88],[([255,255,255],w-2),([10,14,24],2)]),H*.96,max(W_,430 if name else 300),font_='黑',shear=.17,align='c' if name else 'l')
            else:b=f
            if not x:log.append('#'+m[:6])
    if (b!=0).any():np.save(f'new/{m}.npy',b)
    return m,log,1
def gap(c,x,s):
    """原圖姓名之間有空格 → 譯名同位置補空格"""
    if ' ' in x or len(x)!=len(s) or re.search('[ぁ-んァ-ヶ]',s):return x
    k=c[...,3].max(0)<60;best=(0,0);i=0;W=len(k)
    while i<W:
        if k[i]:
            j=i
            while j<W and k[j]:j+=1
            if i>5 and j<W-5 and j-i>best[0]:best=(j-i,(i+j)/2)
            i=j
        else:i+=1
    if best[0]<c.shape[0]*.2:return x
    n=min(max(1,round(best[1]/W*len(x))),len(x)-1);return x[:n]+' '+x[n:]
def h0(t):return (t[5]-t[3])/2
if __name__=='__main__':
    ms=[m for m,r in V.items() if r[0].startswith(('SSC_BASE_SC','FES_BOOK_NAME'))]
    with Pool(8) as p:R=p.map(job,ms,chunksize=8)
    for m,r in V.items():
        if r[0]=='FES_SSCBASE.CHK' and r[3]>=512:np.save(f'new/{m}.npy',np.zeros((r[3],r[2],4),np.uint8))
    print(len(R),sorted({l for x in R for l in x[1]}))
