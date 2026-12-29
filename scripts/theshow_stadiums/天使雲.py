"""天使球場（DBLUE）：原廠的一片雲沉到地下；每次重建 LAA 後要跑"""
import sys;sys.path[:0]=['.','../libs','../球場工具v2'];import numpy as np,struct,chkmodel
p='輸出/DBLUE.CHK';r=open(p,'rb').read();b=bytearray(r)
for e in chkmodel.parse(r)['meshes']:
    if e['name'].endswith('p00_soto__00_cloud_day.geo'):
        v=np.frombuffer(r,np.uint8,e['v_cnt']*e['stride'],e['v_off']).reshape(-1,e['stride']).copy();v[:,:12]=np.tile(np.array([0,-500,0],'<f4'),(len(v),1)).view(np.uint8);b[e['v_off']:e['v_off']+v.size]=v.tobytes();struct.pack_into('<6f',b,e['chunk_pos']+0x24,-.5,-500.5,-.5,.5,-499.5,.5);print('沉下',e['name'])
open(p,'wb').write(b)
