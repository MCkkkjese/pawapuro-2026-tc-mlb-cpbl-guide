"""每張改過的貼圖：找出中文畫到「原本完全透明」且離原字很遠的像素（＝超出原字範圍）。輸出超出最多的清單"""
import sys,os,json,pickle,glob,numpy as np,cv2;cv2.setNumThreads(1)
from live import Live;from dec import decode;from work import V;from multiprocessing import Pool
def f(p):
    m=p[4:-4];r=V[m];a=decode(Live().read(r[0]),r);b=np.load(p)
    if a.shape!=b.shape:return m,r[0],-1,0
    A,B=a[...,3]>40,b[...,3]>40
    if A.mean()>.9:return m,r[0],0,0
    ch=(a!=b).any(2)
    n=B&~A;d=cv2.distanceTransform((~A).astype(np.uint8),cv2.DIST_L2,3);far=n&(d>3.5)
    # 上下超出：每個改過的橫排，看新字墨水列是否多出原本沒有墨水的列
    ra,rb=A.any(1),B.any(1);rows=int((rb&~np.convolve(ra,[1,1,1],'same').astype(bool)).sum())
    return m,r[0],rows,int(far.sum())
if __name__=='__main__':
    with Pool(8) as q:R=q.map(f,sorted(glob.glob('new/*.npy')),chunksize=8)
    big=sorted([x for x in R if x[2]>=2],key=lambda x:-x[2]);print('貼圖',len(R),'；上下超出≥2px',len(big),big[:30]);print('多出墨水最多',sorted(R,key=lambda x:-x[3])[:30]);json.dump(R,open('尺寸.json','w'))
