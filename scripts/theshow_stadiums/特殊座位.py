"""補滿觀眾檔（沿用鏡頭檢查_1222/build2.py 的 reseat；只抽出兩個函式，不觸發該檔的其他動作）：fix(bytes)→bytes"""
import os,re,struct,collections,numpy as np
_d=os.path.dirname(os.path.abspath(__file__))+'/../球場工具v2/鏡頭檢查_1222/'
def _src(name):
    for f in('build2.py','view.py','patch.py','fixcam.py','oh.py'):
        if os.path.exists(_d+f):
            m=re.search(r'^def '+name+r'\(.*?(?=^\S)',open(_d+f).read(),re.S|re.M)
            if m:return m[0]
    raise KeyError(name)
_o='np.floor(np.degrees(th)/3.)';_r=_src('reseat');assert _r.count(_o)==1   # 內外野觀眾分開排，免得同一區塊一半藏一半留
from 注入 import outer
exec(_src('seats')+'\n'+_r.replace(_o,'np.floor(np.where(outer(P),np.degrees(th),1000+np.degrees(th)%360)/3.)'))
def fix(b):
    r,n,h=reseat(b);assert len(r)==len(b);return r,n,h
if __name__=='__main__':
    import sys
    for f in sys.argv[1:]:r,n,h=fix(open(f,'rb').read());open(f,'wb').write(r);print(f,'座位',n,'隱藏空區塊',h)
