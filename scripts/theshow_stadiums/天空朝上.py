"""python 天空朝上.py CODE… [資料夾]  白天環景圓頂的法線改成朝上（和地面一樣吃到太陽）；原本朝水平方向，背對太陽，天空永遠像傍晚（1227b）。可重複執行"""
import sys,os;_a=sys.argv[1:];sys.argv=['x'];sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))];from 清場調光 import *
O=next((x for x in _a if '/' in x),H+'/輸出')
for c in [x for x in _a if '/' not in x]:
    f=f'{O}/D{ST[c][0]}.CHK';r=open(f,'rb').read();B=J.Body(r);m,p,v=domeof(B);e=m['mesh'];k,o,b,v=vb(B,e);v=v.copy();v[:,12:24]=np.frombuffer(np.array([0,1,0],'<f4').tobytes(),np.uint8);b=bytearray(b);b[o:o+v.size]=v.tobytes();B.gpu[k]=bytes(b);q=B.done();assert len(q)==len(r);open(f,'wb').write(q);print(c,'法線朝上',len(v),'變動位元組',sum(x!=y for x,y in zip(q,r)) if q!=r and len(q)<1 else q!=r,flush=True)
