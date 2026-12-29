"""手工圖第二批（在 手工.py 之後跑）；一律從原圖開始畫"""
import pickle,cv2,numpy as np
from live import Live;from dec import decode;from eng import mk,stamp
tx={r[9]:r for r in pickle.load(open('tex.pkl','rb')) if len(r)>9};L=Live()
def edit(pre,fn):
    m=next(q for q in tx if q.startswith(pre));r=tx[m];a=decode(L.read(r[0]),r).copy();fn(a);np.save(f'new/{m}.npy',a);print(pre,r[0])
def cell(a,box,t,st,h,f='圓',al='c',**k):
    x0,y0,x1,y1=box;a[y0:y1,x0:x1]=0;stamp(a,((x0+x1)/2 if al=='c' else x0+1,(y0+y1)/2),t,st,h,x1-x0-2,f,align=al,**k)
W,Y,N=[255,255,255],[255,252,125],(0,52,82)
def hud(a):
    w,y=mk(W,[(N,4)]),mk(Y,[(N,4)])
    a[84:512,0:284]=0;a[84:136,284:512]=0;a[380:512,284:512]=0
    a0=[((4,86,300,134),'本局結束比賽',y),((314,86,398,134),'秒後',w),((398,86,494,134),'剩餘',w),((4,138,80,188),'再',w),((86,138,272,188),'分後最終局',w),
     ((4,192,272,238),'下次投球前',y),((4,236,272,282),'不能牽制',y),((4,288,80,334),'還可',w),((114,288,162,334),'次',w),((4,332,272,380),'牽制',w),
     ((8,384,330,434),'平手則進入突破僵局',w),((8,438,244,488),'突破僵局中',y),((252,438,506,488),'本局為最終局',w)]
    for (x0,y0,x1,y1),t,s in a0:stamp(a,(x0,(y0+y1)/2),t,s,36,x1-x0,'圓',align='l')
def keephud(a):
    o=a.copy();hud(a);b=(np.arange(512)[:,None]>136)&(np.arange(512)[:,None]<260)&(np.arange(512)[None]>=278);a[b]=o[b]
for p in('342c7a45','152a6b54'):edit(p,keephud)
C=[[255,253,225],[255,240,190],[255,215,110]]
def yen(a):cell(a,(30,452,78,502),'圓',mk(C,[((72,22,12),4)]),32);cell(a,(104,452,152,502),'圓',mk([[255,165,165],[245,70,80],[225,40,55]],[((95,10,18),4)]),32)
edit('0f28202c',yen)
def y2(a):
    s=mk([[255,250,215],[255,215,90],[245,140,25]],[((140,52,12),4)]);cell(a,(50,122,102,176),'萬',s,34);cell(a,(104,122,156,176),'圓',s,34)
edit('59ccea2d',y2)
def lg(a):
    m=np.zeros(a.shape[:2],np.uint8);m[32:55,17:48]=1;m&=((a[...,:3].min(2)>150)|(a[...,:3].max(2)<75)).astype(np.uint8);m=cv2.dilate(m,np.ones((3,3),np.uint8));m[:31]=0
    a[...,:3]=cv2.inpaint(a[...,:3].copy(),m,3,cv2.INPAINT_TELEA);stamp(a,(32,43.5),'學',mk(W,[((20,35,60),2)]),19,26,'圓')
edit('6f9c95a6',lg)
def go(a):
    q=(np.arange(256)[:,None]>118)&(a[...,0]>150)&(a[...,1]>130)&(a[...,2]<110);q=cv2.dilate(q.astype(np.uint8),np.ones((3,3),np.uint8))>0;q&=(np.arange(256)[:,None]>126);a[q,:3]=(16,26,40);a[q,3]=255
    stamp(a,(98,154),'外出',mk([255,240,20],[((16,26,40),6)]),44,170,'黑',shear=.12)
edit('ac3a950b',go)
def rep(a):cell(a,(0,0,330,100),'今日報告',mk([[150,225,250],[95,195,235],[65,165,215]],[((105,62,45),2),((255,255,255),8)]),58)
edit('08d034d7',rep)
edit('4eda0c71',lambda a:cell(a,(0,0,800,110),'命運的最終戰，對手竟然是！',mk([[255,255,255],[255,255,250],[240,235,205]],[((42,26,8),8)]),58,'黑'))
edit('71d4fb9c',lambda a:cell(a,(190,0,850,128),'例行賽',mk([[60,220,240],[150,245,225],[245,255,250],[250,225,250]],[((60,105,220),2),((42,58,165),6),((255,246,165),4)]),92,'黑',shear=.05))
def bar(t,col,x0,xe):
    def fn(a):
        al=a[:,30,3];top=next(i for i in range(64) if al[i]>200);dk=next(i for i in range(top+5,128) if a[i,30,:3].mean()<170);print('  bar',top,dk)
        fade=a[dk+6,:,3].astype(float);a[:top,x0:xe]=0
        a[top:dk,x0:xe,:3]=255;a[top:dk,x0:xe,3]=np.minimum(fade[x0:xe],255);a[dk:dk+4,x0:xe]=a[dk+5,x0:xe]
        stamp(a,(x0+4,(top+dk)/2-9),t,mk(list(col),[((255,255,255),4)]),54,600,'圓',align='l')
    return fn
edit('1db9ced1',bar('平行全明星隊',(62,84,108),122,1024));edit('cb87a7d6',bar('隊長光環',(38,62,108),122,1024))
def sysb(a):
    x0,x1=26,198;l=a[:,x0-2:x0].astype(float).mean(1);q=a[:,x1:x1+2].astype(float).mean(1);t=np.linspace(0,1,x1-x0)[None,:,None];a[:,x0:x1]=(l[:,None]*(1-t)+q[:,None]*t).round()
    stamp(a,(112,31),'系統',mk(W,[((45,110,225),3),((110,190,255),2)]),34,170,'黑',shear=.12)
edit('a15261f8',sysb)
edit('e98f7ba8',lambda a:(a.__setitem__((slice(62,128),slice(207,304)),0),stamp(a,(231,95),'萬',mk([0,0,0],[]),46,46,'圓'),stamp(a,(279,95),'圓',mk([0,0,0],[]),46,46,'圓')))
def nf(a):
    rows=[(29,['滑球','滑曲球','縱向滑球','噴射球']),(89,['高速滑球','D曲球','SFF','高速噴射球']),(149,['卡特球','彈指曲球','變速球','二縫線速球']),(208,['曲球','指叉球','圈指變速球','移動速球']),(266,['下墜曲球','掌心球','伸卡球','螺旋球']),(327,['慢速曲球','彈指球','高速伸卡球','伸卡二縫線']),(389,['強力曲球','D滑球','快速變速球','伸卡快叉球'])]
    a[:,0:384]=0
    for y,ts in rows:
        for i,t in enumerate(ts):
            x=47+i*95.5
            if len(t)>4:k=2 if t[2:] in('曲球','速球','變速球','噴射球','伸卡球','二縫線','快叉球') else 3;stamp(a,(x,y-13),t[:k],mk([0,0,0],[]),23,84,'黑',shear=.12);stamp(a,(x,y+13),t[k:],mk([0,0,0],[]),23,84,'黑',shear=.12)
            else:stamp(a,(x,y),t,mk([0,0,0],[]),25,86,'黑',shear=.12)
edit('48d654e3',nf)
