# 補修殘留日文貼圖（日職原檔與 M/C/F 三種模式檔都改）→ lgput/
import sys,os;sys.path.insert(0,'.')
import lgimg as g,txlib,numpy as np,cv2
put,WH=g.put,g.WH;DK=(38,38,42);GR=((255,255,255),(214,214,214))
def date(a):
  for (x,y),c in zip([(4,11),(64,9),(123,9),(3,81),(64,81),(124,82),(189,84)],'一二三四五六日'):
    if c!='日':put(a,(x-2,y-6,x+59,y+62),c,48,WH,[(4,DK)],None,'c','黑')
def com2(a):put(a,(0,0,192,38),'調查委託書',35,(8,8,8),[])
def com5(a):put(a,(68,2,184,52),'持有金',36,(250,226,70),[(6,(150,96,30)),(3,(96,58,12))])
def com8(a):put(a,(0,49,135,86),'擅長領域',33,(28,112,190),[])
def g9(t):return lambda a:put(a,(0,0,256,64),t,46,WH,[(6,DK)],None,'c','黑')
def kan(a):
  bar=a[:,112:113].copy();a[8:74,116:290]=np.where(bar[8:74,:,3:]>200,bar[8:74],0) ;w=np.zeros((60,200,4),np.uint8);put(w,(0,0,200,60),'監督比賽',46,WH,[(5,(70,40,20)),(3,(12,12,14))],GR);x,y=114,8
  al=w[...,3:]/255.;s=a[y:y+60,x:x+200].astype(float);o=s.copy();oa=s[...,3:]/255.;na=al+oa*(1-al);o[...,:3]=np.where(na>0,(w[...,:3]*al+s[...,:3]*oa*(1-al))/np.maximum(na,1e-3),0);o[...,3:]=na*255;a[y:y+60,x:x+200]=o.astype(np.uint8)
def award(a):
  a[:76,95:735]=0;row=a[122:123,200:201].copy();a[76:122,166:672]=row
  w=np.zeros((130,600,4),np.uint8);put(w,(0,0,600,130),'年度頒獎典禮',92,(240,210,90),[(12,(40,0,6)),(6,(150,0,20))],((196,146,24),(252,232,150)),'c','黑');x,y=116,0
  al=w[...,3:]/255.;s=a[y:y+130,x:x+600].astype(float);oa=s[...,3:]/255.;na=al+oa*(1-al);s[...,:3]=np.where(na>0,(w[...,:3]*al+s[...,:3]*oa*(1-al))/np.maximum(na,1e-3),0);s[...,3:]=na*255;a[y:y+130,x:x+600]=s.astype(np.uint8)
def scl(a):
  put(a,(2,898,380,1022),'年度頒獎典禮',92,(255,130,20),[(9,WH),(7,(70,20,0))],((255,190,110),(255,90,0)))
  put(a,(388,898,764,1022),'年度頒獎典禮',92,(150,150,150),[(9,WH),(7,(24,24,24))],((190,190,190),(130,130,130)))
JB={'PEN_MAIN_DATE.CHK':{1:date},'PEN_COM.CHK':{2:com2,5:com5,8:com8},'PEN_SCL.CHK':{3:scl},'PEN_MAIN_MENU.CHK':{9:g9('第9戰'),21:g9('第6戰'),63:kan,180:award}}
if __name__=='__main__':
  sh=[]
  for n,js in JB.items():
    for m in ['']+[k for k in 'MCF' if os.path.exists('lgput/'+k+n)]:
      src=open('lgput/'+m+n,'rb').read() if m else g.L.read(n);b=bytearray(src);T=list(txlib.locate(src))
      for i,fn in js.items():
        t,o=T[i];a=g.dec(src,t,o);A=a.copy();fn(A);(g.encmip if t['blob']>t['w']*t['h'] else None) and g.encmip(b,t,o,A) if t['blob']>t['w']*t['h'] else g.enc(b,t,o,a,A)
        if not m:
          z=g.dec(bytes(b),t,o);z=z[880:1040] if n=='PEN_SCL.CHK' else z;al=z[...,3:]/255.;q=(z[...,2::-1]*al+90*(1-al)).astype(np.uint8);w=np.zeros((q.shape[0]+4,1030,3),np.uint8);w[:q.shape[0],:q.shape[1]]=q;sh.append(w)
      assert len(b)==len(src);open('lgput/'+m+n,'wb').write(b)
  cv2.imwrite('m.jpg',np.vstack(sh))
