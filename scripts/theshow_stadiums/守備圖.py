"""python 守備圖.py CHK 輸出.jpg [觀眾檔]  用遊戲真實鏡頭出圖：跟球（左右邊線）、側邊、打者、休息室"""
import sys,os,json;from 守備鏡頭 import *;import cv2,環境 as E
def play(s,c,t,fov,ball=None,W=640,Hh=360,hide=True):
    c=np.asarray(c,float);V0,m0=s.V,s.mt
    if hide:   # 內野組觀眾一起藏
        i=[k for k,n in enumerate(s.names) if n=='觀眾']
        if i:
            from 注入 import outer
            q=V0.reshape(len(m0),3,-1)[...,:3].mean(1);k=~np.isin(m0,i)|outer(q);s.V,s.mt=np.ascontiguousarray(V0[k] if len(V0)==len(m0) else V0.reshape(len(m0),-1)[k]),np.ascontiguousarray(m0[k])
    a=s.render(c,t,fov,W,Hh,part=hide).copy();s.V,s.mt=V0,m0
    if ball is not None:
        f=np.subtract(t,c);f/=np.linalg.norm(f);r=np.cross(f,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,f);d=np.subtract(ball,c);k=Hh/2/np.tan(np.radians(fov)/2);z=d@f;cv2.circle(a,(int(W/2+d@r/z*k),int(Hh/2-d@u/z*k)),9,(255,40,40),2,cv2.LINE_AA)
    return a
def lab(a,t):
    from PIL import Image,ImageDraw,ImageFont;i=Image.fromarray(a);d=ImageDraw.Draw(i);f=ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',22);d.rectangle((0,0,d.textlength(t,f)+14,32),fill=(0,0,0));d.text((7,4),t,font=f,fill=(255,255,255));return np.array(i)
B={'左邊線深處':(-65,0,-65),'右邊線深處':(65,0,-65),'右邊線中段':(46,0,-46)}
def sheet(raw,sp,night=False):
    s=SC.Scene(raw,sp);s.night=night;o=[]
    for n,b in B.items():o.append(lab(play(s,(b[0],35,b[2]+53),(b[0],1,b[2]),23.,b),n+'（跟球鏡頭）'))
    b=(65,0,-65);o.append(lab(play(s,(24.46,13.05,19.98),b,500/np.linalg.norm(np.subtract(b,(24.46,13.05,19.98))),b),'右邊線（側邊鏡頭）'));o.append(lab(play(s,(0,2.6,7.5),(0,1.2,-40),40),'打擊視角'));o.append(lab(play(s,(0,9,16),(0,1,-45),36),'本壘後上方'))
    return s,np.vstack([np.hstack(o[:3]),np.hstack(o[3:])])
if __name__=='__main__':
    n=sys.argv[1];_,a=sheet(open(f'{H}/輸出/{n}.CHK','rb').read(),open(sys.argv[3] if len(sys.argv)>3 else f'{H}/輸出/SPECT_{n[1:]}.CHK','rb').read(),n[0]=='N');cv2.imwrite(sys.argv[2],a[...,::-1],[1,88])
