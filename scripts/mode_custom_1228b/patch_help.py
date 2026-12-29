# 季賽說明與新聞：殘留日文助詞、機翻贅詞 → 改指到現成的正確字串；投手「存檔」→「救援」
import struct
R0,R1=0x592af00,0x5932bf8
M={'は':'','が':'','を':'','に':'','へ':'','や':'、','と':'、','の':'的','で':'','で、':'，','ので':'，','も':'也','次に':'接著','那麼':'：','那麼，':'：','能夠做到。':'。','能夠做到':'','可以。':'。','可以做到。':'。','是可以辦到的。':'。','會。':'。','是有的。':'。','，有的。':'。','會這樣。':'。','，正在做。':'。','去做':'','做了':'','鱒魚':'。','能美':'','是、':'，','說、':'、','必須這麼做。':'。','會被執行。':'。','被做，':'，','關於':'','，是':'','將會持續下去。':'。','會變成。':'。','將會成為。':'。','會變成要去做':'，','，會進行。':'。','，來做吧。':'吧。'}
def patches():
  return _p()+[(0x367474e,'紀錄'.encode()+b'\0')]+_wk()
def _wk():   # 日期旁的星期：括號字串與「依序組字」的函式
  import xa,struct
  b=open(xa.B,'rb').read(0x4400000);r=[]
  for a,o,n in((0x365db56,'(火)\0','(二)\0'),(0x350b302,'四\0\0\0','(四)\0'),(0x367632a,'(<P_BLUE>土<','(<P_BLUE>六<')):
    o=o.encode();n=n.encode();assert b[a:a+len(o)]==o and len(n)==len(o),hex(a);r.append((a,n))
  for p,q,o,n in((0x18ad4ac,0x18ad4b0,'月','一'),(0x18ad4b8,0x18ad4bc,'火','二'),(0x18ad4cc,0x18ad4d0,'水','三'),(0x18ad4e4,0x18ad4e8,'木','四'),(0x18ad53c,0x18ad540,'金','五'),(0x18ad508,0x18ad50c,'土','六')):
    x,y=struct.unpack_from('<I',b,p)[0],struct.unpack_from('<I',b,q)[0];rd=x&31;assert x&0x9f000000==0x90000000 and y&0xffc00000==0x91000000 and y&31==rd==y>>5&31
    im=(x>>5&0x7ffff)<<2|x>>29&3;im-=(im>>20&1)<<21;z=((p>>12)+im<<12)+(y>>10&0xfff);assert b[z:z+4]==o.encode()+b'\0'
    t=b.find(b'\0'+n.encode()+b'\0',0x2ec0000)+1;assert t>0
    if n=='四':assert t!=0x350b302 or True
    while t==0x350b302:t=b.find(b'\0'+n.encode()+b'\0',t+1)+1;assert t>0
    d=(t>>12)-(p>>12)&0x1fffff;r+=[(p,struct.pack('<I',0x90000000|(d&3)<<29|(d>>2)<<5|rd)),(q,struct.pack('<I',y&~0x3ffc00|(t&0xfff)<<10))]
  return r
def _p():
  import xa
  b=open(xa.B,'rb').read(0x4300000);raw=xa.raw;C={}
  def at(z):
    if z not in C:
      k=z.encode()+b'\0';j=0x2ec0000
      while 1:
        j=b.find(k,j);assert j>0,z
        if j==0x350b302:j+=1;continue      # 這個「四」改成「(四)」了
        try:b[j-3:j].decode();break      # 前面是完整字元才用
        except UnicodeDecodeError:
          if b[j-1]<0x80 or b[j]>=0xc0 or not z:break
          j+=1
      C[z]=j
    return C[z]
  s=lambda v:b[v:b.find(b'\0',v)].decode(errors='replace') if 0x2ec0000<v<0x4300000 else None
  r=[];S=[s(int(raw[a//8])) for a in range(R0,R1+24,8)]
  for i,z in enumerate(S[:-3]):
    if z=='から':t='到' if 'へ' in(S[i+2],S[i+3]) else ''
    elif z in M:
      t=M[z]
      if t=='、' and z in('や','と') and i and S[i-1] and S[i-1][-1] in '，。、！？':t=''
      if t in('。','，') and i and S[i-1] and S[i-1][-1:] in('。','！','？'):t=''
    else:continue
    if t!=z:r.append((R0+8*i,struct.pack('<Q',at(t))))
  W=['日','月','火','水','木','金','土'];N=['日','一','二','三','四','五','六']
  for a in(0x5211e08,0x5268690,0x53208a8,0x533b588,0x533f5f8,0x57950c8,0x5906f70):
    a-=16
    assert [s(int(raw[a//8+i])) for i in range(7)]==W,hex(a)
    r+=[(a+8*i,struct.pack('<Q',at(N[i]))) for i in range(1,7)]
  assert b[0x3638488:0x363848f]=='存檔\0'.encode();r.append((0x3638488,'救援'.encode()))
  for o,n in(('到第１１局','至第１１局'),('最多１２局','至第１２局'),('最多13次','至第13局')):
    k=o.encode()+b'\0';j=b.find(k,0x2ec0000);assert j>0 and (raw==j).any(),o;r.append((j,n.encode()))
  t=at('存檔') if at('存檔')!=0x3638488 else 0x36b2f02;assert b[t:t+7]=='存檔\0'.encode()
  w=xa.w;q=0x784404;rd=int(w[q//4])>>5&31;k=q//4-1
  while not(int(w[k])&0x9f000000==0x90000000 and int(w[k])&31==rd):k-=1
  d=((t>>12)-(k*4>>12))&0x1fffff;r+=[(k*4,struct.pack('<I',0x90000000|(d&3)<<29|(d>>2)<<5|rd)),(q,struct.pack('<I',int(w[q//4])&~0x3ffc00|(t&0xfff)<<10))]
  # 新聞句：機翻的「完成了！」「已經…」等
  A={'完成了！':'！','變成了！':'！','已經…':'了…','結果變成這樣了…':'了…','被診斷出來了。':'。','附帶上了。':'。','Down':'下降','，做了・・・':'。','宣布了此事。':'。','決定了！':'出爐！'}
  D={0x5930c30:'',0x5930c38:'向',0x5930c40:'提出',0x5930c48:'交易請求',0x5930be0:'選手與',0x5930bf0:'選手',0x5930c10:'選手與',0x5930c18:'之間的',0x5930d00-0:None,0x5930d18:'！',0x5930d38:'！',0x5930e28:'救援',0x5930e30:'中繼',0x5932ac0:'之間的'}
  for a in range(0x5930300,R1,8):
    z=s(int(raw[a//8]));t=D.get(a) if a in D else A.get(z)
    if t is None or t==z:continue
    try:v=at(t)
    except AssertionError:patches.miss.add(t);continue
    r=[x for x in r if x[0]!=a];r.append((a,struct.pack('<Q',v)))
  import re
  for m in re.finditer('撃'.encode(),b[0x2ec0000:]):r.append((m.start()+0x2ec0000,'擊'.encode()))
  k=b.find(b'\0'+'キレ'.encode()+b'\0',0x2ec0000)+1;r.append((k,'銳度'.encode()))
  patches.C=C;return r
patches.miss=set()
if __name__=='__main__':
  r=patches();print(len(r),{k:hex(v) for k,v in patches.C.items()})
  import xa;b=bytearray(open(xa.B,'rb').read())
  for a,d in r:b[a:a+len(d)]=d
  o='';import re
  for a in range(0x592c200,0x592d000,8):
    v=struct.unpack_from('<Q',b,a)[0];o+=bytes(b[v:b.find(b'\0',v)]).decode(errors='replace') if v else '¶'
  print(re.sub('¶+','\n',o)[:2500])
