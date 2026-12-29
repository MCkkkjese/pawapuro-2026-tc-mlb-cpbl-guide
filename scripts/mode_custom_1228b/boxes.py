import sys,numpy as np,cv2,json;sys.path.insert(0,'.')
import lgimg as g,txlib
def box(a,dx=9,dy=3):
  m=(a[...,3]>40).astype(np.uint8);d=cv2.dilate(m,np.ones((2*dy+1,2*dx+1),np.uint8));n,l=cv2.connectedComponents(d);o=[]
  for k in range(1,n):
    ys,xs=np.nonzero((l==k)&(m>0))
    if len(ys)>40:o.append((int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1))
  return sorted(o,key=lambda r:(r[1]//20,r[0]))
if __name__=='__main__':
  D={};im=[]
  for s in sys.argv[2:]:
    n,i=s.rsplit(':',1);b=g.L.read('PEN_'+n+'.CHK' if not n.startswith('=') else n[1:]+'.CHK');t,o=list(txlib.locate(b))[int(i)];a=g.dec(b,t,o);B=box(a);D[s]=B
    al=a[...,3:]/255.;q=(a[...,2::-1]*al+150*(1-al)).astype(np.uint8).copy()
    for k,r in enumerate(B):cv2.rectangle(q,r[:2],r[2:],(0,200,0),1);cv2.putText(q,str(k),(r[0],r[1]+14),0,.55,(255,0,255),2)
    y=min(q.shape[0],max([r[3] for r in B]+[10])+8);q=q[:y];k=min(1,900/q.shape[1]);q=cv2.resize(q,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);cv2.putText(q,s,(q.shape[1]-200,14),0,.5,(0,0,255),1);im.append(q)
    print(s,t['w'],t['h'],B)
  C=[[],[]];h=[0,0]
  for q in im:
    c=h.index(min(h));z=np.zeros((q.shape[0]+6,904,3),np.uint8);z[:q.shape[0],:q.shape[1]]=q;C[c].append(z);h[c]+=z.shape[0]
  M=max(h);C=[np.vstack(c+[np.zeros((M-x,904,3),np.uint8)]) if c else np.zeros((M,904,3),np.uint8) for c,x in zip(C,h)];cv2.imwrite(sys.argv[1],np.hstack(C))
