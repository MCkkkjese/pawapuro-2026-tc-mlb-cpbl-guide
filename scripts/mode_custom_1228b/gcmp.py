import sys;a=sys.argv[1:];sys.argv=['x'];sys.path[:0]=['.','../球場工具v2','../libs','../球場預覽']
import numpy as np,struct,注入 as J,別名,build_cpbl_mod,chkmodel,zlib
rdi=build_cpbl_mod.RepackRdiIndex()
for c in a:
  raw=rdi.read_chk(別名.name(c+'.CHK'))[1];our=open(f'輸出/{c}.CHK','rb').read()
  for lab,r in(('原',raw),('我',our)):
    B=J.Body(r)
    for m in B.mats('p01_ground'):
      e=m['mesh'];n=e['name'][20:]
      if not any(k in n for k in('turf','dirt','soil','mound')):continue
      v=np.frombuffer(r,np.uint8,e['v_cnt']*e['stride'],e['v_off']).reshape(-1,e['stride']);p=v[:,:12].copy().view('<f4')
      if p[:,1].max()<-400:continue
      nn=v[:,12:24].copy().view('<f4');h=v[:,24:].copy().view('<f2').astype(float)
      print(lab,c,n,'stride',e['stride'],'n',len(v),'法線',nn.min(0).round(2),nn.max(0).round(2),'\n   尾',v[0,44:].tobytes().hex(),v[len(v)//2,44:].tobytes().hex(),'uv0',h[:,:2].min(0).round(1),h[:,:2].max(0).round(1))
      print('   材',r[m['off']-0:m['off']+12].hex(),r[m['off']+44:m['off']+160].hex())
      for i in B.ids(m):
        T=B.tdict(i);print('    ',i,T['name'][-34:],T['w'],'fmt',hex(struct.unpack_from('<I',B.hdr,T['chunk']+0x50)[0]) if 0 else B.hdr[T['chunk']+0x54],hex(zlib.crc32(B.gpu[T['slot']])))
