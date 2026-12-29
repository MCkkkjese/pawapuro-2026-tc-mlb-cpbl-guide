import sys;R='/Volumes/威中Mac/實況野球2026'
sys.path[:0]=['.',R+'/貼圖中文化']
import 圖檔 as G,txlib,cv2,numpy as np
D=R+'/模式測試/mods/S2Arm_Stadium_Mod/romfs/cdvdroot'
for k in('FL00','FL01','FL02','FL03'):
  b=G.read(D,'PEN_EV_%s.CHK'%k);t,o=list(txlib.locate(b))[0];print({x:v for x,v in t.items() if x!='name'},o)
  a=np.asarray(txlib.decode_bc7(b,t,o)).copy();np.save('ios/%s.npy'%k,a)
  s=a[...,:3]*(a[...,3:]/255.)+np.array([90,90,90])*(1-a[...,3:]/255.);cv2.imwrite('ios/%s.png'%k,s[...,::-1]);cv2.imwrite('ios/%s_s.jpg'%k,cv2.resize(s[...,::-1],(900,900),interpolation=cv2.INTER_AREA))
