"""python 細節圖.py CODE 輸出夾 [鏡頭編號,…]  同一鏡頭：左 The Show 原始模型、右 遊戲檔成品"""
import sys,os;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/../球場預覽']
import numpy as np,cv2,scene as SC,造球場 as M;from 場景26 import Show;from PIL import Image,ImageDraw,ImageFont
C=[('01 打者視角',(0,1.9,5),(0,5,-60),60),('02 中外野看本壘',(0,12,-115),(0,10,10),50),('03 本壘後方看台正面',(0,8,-30),(0,9,30),60),('04 本壘後方左半（三壘側）',(4,10,-22),(-22,9,22),55),('05 本壘後方右半（一壘側）',(-4,10,-22),(22,9,22),55),('06 本壘後方由上往下',(0,45,-15),(0,6,24),50),('07 三壘側休息區與上方看台',(-4,6,-22),(-32,4,-6),55),('08 一壘側休息區與上方看台',(4,6,-22),(32,4,-6),55),('09 三壘側看台延伸到外野',(12,9,-25),(-50,8,-45),62),('10 一壘側看台延伸到外野',(-12,9,-25),(50,8,-45),62),('11 左外野',(5,8,-50),(-55,8,-100),60),('12 中外野',(0,8,-45),(0,9,-130),60),('13 右外野',(-5,8,-50),(55,8,-100),60),('14 全場俯瞰（本壘後上空）',(0,95,85),(0,0,-45),60),('15 全場俯瞰（外野上空）',(0,85,-190),(0,5,-20),60),('16 護欄與場地交界（三壘側）',(-14,3,-12),(-34,.5,-24),50),('17 護欄與場地交界（一壘側）',(14,3,-12),(34,.5,-24),50),('18 遮雨棚／最上層（三壘側）',(10,20,-40),(-45,20,5),50),('19 遮雨棚／最上層（一壘側）',(-10,20,-40),(45,20,5),50)]
F=ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',30)
def main(c,out,only=None):
    os.makedirs(out,exist_ok=True);st='KOBE' if c=='BOS' else M.P[c][0];k='N' if c=='ARZ' else 'D';a=Show(c,log=0);b=SC.Scene(open(f'{H}/輸出/{k}{st}.CHK','rb').read(),open(f'{H}/輸出/SPECT_{st}.CHK','rb').read());b.night=k=='N'
    if k=='D':   # 離線畫的看台比實機暗；依實機截圖（1223g 芬威）把場地以外調亮
        gd={int(m[j]) for m,n in zip(b.mats,b.names) if '_p01_' in n for j in(0,1)}
        for i in range(len(b.keep)):
            if i not in gd:q=b.keep[i].reshape(-1,4);q[:,:3]=np.minimum(q[:,:3]*1.65,255).astype(np.uint8)
    for n,p,t,f in C:
        if only and n[:2] not in only:continue
        x,y=[s.render(p,t,f,1100,720,ss=2) if s is a else s.render(p,t,f,1100,720,ss=2,night=k=='N') for s in(a,b)];im=Image.fromarray(np.vstack([np.full((46,2210,3),20,np.uint8),np.hstack([x,np.full((720,10,3),255,np.uint8),y])]));d=ImageDraw.Draw(im);d.text((10,6),f'{c} {n}　左：The Show 原始模型',font=F,fill=(255,230,80));d.text((1120,6),'右：遊戲檔成品（離線繪製，非實機截圖）',font=F,fill=(120,230,255));im.save(f'{out}/{c}_{n.replace(" ","_").replace("／","、")}.jpg',quality=88)
if __name__=='__main__':main(sys.argv[1],sys.argv[2],sys.argv[3].split(',') if len(sys.argv)>3 else None)
