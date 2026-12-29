import sys;sys.path[:0]=['.','t30']
import mem,struct,numpy as np,collections
def P():return mem.u64(mem.u64(mem.b()+0x5453b90))
def get():
  p=P();S=mem.u64(p);q=mem.u64(p+8);T=mem.u64(q);return S,T,T+1248*0x1774
EX=0x7a98+0x120+0x30+0x18+0x3bb8
OFF=dict(page=4,u=5,p=6,al=7,st=8,xt=25,wh=39,pk=69,g0=84,gt=84+732,m=816+5000,nm=5816+7200)
OFF['ex']=(OFF['nm']+1368+3)&~3
def load():
  S,T,X=get();x=mem.rd(X,OFF['ex']+14*EX);return S,T,X,x
if __name__=='__main__':
  S,T,X,x=load();print('magic',x[:4].hex(),'page',x[4],'u',x[5],'p',x[6],'al',x[7])
  st=x[8:25];xt=x[25:39];wh=x[39:69]
  tm=mem.rd(S+0x6254e8,16*0x7a98);mp=mem.rd(S+0xef840c,17);R=mem.rd(S+0x6b3e64,0x1d10);pool=mem.rd(S,1363*0x1278)
  pid={struct.unpack_from('<I',pool,i*0x1278+0xc54)[0]:i for i in range(1363)};n=sum(1 for k in pid if k);print('球員',n,'最大索引',max(pid[k] for k in pid if k))
  def nm(i,q):
    b=pool[i*0x1278:i*0x1278+0x54].split(b'\0')[0]
    if b[:1]==b'\xfe':b=bytes([x[OFF['nm']+i]])+b[1:]
    return b.decode('utf8','replace')
  def show(tag,t,res):
    ids=[struct.unpack_from('<I',t,0xc+r*12)[0] for r in range(70)];ids=[k for k in ids if k];hid=sum(pool[pid[k]*0x1278]==0xfe for k in ids if k in pid);bad=sum(k not in pid for k in ids)
    print('%2d %s 實%x 主%d 人%d 藏%d 缺%d'%(tag,res,struct.unpack_from('<I',t,4)[0],t[0x122e],len(ids),hid,bad),[nm(pid[k],k) for k in ids[:4] if k in pid])
  for tag in range(30):
    w=wh[tag]
    if w<0x80:show(tag,tm[mp[w]*0x7a98:][:0x7a98],'槽%2d'%w)
    else:show(tag,x[OFF['ex']+(w&15)*EX:][:0x7a98],'外%2d'%(w&15))
  print('名單',mem.rd(S+0x69fe68,20).hex(' '),'我',mem.u8(S+0x69fea4));print('列',R[:16].hex(' '))
  r=mem.rd(S+0x6b3ca4,16*14)
  for i in range(16):print(r[i*14:i*14+14].hex(' '),end=' | ' if i%2==0 else '\n')
