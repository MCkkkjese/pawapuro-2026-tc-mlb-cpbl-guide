"""python 清投影.py  芬威：把舊球場（神戶）留下的即時陰影投影網格沉到地下；其他零件不動"""
import sys,os;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/../球場工具v2',H+'/../libs',H+'/../球場預覽']
import numpy as np,struct,chkmodel,gds
for d in 'DN':
    n=d+'KOBE.CHK';r=open(f'{H}/輸出/{n}','rb').read();b=bytearray(r);k=0
    for e in chkmodel.parse(r)['meshes']:
        if 'shadow_obj' not in e['name']:continue
        v=np.frombuffer(r,np.uint8,e['v_cnt']*e['stride'],e['v_off']).reshape(-1,e['stride']).copy();y=v[:,:12].copy().view('<f4')
        if (y[:,1]>-300).any():k+=1
        v[:,:12]=np.tile(np.array([0,-500,0],'<f4'),(len(v),1)).view(np.uint8);b[e['v_off']:e['v_off']+v.size]=v.tobytes();struct.pack_into('<6f',b,e['chunk_pos']+0x24,-.5,-500.5,-.5,.5,-499.5,.5)
    assert len(b)==len(r);open(f'{H}/輸出/{n}','wb').write(b);print(n,'沉下投影網格',k,'長度不變',len(b),'輸出與現行相同位元組比例',round(1-sum(np.frombuffer(bytes(b),np.uint8)!=np.frombuffer(r,np.uint8))/len(r),6))
