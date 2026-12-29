"""python 季賽選單場名.py：季賽主選單（PEN_MAIN_MENU）的球場名稱圖改成現在實際的球場 → ../TheShow球場/輸出/選單/PEN_MAIN_MENU.CHK（1227b；編號同 ST_NAME_NN）"""
import sys;sys.path[:0]=['.','../libs'];import numpy as np,cv2,etcpak,txlib;from obox import V;from dec import *;from live import Live;from PIL import Image,ImageDraw,ImageFont;from eng import FONTS
N={6:'波士頓芬威球場',7:'ZOZO海洋球場',8:'西武貝魯納巨蛋',12:'樂天行動最強公園宮城',13:'巴爾的摩金鶯球場',14:'克里夫蘭進步球場',15:'洛杉磯天使球場',16:'聖地牙哥沛可球場',18:'舊金山甲骨文球場',26:'密爾瓦基美國家庭球場',30:'亞特蘭大勇士球場',32:'匹茲堡 PNC 球場',37:'底特律聯信球場',38:'芝加哥瑞格利球場',39:'多倫多羅傑斯中心',40:'德州環球人壽球場',44:'明尼蘇達目標球場',47:'辛辛那提大美國球場',48:'堪薩斯考夫曼球場',49:'馬林魚 loanDepot 球場'}
b=bytearray(Live().read('PEN_MAIN_MENU.CHK'));n0=len(b);o=[];done=set()
for m,r in V.items():
    if r[0]!='PEN_MAIN_MENU.CHK' or 'studium_' not in r[1]:continue
    k=int(r[1].split('studium_')[1][:2]);old=decode(bytes(b),r)
    if k not in N:continue
    w,h=r[2:4];S=4;sz=36
    while True:
        f=ImageFont.truetype(FONTS['圓'][0],sz*S,index=FONTS['圓'][1]);x=f.getbbox(N[k],stroke_width=4*S)
        if x[2]-x[0]<=(w-24)*S and x[3]-x[1]<=45*S:break
        sz-=1
    def lay(sw):
        i=Image.new('L',(w*S,h*S));ImageDraw.Draw(i).text(((w*S-x[2]-x[0])/2,(h*S-x[3]-x[1])/2),N[k],font=f,fill=255);i=Image.fromarray(cv2.dilate(np.asarray(i),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*sw+1,)*2)));return np.asarray(i.resize((w,h),Image.LANCZOS)).astype(float)/255
    a,g=lay(4*S),lay(2);im=np.zeros((h,w,4));im[...,:3]=(22+(238-22)*g)[...,None];im[...,3]=a*255;im=im.clip(0,255).round().astype(np.uint8)
    bl=etcpak.compress_bc7(im.tobytes(),w,h);wb=(w+3)//4*16;hb=(h+3)//4;q=txlib.swizzle(np.frombuffer(bl,np.uint8).reshape(hb,wb),wb,hb,1<<r[6],r[5]);assert len(q)==r[5];b[r[7]:r[7]+r[5]]=q;done.add(k)
    o.append(np.hstack([flat(old),flat(decode(bytes(b),r))]))
assert len(b)==n0;print('改',sorted(done),'缺',sorted(set(N)-done))
open('../TheShow球場/輸出/選單/PEN_MAIN_MENU.CHK','wb').write(b)
c=(len(o)+1)//2;o+=[o[0]*0]*(2*c-len(o));cv2.imwrite(sys.argv[1],np.hstack([np.vstack(o[:c]),np.vstack(o[c:])])[...,::-1])
