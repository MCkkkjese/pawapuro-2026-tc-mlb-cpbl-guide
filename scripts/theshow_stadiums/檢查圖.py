"""python 檢查圖.py 槽碼 輸出名 [D|N] [鏡頭組]  把做好的檔案用遊戲同樣的讀法畫出來"""
import sys,os;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/../球場預覽']
import numpy as np,cv2,scene as SC
CAM=dict(遠=[('轉播',(0,7.5,24),(0,2,-60),34,1),('打者',(0,1.9,4.5),(0,3,-60),52,1),('高空',(0,75,70),(0,0,-55),60,0),('左外野',(18,3,-10),(-50,9,-95),50,1)],近=[('右外野',(-15,4,-20),(60,8,-110),48,1),('看本壘',(0,14,-118),(0,9,10),58,0),('三壘看台',(25,3,-40),(-60,12,5),58,0),('一壘看台',(-25,3,-40),(60,12,5),58,0)])
if __name__=='__main__':
    st,out,dn,grp=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4];b=open(f'{H}/輸出/{dn}{st}.CHK','rb').read();q=f'{H}/輸出/SPECT_{st}.CHK';s=SC.Scene(b,open(q,'rb').read() if os.path.exists(q) else None);s.night=dn=='N';R=[]
    for n,c,t,f,part in CAM[grp]:
        a=s.render(c,t,f,960,540,night=dn=='N',part=bool(part));R.append(a)
    cv2.imwrite(out,np.vstack([np.hstack(R[:2]),np.hstack(R[2:])])[...,::-1],[1,88])
