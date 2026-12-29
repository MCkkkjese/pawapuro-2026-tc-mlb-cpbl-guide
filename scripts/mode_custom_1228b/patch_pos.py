# 大聯盟球場轉播機位（機位.py 算好的 cz/pos_*.json；另存一份 pos_mlb.json）
import json,glob,struct,os
def patches():
  f='pos_mlb.json'
  if glob.glob('cz/pos_*.json'):json.dump({os.path.basename(p)[4:-5]:{k:v for k,v in json.load(open(p)).items() if k!='log'} for p in sorted(glob.glob('cz/pos_*.json'))},open(f,'w'))
  r=[]
  for c,d in json.load(open(f)).items():
    assert len(d['pos'])==23 and 6<=d['id']<=0x2a
    for e,p in enumerate(d['pos']):r.append((0x42d9b8c+d['id']*0x170+e*16,struct.pack('<3f',*p)))
  return r
if __name__=='__main__':print(len(patches()))
