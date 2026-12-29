# 各模式專用的聯盟標題圖：lgimg.py → lgout/<代號><檔名>（代號 M 大聯盟、C 中職、F 自由；另存 J＝日職修正版）
import sys,os
R='/Volumes/威中Mac/實況野球2026'
sys.path[:0]=[R+'/貼圖中文化','.']
os.environ.pop('LIVE_RDI',None)
import live,txlib,numpy as np,cv2,etcpak,texture2ddecoder as td
import eng
from PIL import Image,ImageDraw,ImageFont
L=live.Live()
SS=4
def ink(txt,h,maxw,color,strokes,grad=None,kind='圓',sq=1.0):
  """回傳 RGBA：文字高約 h，寬不超過 maxw；strokes 由外而內 [(粗細,色)]；grad=(上色,下色)"""
  f=eng.font(kind,h*SS);b=f.getbbox(txt);pad=int(max([s for s,_ in strokes]+[0])*SS+6*SS)
  W=b[2]-b[0]+2*pad;H=b[3]-b[1]+2*pad;o=np.zeros((H,W,4),np.float32)
  m=Image.new('L',(W,H));ImageDraw.Draw(m).text((pad-b[0],pad-b[1]),txt,font=f,fill=255);base=np.asarray(m)
  def layer(sw,c,g=None):
    r=int(sw*SS);a=base if r<1 else cv2.dilate(base,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)));a=a.astype(np.float32)[...,None]/255
    col=np.broadcast_to(np.array(c,np.float32),(H,W,3)) if g is None else (np.array(g[0],np.float32)+(np.array(g[1],np.float32)-np.array(g[0],np.float32))*np.clip((np.arange(H)-pad)/max(1,b[3]-b[1]),0,1)[:,None,None])*np.ones((H,W,1),np.float32)
    o[...,:3]=col*a+o[...,:3]*(1-a);o[...,3:]=a*255+o[...,3:]*(1-a)
  for s,c in strokes:layer(s,c)
  layer(.5,color,grad)
  w,h2=W/SS,H/SS;k=min(1,maxw/(w-2*6))
  im=cv2.resize(o,(max(1,int(w*k)),int(h2)),interpolation=cv2.INTER_AREA);return im
def put(a,rect,txt,h,color,strokes,grad=None,align='c',kind='圓'):
  x0,y0,x1,y1=rect;a[y0:y1,x0:x1]=0
  if not txt:return
  im=ink(txt,h,x1-x0,color,strokes,grad,kind);ih,iw=im.shape[:2]
  if ih>y1-y0:c=(ih-(y1-y0)+1)//2;im=im[c:c+y1-y0]
  if im.shape[1]>x1-x0:c=(im.shape[1]-(x1-x0)+1)//2;im=im[:,c:c+x1-x0]
  ih,iw=im.shape[:2];x={'c':x0+(x1-x0-iw)//2,'l':x0,'r':x1-iw}[align];y=y0+(y1-y0-ih)//2;a[y:y+ih,x:x+iw]=np.clip(im+.5,0,255).astype(np.uint8)
def dec(b,t,o):
  if t['fmt']==32:
    lin=txlib.unswizzle(b[o:o+t['blob']],t['w']//4*8,t['h']//4,1<<t['bh']).tobytes();return np.frombuffer(td.decode_bc1(lin,t['w'],t['h']),np.uint8).reshape(t['h'],t['w'],4)[...,[2,1,0,3]].copy()
  return np.asarray(txlib.decode_bc7(b,t,o)).copy()
def encmip(b,t,o,A):   # 有縮圖層的貼圖：每層都重做（區塊高度隨層數縮小）
  off=o;w,h,bh=t['w'],t['h'],t['bh'];im=A
  while off<o+t['blob']:
    wb,hb=max(1,(w+3)//4),max(1,(h+3)//4)
    while bh and hb<=(8<<bh)//2:bh-=1
    g8=8<<bh;tot=-(-wb*16//64)*64*(-(-hb//g8)*g8);q=cv2.resize(im,(wb*4,hb*4),interpolation=cv2.INTER_AREA) if im.shape[:2]!=(hb*4,wb*4) else im
    lin=np.frombuffer(etcpak.compress_bc7(np.ascontiguousarray(q).tobytes(),wb*4,hb*4),np.uint8).reshape(hb,wb*16);b[off:off+tot]=txlib.swizzle(lin,wb*16,hb,1<<bh,tot);off+=tot;w,h=max(1,w//2),max(1,h//2);im=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)
  assert off==o+t['blob'],(off-o,t['blob'])
def enc(b,t,o,a,A):
  bs=8 if t['fmt']==32 else 16;wb,hb=t['w']//4,t['h']//4
  lin=np.array(txlib.unswizzle(bytes(b[o:o+t['blob']]),wb*bs,hb,1<<t['bh'])).reshape(hb,wb,bs);c=np.ascontiguousarray(A).tobytes()
  N=np.frombuffer(etcpak.compress_bc7(c,t['w'],t['h']),np.uint8).reshape(hb,wb,bs);ch=(A!=a).any(2).reshape(hb,4,wb,4).any((1,3));lin[ch]=N[ch]
  b[o:o+t['blob']]=txlib.swizzle(lin.reshape(hb,wb*bs),wb*bs,hb,1<<t['bh'],t['blob'])
WH=(255,255,255)
# 每個模式的用字：P＝原太平洋位、Q＝原中央位、CS、JS（日本大賽）、SW（澤村賞）、JR（日本紀錄）
V={'M':dict(P='美國聯盟',Q='國家聯盟',CS='季後賽',JS='世界大賽',SW='賽揚獎',JR='聯盟紀錄'),
   'C':dict(P='中華職棒',Q='中華職棒',CS='季後挑戰賽',JS='台灣大賽',SW='最佳投手',JR='聯盟紀錄'),
   'F':dict(P='第二聯盟',Q='第一聯盟',CS='季後賽',JS='總冠軍賽',SW='最佳投手',JR='聯盟紀錄')}
GT=dict(color=WH,strokes=[(5,(16,84,178))],grad=((255,255,255),(186,186,186)))
def title(l,r):
  def f(a,v):
    A=a;A[:]=0
    if r:put(A,(90,0,560,128),l(v),94,**GT);put(A,(600,0,950,128),r,104,**GT)
    else:put(A,(0,0,1024,128),l(v),98,**GT)
  return f
def rank(a,v):
  put(a,(18,0,200,62),'' if CUR=='C' else v['P'],42,(0,90,170),[(5,WH)],((0,140,205),(0,40,120)));put(a,(18,62,200,130),v['Q'],42,(0,120,0),[(5,WH)],((0,165,0),(0,60,0)))
def main_t(k,o,i):
  def f(a,v):a[:]=0;put(a,(50,0,790,130),v[k]+'例行賽',86,WH,[(13,o),(8,i)],((255,255,255),(226,226,226)))
  return f
def common(a,v):
  s=dict(color=WH,strokes=[(3,(16,66,96))]);put(a,(0,0,208,57),v['Q'],40,**s);put(a,(0,57,208,118),'' if CUR=='C' else v['P'],40,**s)
GOLD=dict(color=(255,220,90),strokes=[(6,(20,16,8))],grad=((255,250,150),(200,120,10)))
def alrst(a,v):
  put(a,(60,166,620,250),v['P']+'例行賽',68,**GOLD);put(a,(60,250,620,334),v['Q']+'例行賽',68,**GOLD);put(a,(820,0,1230,84),v['CS'],68,**GOLD);put(a,(820,86,1230,166),v['JS'],68,**GOLD)
BR=((214,170,150),(70,20,6))
def evttl(a,v):
  put(a,(50,320,300,398),v['Q'],44,WH,[(9,(150,235,205)),(6,(80,24,10))]);put(a,(20,420,310,500),v['P'],44,WH,[(9,(140,200,240)),(6,(80,24,10))])
def best9(a,v):
  put(a,(0,548,316,642),v['Q'],70,(96,44,10),[(9,(150,235,205)),(5,WH)],((130,66,20),(60,24,4)));put(a,(322,548,640,642),v['P'],70,(96,44,10),[(9,(150,200,240)),(5,WH)],((130,66,20),(60,24,4)))
def reccs(a,v):
  G,B=(150,235,205),(150,200,240);D=((150,90,50),(40,16,4))
  put(a,(30,6,560,112),v['CS'],78,(96,44,10),[(9,G),(5,WH)],D);put(a,(30,112,560,222),v['Q']+'紀錄',72,WH,[(10,G),(6,(110,54,24))]);put(a,(30,222,560,328),v['CS'],78,(96,44,10),[(9,B),(5,WH)],D);put(a,(12,328,560,438),v['P']+'紀錄',72,WH,[(10,B),(6,(110,54,24))])
  put(a,(120,622,640,736),v['JS']+'紀錄',74,WH,[(11,(250,220,0)),(7,(110,54,24))])
def recmn(a,v):
  s=dict(color=(24,84,140),strokes=[]);put(a,(0,2,216,48),v['P'],38,**s);put(a,(0,52,216,98),v['Q'],38,**s)
def rectop(a,v):put(a,(150,0,640,60),'年度賽季紀錄',50,(0,90,124),[])
def monmvp(a,v):
  s=dict(color=WH,strokes=[(4,(236,180,20)),(2.4,(150,40,30))])
  put(a,(2,62,84,102),v['Q'],20,**s);put(a,(2,112,84,152),v['P'],20,**s)
  S=dict(color=(255,250,214),strokes=[(6,(236,180,20)),(4,(150,40,30))]);put(a,(14,216,420,290),v['SW']+'有力候補',52,**S);put(a,(70,372,400,440),v['JS']+'MVP',50,**S)
def tmtop(a,v):
  for y,k in((0,'JR'),(48,'Q'),(96,'P')):
    A=np.zeros((44,128,4),np.uint8);put(A,(8,4,114,42),v[k],22,WH,[]);r=a[y+8:y+38,12:112];bg=a[y+23,5].copy() if a[y+23,5,3] else np.array([0,0,0,255],np.uint8);r[:]=bg;t=A[8:38,12:112];al=t[...,3:]/255.;r[...,:3]=(t[...,:3]*al+bg[:3]*(1-al)).astype(np.uint8);r[...,3]=np.maximum(r[...,3],t[...,3])
# 聯盟標誌：左欄 (旗底色, 字色, 短字, 長字, 副字)；Q＝原中央位、P＝原太平洋位
MK={'M':dict(Q=((12,44,108),'NL','NATIONAL','LEAGUE',(20,70,160)),P=((186,18,40),'AL','AMERICAN','LEAGUE',(200,24,44))),
    'C':dict(Q=((14,110,70),'中職','中華職棒','CPBL',(14,128,80)),P=((20,84,168),'中職','中華職棒','CPBL',(24,96,190))),
    'F':dict(Q=((120,40,140),'１','第一聯盟','LEAGUE 1',(130,48,156)),P=((206,110,16),'２','第二聯盟','LEAGUE 2',(214,116,20)))}
CUR='M'
def ball(d,cx,cy,r):   # 棒球
  d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(255,255,255,255));w=max(1,int(r*.09))
  for s in(-1,1):d.arc((cx+s*r*1.25-r,cy-r,cx+s*r*1.25+r,cy+r),*((130,230) if s>0 else (-50,50)),fill=(214,40,50,255),width=w)
def badge(k,w,h,rad,inner=None):
  bg,sh,_,_,_=MK[CUR][k];S=8;m=Image.new('RGBA',(w*S,h*S));d=ImageDraw.Draw(m);d.rounded_rectangle((0,0,w*S-1,h*S-1),rad*S,fill=bg+(255,))
  q=np.asarray(m.resize((w,h),Image.LANCZOS)).copy();f=ink(sh,int(h*.62),w*.86,WH,[(max(1,h*.035),tuple(int(c*.45) for c in bg))]);fh,fw=f.shape[:2]
  y0,x0=(h-fh)//2,(w-fw)//2;Y0,X0=max(0,y0),max(0,x0);f=f[Y0-y0:Y0-y0+h-Y0,X0-x0:X0-x0+w-X0];al=f[...,3:]/255.;z=q[Y0:Y0+f.shape[0],X0:X0+f.shape[1]];z[...,:3]=np.where(al>0,f[...,:3]*al+z[...,:3]*(1-al),z[...,:3]).astype(np.uint8);z[...,3]=np.maximum(z[...,3],f[...,3].astype(np.uint8));return q
def icon(k,x,y,w,h,rad):
  def f(a,v):a[y:y+h,x:x+w]=badge(k,w,h,rad)
  return f
def flagtex(k):
  def f(a,v):   # 貼圖 128x128，實際顯示約 3:2
    a[:]=cv2.resize(badge(k,192,128,0),(128,128),interpolation=cv2.INTER_AREA)
  return f
def word(k):
  def f(a,v):
    a[:]=0;_,_,big,sm,c=MK[CUR][k];S=4;m=Image.new('RGBA',(120*S,120*S));ball(ImageDraw.Draw(m),60*S,60*S,46*S);b=np.asarray(m.resize((120,120),Image.LANCZOS)).copy()
    e=cv2.dilate(b[...,3],cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)));o=np.zeros((120,120,4),np.uint8);o[...,:3]=c;o[...,3]=e;al=b[...,3:]/255.;o[...,:3]=(b[...,:3]*al+o[...,:3]*(1-al)).astype(np.uint8);a[68:188,2:122]=o
    put(a,(122,52,512,142),big,84,c,[(7,WH)],None,'l','黑');put(a,(150,140,500,196),sm,40,(40,44,56),[(5,WH)],None,'l','黑')
  return f
P=lambda k:(lambda v:v[k])
J={'PEN_MAIN_MENU.CHK':{162:rank,167:main_t('P',(8,48,60),(40,150,170)),168:main_t('Q',(20,60,20),(40,120,40))},'PEN_RANK.CHK':{0:rank},'D2D_COMMON.CHK':{5:common},
 'D2D_START.CHK':{0:title(P('P'),'例行賽'),5:title(P('CS'),''),6:title(P('JS'),''),7:title(P('Q'),'開幕戰'),8:title(P('P'),'開幕戰'),14:title(P('Q'),'例行賽')},
 'D2D_GT_01.CHK':{0:title(P('P'),'例行賽')},'D2D_GT_06.CHK':{0:title(P('CS'),'')},'D2D_GT_07.CHK':{0:title(P('JS'),'')},'D2D_GT_08.CHK':{0:title(P('Q'),'開幕戰')},'D2D_GT_09.CHK':{0:title(P('P'),'開幕戰')},
 'PEN_AL_RST.CHK':{0:alrst},'PEN_EV_TTL.CHK':{0:evttl},'REC_MN.CHK':{0:rectop,2:recmn},'REC_TEAM_TOP.CHK':{9:tmtop},'REC_MON_MVP.CHK':{4:best9,8:monmvp},'REC_CS.CHK':{5:reccs},'REC_BEST9.CHK':{3:best9},
 'TEAM_CL_H.CHK':{1:flagtex('Q')},'TEAM_PL_H.CHK':{1:flagtex('P')},'TEAMLOGO_13.CHK':{0:word('Q')},'TEAMLOGO_14.CHK':{0:word('P')},'G2D_TM_12.CHK':{0:icon('Q',2,2,60,60,9)},'G2D_TM_13.CHK':{0:icon('P',2,2,60,60,9)},'G2D_TM_T_01.CHK':{0:icon('Q',4,4,38,38,5)},'G2D_TM_T_02.CHK':{0:icon('P',4,4,38,38,5)}}
FIX={'REC_MN.CHK':{0:rectop,2:lambda a,v:recmn(a,dict(P='太平洋聯盟',Q='中央聯盟'))},'D2D_START.CHK':{14:title(lambda v:'中央聯盟','例行賽')}}   # 日職版順便補還沒中文化的
if __name__=='__main__':
  os.makedirs('lgout',exist_ok=True);sh=[]
  for m in(sys.argv[1] if len(sys.argv)>1 else 'MCFJ'):
    CUR=m
    for n,js in(FIX if m=='J' else J).items():
      src=L.read(n);b=bytearray(src);T=list(txlib.locate(src))
      for i,fn in js.items():
        t,o=T[i];a=dec(src,t,o);A=a.copy();fn(A,V.get(m));
        if t['fmt']==32:   # 這張是 BC1：改用 BC1 重編整張
          A=np.dstack([(A[...,:3]*(A[...,3:]/255.)).astype(np.uint8),np.full(A.shape[:2],255,np.uint8)]);lin=np.frombuffer(etcpak.compress_bc1(np.ascontiguousarray(A).tobytes(),t['w'],t['h']),np.uint8);b[o:o+t['blob']]=txlib.swizzle(lin.reshape(t['h']//4,-1),t['w']//4*8,t['h']//4,1<<t['bh'],t['blob'])
        elif t['blob']>t['w']*t['h']:encmip(b,t,o,A)
        else:enc(b,t,o,a,A)
        z=dec(bytes(b),t,o);al=z[...,3:]/255.;q=(z[...,2::-1]*al+90*(1-al)).astype(np.uint8);sh.append((m+n[:-4]+'_%d'%i,q))
      assert len(b)==len(src);open('lgout/'+m+n,'wb').write(b)
  import pickle;pickle.dump(sh,open('lgout/sh.pkl','wb'));print(len(sh))
