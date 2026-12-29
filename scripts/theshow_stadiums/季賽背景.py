"""python 季賽背景.py 畫 代碼…｜組   季賽／生涯選單的球場背景（PEN_BG_ST／SN，每座 5 個角度），用我們的模型離線出圖 → 輸出/選單/"""
import sys,os;H=os.path.dirname(os.path.abspath(__file__));os.chdir(H);sys.path[:0]=[H,H+'/../球場工具v2','/Volumes/威中Mac/實況野球2026/拆包遊戲/pawapuro2026/work',H+'/../libs']
import numpy as np;from PIL import Image,ImageFilter
from 裝球場 import ST
from 選單圖 import UI
SIZE=(int(os.environ.get('W','1536')),int(os.environ.get('W','1536'))//2)
CAM=[((9,2.2,-24),(3,7.5,-110),40),((15,7.5,11),(-16,2.5,-42),58),((38,1.6,-52),(18,6.5,-112),50),((-9,3.6,9),(14,2.6,-34),50),((0,11,-62),(0,10.5,22),34)]
def draw(c):
    from 守備圖 import SC
    s_=ST[c][0];sp=open(f'輸出/SPECT_{s_}.CHK','rb').read()
    for k in os.environ.get('K','DN'):
        s=SC.Scene(open(f'輸出/{k}{s_}.CHK','rb').read(),sp);s.night=k=='N'
        for i,(p,t,v) in enumerate(CAM):
            x=s.render(p,t,v,*SIZE,night=k=='N')/255.;Image.fromarray(((np.asarray(x)[...,:3]**(.8 if k=='D' else .85)*1.03).clip(0,1)*255).astype(np.uint8)).save(f'輸出/選單/{c}_{k}_pen{i}.png')
        del s
    print(c,'畫好',flush=True)
def build(which=None):
    import cpbl_assets as A,gds,txlib,build_cpbl_mod
    names=set(build_cpbl_mod.RepackRdiIndex().names);O='輸出/選單/';n=0
    for c,v in UI.items():
        if which and c not in which:continue
        for k,x in(('D','ST'),('N','SN')):
            fn=f'PEN_BG_{x}{v[0]}.CHK'
            if fn not in names or not os.path.exists(f'{O}{c}_{k}_pen4.png'):continue
            raw=gds.raw(fn,1);b=bytearray(raw);L=txlib.locate(raw);assert len(L)==5
            for i,(t,o) in enumerate(L):
                im=Image.open(f'{O}{c}_{k}_pen{i}.png').convert('RGBA').resize((t['w'],t['h']),Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.0));b[o:o+t['blob']]=A.encode_bc7_swizzle(np.asarray(im,np.uint8),t,orig_body=raw)
            open(O+fn,'wb').write(b);n+=1;print(fn,c,flush=True)
    print('完成',n)
if __name__=='__main__':
    if sys.argv[1]=='畫':[draw(c) for c in sys.argv[2:]]
    else:build(sys.argv[2:])
