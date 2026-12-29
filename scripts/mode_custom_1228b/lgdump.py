# 找出含聯盟名稱的貼圖（依日文原圖 md5），取現行中文版內容
import sys,os,hashlib,json
R='/Volumes/威中Mac/實況野球2026'
sys.path[:0]=['.',R+'/貼圖中文化']
os.environ['LIVE_RDI']=R+'/TheShow球場/備份_1224_034121/RES00.RDI'
import 圖檔 as G,txlib,numpy as np,cv2,struct
import live
D=R+'/模式測試/mods/S2Arm_Stadium_Mod/romfs/cdvdroot'
W={'PEN_MAIN_MENU.CHK':'724a1f 1a9d69 5e12e2','PEN_RANK.CHK':'88daa1','D2D_COMMON.CHK':'41e25d','D2D_START.CHK':'6c81b3 feff5d ebfe1b','D2D_S_START.CHK':'4051e6 7622cc d4efc3 382100','D2D_GT_01.CHK':'7aaa54','D2D_GT_08.CHK':'c088dd','D2D_GT_09.CHK':'78de7d','PEN_AL_RST.CHK':'cc1fad','PEN_EV_TTL.CHK':'db7015','REC_MN.CHK':'4970f2','REC_TEAM_TOP.CHK':'3019d6','REC_MON_MVP.CHK':'e3ea41','REC_CS.CHK':'fe85e3','REC_BEST9.CHK':'59812a','CHAMP_EV_N.CHK':'09b106 cc8a2b 456143 6f712d'}
L=live.Live(orig=True);out=[]
def main():
  for n,hs in W.items():
    if n not in L.e:print('無',n);continue
    old=L.read(n);new=G.read(D,n);hs=hs.split();print(n,len(old),len(new))
    for i,(t,o) in enumerate(txlib.locate(old)):
      m=hashlib.md5(old[o:o+t['blob']]).hexdigest()
      if m[:6] in hs or m[:8] in hs:
        t2,o2=list(txlib.locate(new))[i];out.append((n,i,t['name'],m,t['w'],t['h'],t['fmt'] if 'fmt' in t else None,o,o2));print('  ',out[-1])
        a=np.asarray(txlib.decode_bc7(new,t2,o2)).copy();np.save('lg/%s_%d.npy'%(n[:-4],i),a)
  json.dump(out,open('lg/list.json','w'))
main()
