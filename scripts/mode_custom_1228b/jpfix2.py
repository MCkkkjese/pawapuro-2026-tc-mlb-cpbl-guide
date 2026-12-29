# 第二批殘留日文貼圖 → lgput/（底稿：lgput 已有就用它，否則用現行遊戲檔）
import sys,os;sys.path.insert(0,'.')
import lgimg as g,txlib,numpy as np,cv2
put,WH=g.put,g.WH;BK=(8,8,8);GOLD=dict(color=(250,226,70),strokes=[(6,(150,96,30)),(3,(96,58,12))])
def T(*L):
  def f(a):
    for r,t,h,c,s,*k in L:put(a,r,t,h,c,s,*k)
  return f
def pick(a,r):
  p=a[r[1]:r[3],r[0]:r[2]].reshape(-1,4);p=p[p[:,3]>230];return tuple(int(v) for v in np.median(p[:,:3],0)) if len(p) else BK
def S(*L):   # 沿用原字顏色、無描邊
  def f(a):
    for r,t,h in L:c=pick(a,r);put(a,r,t,h,c,[])
  return f
cash=T(((54,247,192,299),'持有金',42,GOLD['color'],GOLD['strokes']))
RED=((216,0,0),[(6,WH)])
def rank(a):
  s=a[128:191,13:78].copy();c=pick(a,(295,130,378,191));a[128:192,293:380]=0;s[...,:3]=c;a[128:191,304:369]=s
ab=[((2,101,110,145),'力量',36),((116,101,206,145),'姓名',36),((210,101,306,145),'框力',36)]
abil=S(*ab,*[((r[0],250,r[2],295),t,h) for r,t,h in ab])
stam=S(((2,4,113,47),'體力',36),((202,4,308,47),'控球',36),((2,50,113,94),'體力',36),((202,50,308,94),'控球',36))
def bar(txt,x1=290,col=112):
  def f(a):
    b=a[:,col:col+1].copy();y0,y1=0,86;a[y0:y1,116:x1]=np.where(b[y0:y1,:,3:]>0,b[y0:y1],0);w=np.zeros((60,190,4),np.uint8);put(w,(0,0,190,60),txt,44,WH,[(5,(70,40,20)),(3,(12,12,14))],((255,255,255),(214,214,214)));x,y=114,10
    al=w[...,3:]/255.;s=a[y:y+60,x:x+190].astype(float);oa=s[...,3:]/255.;na=al+oa*(1-al);s[...,:3]=np.where(na>0,(w[...,:3]*al+s[...,:3]*oa*(1-al))/np.maximum(na,1e-3),0);s[...,3:]=na*255;a[y:y+60,x:x+190]=s.astype(np.uint8)
  return f
def scl(a):
  for y0,y1,t in((388,508,'網羅自由選手'),(1284,1403,'競標交涉'),(1413,1536,'返國球員交涉')):
    put(a,(2,y0,381,y1),t,92,(255,130,20),[(9,WH),(7,(70,20,0))],((255,190,110),(255,90,0)));put(a,(386,y0,768,y1),t,92,(150,150,150),[(9,WH),(7,(24,24,24))],((190,190,190),(130,130,130)))
def inp(a,r,m,txt,h,c,st):
  x0,y0,x1,y1=r;q=a[y0:y1,x0:x1,:3].copy();k=cv2.dilate(m(q.astype(int)).astype(np.uint8)*255,np.ones((9,9),np.uint8));q=cv2.inpaint(q,k,5,cv2.INPAINT_TELEA);a[y0:y1,x0:x1,:3]=q
  w=np.zeros((y1-y0,x1-x0,4),np.uint8);put(w,(0,0,x1-x0,y1-y0),txt,h,c,st,None,'l');al=w[...,3:]/255.;a[y0:y1,x0:x1,:3]=(w[...,:3]*al+a[y0:y1,x0:x1,:3]*(1-al)).astype(np.uint8)
def spday(a):inp(a,(14,828,436,925),lambda q:q.max(2)>75,'煙火之夜',78,(176,120,255),[(6,(40,10,80))])
def help_(a):
  put(a,(700,540,701,541),'',1,WH,[])
  h=a.copy();X=np.arange(30,372);top=lambda x:172-(x-30)*.13
  for x in X:
    t=int(top(x));a[90:t,x]=0;a[t:t+6,x]=(16,52,110,255);a[t+6:t+14,x]=(255,255,255,255)
    B=int(262-(x-30)*.09)
    if 48<x:a[t+14:B-8,x]=(26,92,196,255)
  w=np.zeros((150,300,4),np.uint8);put(w,(0,0,300,150),'說明',112,(255,196,20),[(12,(16,52,110)),(7,WH)],((255,226,60),(255,150,0)));al=w[...,3:]/255.;s=a[104:254,56:356].astype(float);oa=s[...,3:]/255.;na=al+oa*(1-al);s[...,:3]=np.where(na>0,(w[...,:3]*al+s[...,:3]*oa*(1-al))/np.maximum(na,1e-3),0);s[...,3:]=na*255;a[104:254,56:356]=s.astype(np.uint8)
DR=dict(color=WH,strokes=[(10,(36,104,160))],grad=((255,255,255),(232,232,246)))
def drtop(a):
  for r,t in(((143,8,779,226),'選秀大'),((0,246,219,467),'會')):put(a,r,t,176,**DR,kind='黑')
MM={75:bar('網羅自由選手'),85:bar('競標交涉'),86:bar('競標交涉'),87:bar('返國球員交涉'),88:bar('返國球員交涉'),181:T(((210,8,630,132),'競標交涉',88,WH,[(8,(196,128,20)),(3,(120,70,10))]))}
JB={'PEN_AC_REP':{0:cash,4:T(((0,3,382,166),'危機重重！',84,*RED),((0,176,382,316),'危機！',92,*RED)),5:T(((0,8,382,166),'充裕　○',92,*RED),((0,180,384,310),'滿滿　◎',92,*RED))},
'PEN_FA':{3:cash,2:rank},'PEN_RENEW':{3:rank,1:abil,2:stam,4:S(((128,88,228,126),'救援',32))},'PEN_REN':{2:abil,3:stam},
'PEN_NF':{0:cash,2:S(((100,3,218,31),'擅長領域',24)),3:S(((4,68,304,128),'調查委託書',50)),
 5:S(((4,64,62,119),'',1),((224,153,306,194),'姓名',34),((284,194,306,207),'',1)),
 7:S(((0,41,322,81),'四分之三投法',34),((200,161,244,201),'',1),((0,247,84,281),'神主',32),((0,400,124,441),'單腳式',34)),
 8:S(((0,80,390,121),'中華台北',34),((0,241,278,281),'澳洲',34),((0,282,200,321),'南非',34),((0,482,242,521),'多明尼加',34),((0,521,242,559),'波多黎各',34),((0,560,130,599),'巴拿馬',34)),13:S(((380,8,762,70),'',1))},
'PEN_TRADE':{2:cash,1:S(((0,0,376,60),'交易',52),((0,121,376,179),'申請中的交易',50))},
'PEN_EVENT':{2:T(((586,0,800,63),'傷病情報',46,(70,70,76),[(5,WH)]))},'PEN_PT_FLOW':{0:T(((102,20,228,72),'（餘額）',34,GOLD['color'],GOLD['strokes']),((4,203,172,255),'（持有金）',34,GOLD['color'],GOLD['strokes']))},
'PEN_SCL':{3:scl},'PEN_DR_TOP':{0:drtop},'PEN_STAFF':{7:S(((2,147,178,190),'擅長領域',38))},'PEN_EV_HP':{0:help_},'PEN_SPDAY':{2:spday},
'PEN_MATCH_UNI_SEL':{1:S(((648,480,742,511),'客隊',24),((744,480,834,511),'主場',24))},'PEN_MAIN_MENU':MM,'PEN_SELECT':{10:bar('監督比賽'),16:MM[75],21:MM[85],22:MM[87]}}

TT=['兩聯盟交流賽開幕','續約談薪','網羅自由選手','選秀會','FA交涉','春季集訓','熱身賽','年度頒獎典禮','FA補償','參加冬季聯盟','返國球員交涉','競標交涉','國際大賽',None,'現役選秀',None,'季賽開幕']
def card(t):
  def f(a):
    q=a[624:1000].copy();a[624:]=0
    put(a,(8,626,1016,768),t,118,(255,170,10),[(12,(70,100,140)),(9,WH),(2,(200,96,20))],((255,226,20),(255,130,0)))
  return f
def scr(a):
  r=a[92:134,434:606];c=np.median(a[96:100,440:600].reshape(-1,4),0);a[104:132,430:606]=c   # 台上看板字
def fdr(a):card('選秀會')(a)
def wk(a):
  sl=[(8,130)]+[(136+123*k,136+123*k+(122 if k<4 else 142)) for k in range(5)]
  for (x0,x1),c in zip(sl,'一二三四五六'):put(a,(x0,2,x1,126),c,96,(180,180,184),[(7,(34,50,112))],((214,214,218),(150,150,156)),'c','黑')
def ff(a):a[8:52,66:216]=a[8:52,40:41];w=np.zeros((44,150,4),np.uint8);put(w,(0,0,150,44),'快轉比賽',32,WH,[(4,(10,60,86))]);al=w[...,3:]/255.;a[8:52,66:216,:3]=(w[...,:3]*al+a[8:52,66:216,:3]*(1-al)).astype(np.uint8)
def lwk(a):
  for (x,y),c in zip([(4,8),(44,8),(83,8),(4,56),(43,56),(82,56)],'一二三四五六'):put(a,(x-2,y,x+37,y+37),c,32,WH,[],None,'c','黑')
def big(l,g0,s0,s1,h):
  def f(a):
    a[:]=0;H=a.shape[0]
    put(a,(4,0,508,H),l,h,WH,[(13,s1),(9,s0),(5,s0)],g0,'c','黑')
  return f
GN=(((30,224,40),(226,255,190)),(0,110,56),(222,246,222));PK=(((255,110,150),(255,230,250)),(216,30,140),(250,226,244))
JB['PEN_BG_SE']={i:card(t) for i,t in enumerate(TT) if t};JB['PEN_BG_SE'][17]=wk;JB['LIFE_MAIN_DATE']={1:lwk}
JB['LIFE_SYSTEM']={0:T(((362,2,500,60),'持有金',40,WH,[(5,(10,84,180))]))}
JB['G2D_COMMON']={58:ff,73:T(((156,2,364,50),'已預約暫停',36,(255,250,130),[(5,(0,70,120))])),8:big('安全上壘',*GN,92),13:big('場地二壘打',*GN,92),38:big('內野高飛球',*PK,92)}
if __name__=='__main__':
  sh=[];only=sys.argv[1:]
  for n,js in JB.items():
    if only and n not in only:continue
    n+='.CHK'
    for m in ['']+[k for k in 'MCF' if os.path.exists('lgput/'+k+n)]:
      p='lgput_bak_1/'+m+n;src=open(p,'rb').read() if os.path.exists(p) else g.L.read(n);b=bytearray(src);L=list(txlib.locate(src))
      for i,fn in js.items():
        t,o=L[i];a=g.dec(src,t,o);A=a.copy();fn(A)
        if t['blob']>t['w']*t['h'] and t['fmt']!=32 or t['fmt']==32 and t['blob']>t['w']*t['h']//2:g.encmip(b,t,o,A)
        else:g.enc(b,t,o,a,A)
        if not m:
          z=g.dec(bytes(b),t,o);ch=np.nonzero((z!=a).any((1,2)))[0];z=z[max(0,ch.min()-10):ch.max()+10] if len(ch) else z[:20]
          al=z[...,3:]/255.;q=(z[...,2::-1]*al+150*(1-al)).astype(np.uint8);k=min(1,600/q.shape[1]);q=cv2.resize(q,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);cv2.putText(q,n[:-4]+str(i),(420,12),0,.45,(0,0,255),1);sh.append(q)
      assert len(b)==len(src);open('lgput/'+m+n,'wb').write(b)
  C=[[],[],[]];h=[0]*3
  for q in sh:
    c=h.index(min(h));z=np.zeros((q.shape[0]+4,604,3),np.uint8);z[:q.shape[0],:q.shape[1]]=q;C[c].append(z);h[c]+=z.shape[0]
  M=max(h);cv2.imwrite('m.jpg',np.hstack([np.vstack(c+[np.zeros((M-x,604,3),np.uint8)]) for c,x in zip(C,h)]));print(len(os.listdir('lgput')))
