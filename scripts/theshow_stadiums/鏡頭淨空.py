"""python 鏡頭淨空.py 槽碼 輸出.jpg  本壘上空鏡頭：各高度畫面＋被高處構造物擋住的比例"""
import sys,os;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/../球場預覽']
import numpy as np,cv2,scene as SC
if __name__=='__main__':
    st,out=sys.argv[1:3];s=SC.Scene(open(f'{H}/輸出/D{st}.CHK','rb').read());R=[];V=s.V.reshape(-1,3,12)[...,1].max(1);w=[]
    for x in(-16,-8,0,8,16):
        for y,z in((15.4,18.9),(18,23),(22,28),(26,34),(30,40),(35,47),(40,54)):
            al,nm,idb,zb=s.render((x,y,z),(x*.4,0,-3),40,320,180,ss=1,raw=True);k=idb>=0;t=np.where(k,idb,0);b=k&(V[t]>8)&(zb<np.hypot(np.hypot(x*.6,y),z+3)*.93);w.append((round(float(b.mean()),3),x,y,z,s.names[np.bincount(s.mt[t[b]]).argmax()][-24:]+' '+s.tn[np.bincount(s.mt[t[b]]).argmax()][8:40] if b.any() else ''))
    w.sort(reverse=True);print('最嚴重',w[:8]);print('擋住>1% 的鏡頭',sum(q[0]>.01 for q in w),'/',len(w))
    for y,z in((15.4,18.9),(26,34),(35,47),(40,54)):R.append(s.render((0,y,z),(0,0,-6),40,800,450))
    cv2.imwrite(out,np.vstack([np.hstack(R[:2]),np.hstack(R[2:])])[...,::-1],[1,85])
