"""python 單面地.py 槽碼…｜全部 [寫] [來源資料夾]  地面（草皮、紅土）整理：
1 遊戲畫 p01_ground 時不比深度，照三角形順序疊；地下 3 公尺的黑底板若排最後會蓋掉整個內野（變全黑）→ 底板排最前；草皮下 20 公分的墊層會錯位蓋住真草皮、在草土交界露出黑縫 → 抬到和草皮同高（不能拿掉：多數球場草先畫、土和底板後畫）
2 只留朝上的那一面（和原廠一致）。只動索引與 STRP 個數，檔案長度不變；可重複執行（1227b）"""
import sys,os,glob,struct;a=sys.argv[1:];sys.argv=['x'];H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/../球場工具v2',H+'/../libs']
import numpy as np,chkmodel
W='寫' in a;O=next((x for x in a if '/' in x),H+'/輸出');C=[x for x in a if x!='寫' and '/' not in x]
def fix(raw):
  raw=bytearray(raw);k=[]
  for m in chkmodel.parse(bytes(raw))['mats']:
    e=m['mesh']
    if not e or '_p01_ground' not in e['name'] or e['stride']!=68 or e['i_cnt']%6 or e['i_cnt']<6000:continue
    n=e['i_cnt']//6;x=np.frombuffer(raw,'<u2',e['i_cnt'],e['i_off']).reshape(n,6)
    if not((x[:,2]==x[:,3]).all() and (x[:,3]==x[:,4]).all()):continue   # 不是我們做的格式
    t=x[:,:3].astype(int);v=np.frombuffer(raw,np.uint8,e['v_cnt']*68,e['v_off']).reshape(-1,68)[:,:12].copy().view('<f4');T=v[t];y=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,1]
    t=t[y>0];h=v[t][...,1].max(1);r=np.where(h<-2.5,0,np.where(h<-.1,1,2));o=np.argsort(r,kind='stable');t=t[o];N=len(t)
    assert N>500 and len(set(map(tuple,np.sort(t,1))))>=N*.98
    lo=np.flatnonzero((v[:,1]<-.1)&(v[:,1]>-.3))
    for i in lo:struct.pack_into('<f',raw,e['v_off']+int(i)*68+4,float(v[i,1])+.2)
    X=np.empty((N,6),'<u2');X[:,:3]=t;X[:,3]=X[:,4]=t[:,2];X[:-1,5]=t[1:,0];X[-1,5]=t[-1,2];raw[e['i_off']:e['i_off']+N*12]=X.tobytes()
    q=e['chunk_pos'];ch=bytes(raw[q:q+e['chunk_sz']]);so=ch.find(b'STRP',ch.find(b'VTX0',ch.find(b'GADR')));assert struct.unpack_from('<I',raw,q+so+8)[0]==e['i_cnt'];struct.pack_into('<I',raw,q+so+8,N*6);k.append((e['name'][-18:-4],m['off'],n,N,np.bincount(r,minlength=3).tolist()))
  return bytes(raw),k
if __name__=='__main__':
  if C==['全部']:C=sorted(os.path.basename(f)[1:-4] for f in glob.glob(H+'/輸出/C*.CHK'))
  for c in C:
    for d in 'DN':
      p=f'{O}/{d}{c}.CHK'
      if not os.path.exists(p):print('缺',p);continue
      r=open(p,'rb').read();b,k=fix(r);print(d+c,k,flush=True);assert len(k)==2 and len(b)==len(r)
      if W and b!=r:open(p+'.tmp','wb').write(b);os.replace(p+'.tmp',p)
