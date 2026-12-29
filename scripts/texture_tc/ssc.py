import json,subprocess,os,re,pickle,sys,cv2
from live import Live;from dec import *;from obox import V;from PIL import Image
L=Live();Z='/Volumes/威中Mac/實況野球2026/工作區/ssc';os.makedirs(Z,exist_ok=True)
def clean(a):
    """清掉彩色假名注音"""
    b=a.copy();c=a[...,:3].astype(int);s=(c.max(2)-c.min(2)>70)&(a[...,3]>40);d=cv2.dilate(s.astype(np.uint8),np.ones((5,5),np.uint8),iterations=1)>0
    n,Lb,st,_=cv2.connectedComponentsWithStats((a[...,3]>40).astype(np.uint8),connectivity=4);sat=np.bincount(Lb.ravel(),s.ravel(),n);k=(sat/np.maximum(st[:,4],1)>.12);k[0]=False;q=k[Lb]
    m=q&d;m=cv2.morphologyEx(q.astype(np.uint8)&d.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))>0
    b[cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8))>0]=0;return b
if __name__=='__main__':
    for m,r in V.items():
        if r[0].startswith(('SSC_BASE_SC','FES_BOOK_NAME')):
            a=decode(L.read(r[0]),r)
            if r[0].startswith('SSC'):a=clean(a);np.save(f'{Z}/{m}.npy',a)
            al=a[...,3:].astype(float)/255;Image.fromarray((a[...,:3]*al+20*(1-al)).astype(np.uint8)).save(f'{Z}/{m}.png')
    print(len(os.listdir(Z)),{V[f[:-4]][2:4] for f in os.listdir(Z) if f.endswith('png')})
