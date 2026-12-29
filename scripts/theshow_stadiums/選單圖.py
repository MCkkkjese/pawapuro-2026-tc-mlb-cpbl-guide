"""python 選單圖.py 畫 代碼…｜組   用我們的模型離線出圖 → 對戰選單按鈕、預覽圖、賽前背景圖、球場名字條（全部寫到 輸出/選單/）"""
import sys,os;H=os.path.dirname(os.path.abspath(__file__));os.chdir(H);sys.path[:0]=[H,H+'/../球場工具v2','/Volumes/威中Mac/實況野球2026/拆包遊戲/pawapuro2026/work',H+'/../libs']
import numpy as np;from PIL import Image,ImageFilter
from 裝球場 import ST
# 代碼：(選單編號, 圖集列, 欄, 按鈕名, 全名)
UI=dict(BOS=('06',2,0,'芬威球場','波士頓芬威球場'),NYY=('27',2,2,'洋基球場','紐約洋基球場'),LAD=('28',2,3,'道奇球場','洛杉磯道奇球場'),CHC=('38',3,6,'瑞格利場','芝加哥瑞格利球場'),SF=('18',1,7,'甲骨文','舊金山甲骨文球場'),ATL=('30',3,1,'勇士球場','亞特蘭大勇士球場'),PHI=('31',3,2,'費城人','費城市民銀行球場'),NYM=('17',0,8,'花旗球場','紐約花旗球場'),SD=('16',0,7,'教士沛可','聖地牙哥沛可球場'),SEA=('24',2,7,'水手球場','西雅圖 T-Mobile 球場'),HOU=('25',2,8,'美粒果','休士頓美粒果球場'),LAA=('15',1,8,'天使球場','洛杉磯天使球場'),BAL=('13',0,6,'金鶯球場','巴爾的摩金鶯球場'),COL=('29',2,1,'庫爾斯','丹佛庫爾斯球場'),ARZ=('33',3,4,'大通球場','亞利桑那大通球場'),
 CLE=('14',1,6,'守護者','克里夫蘭進步球場'),MIL=('26',3,0,'釀酒人','密爾瓦基美國家庭球場'),PIT=('32',3,3,'海盜球場','匹茲堡 PNC 球場'),DET=('37',3,5,'老虎球場','底特律聯信球場'),TOR=('39',3,7,'藍鳥球場','多倫多羅傑斯中心'),TEX=('40',3,8,'遊騎兵','德州環球人壽球場'),MIN=('44',4,2,'雙城球場','明尼蘇達目標球場'),STL=('23',2,6,'紅雀球場','聖路易布希球場'),CIN=('47',4,3,'紅人球場','辛辛那提大美國球場'),KC=('48',4,4,'皇家球場','堪薩斯考夫曼球場'))
FIX=[(1,1,'ZOZO海洋'),(1,3,'樂天行動'),(1,4,'西武巨蛋'),(0,1,'馬自達'),(4,5,'馬林魚')]   # 之前翻譯標錯／沒翻的原廠球場
NAMES={'07':'ZOZO 海洋球場','08':'西武貝魯納巨蛋','12':'樂天行動 最強公園宮城','49':'馬林魚 loanDepot 球場'}
def draw(c):
    from 守備圖 import SC
    s_=ST[c][0];sp=open(f'輸出/SPECT_{s_}.CHK','rb').read()
    for k in'DN':
        s=SC.Scene(open(f'輸出/{k}{s_}.CHK','rb').read(),sp);s.night=k=='N';f=lambda n,p,t,v,W,Hh:Image.fromarray(s.render(p,t,v,W,Hh,night=k=='N')).save(f'輸出/選單/{c}_{k}_{n}.png')
        f('main',(0,3.2,9.5),(0,4.6,-40),40,1024,368);f('bg',(0,4.2,13),(0,5.0,-40),50,2048,1024);P=np.array([-70,0,-70.]);f('pole',(-45,8,-35),(-72,9,-74),40,208,128);f('wall',(-50,3,-45),(-71,2.2,-74),36,208,128);f('turf',(3,3,0),(12,0,-9),40,208,128)
    print(c,'畫好',flush=True)
def preview(c,k,base):
    """照原廠預覽圖版型：主圖、圓角邊條、三張小圖"""
    o=np.asarray(base.convert('RGB')).astype(int);blue=(np.abs(o-[164,202,246]).sum(2)<36);blue[8:376]=False;I=lambda n:Image.open(f'輸出/選單/亮/{c}_{k}_{n}.png').convert('RGB');m=I('main');a=Image.new('RGB',(1024,512),(164,202,246));a.paste(m,(0,8))
    for n,x in(('pole',376),('wall',592),('turf',808)):a.paste(I(n),(x,384))
    q=np.asarray(m.resize((368,184),Image.LANCZOS));w=np.asarray(I('wall').resize((368,226),Image.LANCZOS));a=np.asarray(a).copy();a[392:408,8:376]=q[2:18];a[416:448,4:372]=w[100:132];a[456:472,8:376]=q[-18:-2];a[blue]=(164,202,246);return Image.fromarray(a).convert('RGBA')
def build():
    import patch_stadium_ui as U,patch_versus_st as VS,build_cpbl_mod,txlib,cpbl_assets as A,gds
    os.makedirs('輸出/選單/亮',exist_ok=True)   # 預覽算圖偏暗，選單圖調到和日職原圖相近的亮度
    for c in UI:
        for k in'DN':
            for n in('main','bg','pole','wall','turf'):
                x=np.asarray(Image.open(f'輸出/選單/{c}_{k}_{n}.png').convert('RGB'))/255.;Image.fromarray(((x**(.62 if k=='D' else .8)*(1.1 if k=='D' else 1.05)).clip(0,1)*255).astype(np.uint8)).save(f'輸出/選單/亮/{c}_{k}_{n}.png')
    names=set(build_cpbl_mod.RepackRdiIndex().names);O='輸出/選單/';P={c:Image.open(f'{O}亮/{c}_D_main.png').convert('RGB') for c in UI}
    pic=lambda c:[f'{O}亮/{c}_D_main.png']
    raw=gds.raw('VERSUS_ST.CHK',1);org=gds.raw('VERSUS_ST.CHK',0);b=bytearray(raw);L=txlib.locate(raw);ix={t['name'].split('stselect_')[1][:-4]:i for i,(t,_) in enumerate(L)}
    t0,o0=L[0];at=Image.fromarray(txlib.decode_bc7(raw,t0,o0),'RGBA');a0=Image.fromarray(txlib.decode_bc7(org,*txlib.locate(org)[0]),'RGBA')
    for r,c_,lab,src in [(v[1],v[2],v[3],pic(c)) for c,v in UI.items()]+[(r,c_,l,None) for r,c_,l in FIX]:
        y0,y1=(VS.ROWS+[(516,636)])[r];x0,x1=VS.COLS[c_];y0+=512*0;box=(x0,y0,x1,y1)
        o=a0.crop(box)
        if src is None:p=f'{O}_原廠{r}{c_}.png';o.convert('RGB').crop((2,2,174,74)).resize((1024,429)).save(p);src=[p]
        at.paste(VS.make_button_tile(src,lab,o),(x0,y0))
    at.save(O+'圖集.png');e=A.encode_bc7_swizzle(np.asarray(at,np.uint8),t0,orig_body=raw);b[o0:o0+t0['blob']]=e
    base=Image.fromarray(txlib.decode_bc7(org,*txlib.locate(org)[ix['st_23']]),'RGBA')
    for c,v in UI.items():
        for k,x in(('D',''),('N','_n')):
            t,o=L[ix['st_'+v[0]+x]];im=preview(c,k,base);b[o:o+t['blob']]=A.encode_bc7_swizzle(np.asarray(im,np.uint8),t,orig_body=raw)
            if c in('CLE','STL'):im.save(f'{O}_預覽{c}{k}.png')
    open(O+'VERSUS_ST.CHK','wb').write(b);assert len(b)==len(raw)
    raw=gds.raw('ORG_STD.CHK',1);b=bytearray(raw)
    for t,o in txlib.locate(raw):
        for c,v in UI.items():
            if f'st_{v[0]}.' in t['name']:b[o:o+t['blob']]=U.encode_bc1_swizzle(np.asarray(Image.open(f'{O}亮/{c}_D_bg.png').convert('RGBA').resize((t['w'],t['h']),Image.LANCZOS),np.uint8),t)
    open(O+'ORG_STD.CHK','wb').write(b);n=0
    def one(fn,im):
        nonlocal n;raw=gds.raw(fn,1);t,o=txlib.locate(raw)[0];b=bytearray(raw);im=im(t);b[o:o+t['blob']]=A.encode_bc7_swizzle(np.asarray(im,np.uint8),t,orig_body=raw);open(O+fn,'wb').write(b);n+=1
    for c,v in UI.items():
        for k,x in(('D','ST'),('N','SN')):
            f=f'CMP_BG_{x}{v[0]}.CHK'
            if f in names:one(f,lambda t:Image.open(f'{O}亮/{c}_{k}_bg.png').convert('RGBA').resize((t['w'],t['h'])).filter(ImageFilter.GaussianBlur(1.2)))
    nm={v[0]:v[4] for v in UI.values()}|NAMES|{'SC1_01':UI['MIN'][4]}
    for k,v in nm.items():
        f=f'ST_NAME_{k}.CHK'
        if f in names:one(f,lambda t:U.make_st_name_img(v,t['w'],t['h']))
    print('選單檔案',n+2)
if __name__=='__main__':
    os.makedirs('輸出/選單',exist_ok=True)
    if sys.argv[1]=='畫':[draw(c) for c in sys.argv[2:]]
    else:build()
