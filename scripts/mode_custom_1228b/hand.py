import sys,os,re,json,struct,unicodedata
from collections import Counter,defaultdict
R='/Volumes/威中Mac/實況野球2026';sys.path[:0]=['.',R+'/libs']
import 圖檔 as G,flcard as F
txt=lambda b:''.join(chr(x) for x in struct.unpack('<%dH'%(len(b)//2),b[:len(b)//2*2]) if x) if 0 else b.split(b'\0')[0].decode('utf8','replace')
key=lambda s:re.sub('[^a-z]','',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower().replace(' jr','').replace(' iii','').replace(' ii',''))
def recs():
  for f in('SEN_SCS.CHK','SEN_OB.CHK','SEN_JPN.CHK','SEN_WBC.CHK','SEN_MAIN.CHK'):
    try:b=G.read(F.D,f)
    except Exception as e:print(f,e);continue
    for i in range((len(b)-32)//524):yield f,i,b[32+i*524:556+i*524]
if __name__=='__main__':
  d=json.load(open(R+'/data_2026/mlb_people_2026.json'));print({k:v for k,v in d.items() if key(k) in('shoheiohtani','aaronjudge','juansoto','coreyseager')})
  n=0
  for f,i,r in recs():
    if i in(0,1,300):print(f,i,[r[a:a+0x54].hex()[:60] for a in(0,0x54,0xa8)],txt(r[:84]),txt(r[0x54:0xa8]),txt(r[0xa8:0xfc]),hex(struct.unpack_from('<H',r,0x11a)[0]),hex(r[0x11e]))
