import os,shutil,subprocess,sys,time
sys.path.insert(0,'.');import rfs
W='/Volumes/威中Mac/實況野球2026/拆包遊戲/pawapuro2026/';G='/Volumes/威中Mac/本地switch/games/2026-2027/'
S='/Volumes/威中Mac/實況野球2026/打包暫存_1229b/';M='/Volumes/威中Mac/實況野球2026/模式測試/mods/S2Arm_Stadium_Mod/romfs/'
H='/Volumes/威中Mac/實況野球2026/拆包遊戲/tools/hacPack/hacpack';K=W+'work/hacpack.keys'
t0=time.time();log=lambda *a:print(round(time.time()-t0),*a,flush=True)
assert not os.path.exists(S);R=S+'romfs/';A=rfs.ls(G+'image/mac/romfs.std');f=open(G+'image/mac/romfs.std','rb')
cl=lambda a,b:(os.makedirs(os.path.dirname(b),exist_ok=True),subprocess.check_call(['cp','-c',a,b]))
for p,o,s in A:
  if p.endswith('.pre_cpbl_bak'):continue
  if os.path.exists(M+p):cl(M+p,R+p);continue
  q=W+'repack_romfs/'+p;same=os.path.getsize(q)==s
  if same:
    with open(q,'rb') as g:
      f.seek(o);left=s
      while left:
        n=min(left,1<<24)
        if f.read(n)!=g.read(n):same=False;break
        left-=n
  if same:cl(q,R+p)
  else:
    os.makedirs(os.path.dirname(R+p),exist_ok=True);f.seek(o)
    with open(R+p,'wb') as g:
      left=s
      while left:b=f.read(min(left,1<<24));g.write(b);left-=len(b)
    log('由現行映像取出',p)
for r,d,n in os.walk(M):
  for x in n:
    p=os.path.join(r,x)[len(M):]
    if '.bak' in x or x.startswith('.') or os.path.exists(R+p):continue
    log('mod 新檔',p);cl(M+p,R+p)
os.makedirs(S+'exefs');
for x in('main.npdm','rtld','sdk','subsdk0'):shutil.copyfile(G+'image/mac/exefs/'+x,S+'exefs/'+x)
shutil.copyfile('/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b/ios/main',S+'exefs/main')
C=S+'ctl/';os.makedirs(C);shutil.copyfile(W+'ctl/control.nacp',C+'control.nacp');shutil.copyfile(W+'icon.jpg',C+'icon_Japanese.dat')
N=S+'nca/';T=S+'tmp/';O=S+'nsp/'
for x in(N,T,O):os.makedirs(x)
def h(*a):
  log('hacpack',a[:4]);subprocess.check_call([H,'-k',K,*a,'--outdir',O if a[1]=='nsp' else N,'--tempdir',T],stdout=open('hac.log','a'),stderr=subprocess.STDOUT)
I=['--titleid','01007e8023f36000'];ls=lambda:{N+x for x in os.listdir(N) if x.endswith('.nca')}
h('--type','nca','--ncatype','control',*I,'--romfsdir',C,'--keygeneration','1');c=ls()
h('--type','nca','--ncatype','program',*I,'--exefsdir',S+'exefs','--romfsdir',S+'romfs','--keygeneration','1');p=ls()-c
h('--type','nca','--ncatype','meta',*I,'--titletype','application','--programnca',*p,'--controlnca',*c,'--keygeneration','1')
shutil.rmtree(T,ignore_errors=True);os.makedirs(T)
h('--type','nsp',*I,'--ncadir',N);log('完成',[(x,os.path.getsize(O+x)) for x in os.listdir(O)])
