import sys,struct,json,re;sys.path[:0]=['/Volumes/威中Mac/實況野球2026/libs']
import apply_tiers_roles_2026 as TT,rdblib
dec=bytearray(rdblib.crypt_bytes(open(TT.MOD_RDI,'rb').read(),rdblib.RDI_KEY));fc,eo,n2=TT.parse_rdi_layout(dec)
txt=lambda b:b.split(b'\0')[0].decode('utf8','replace')
def recs(f):
  O=TT.read_chk_rdb(dec,n2,eo,f)[1]
  return [O[32+i*524:][:524] for i in range((len(O)-32)//524)]
