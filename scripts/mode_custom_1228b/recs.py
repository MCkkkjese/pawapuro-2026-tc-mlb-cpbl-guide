import sys,struct;sys.path.insert(0,'/Volumes/威中Mac/實況野球2026/libs')
import apply_tiers_roles_2026 as T,rdblib
def load(files=('SEN_SCS.CHK','SEN_OB.CHK','SEN_JPN.CHK','SEN_MAIN.CHK','SEN_WBC.CHK')):
  dec=bytearray(rdblib.crypt_bytes(open(T.MOD_RDI,'rb').read(),rdblib.RDI_KEY));fc,eo,n2=T.parse_rdi_layout(dec)
  return {f:T.read_chk_rdb(dec,n2,eo,f) for f in files},(dec,fc,eo,n2)
tx=lambda b:b.split(b'\0')[0].decode('utf8','replace')
