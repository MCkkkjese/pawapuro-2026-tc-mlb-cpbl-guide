import sys,os;R='/Volumes/威中Mac/實況野球2026'
sys.path[:0]=['.',R+'/貼圖中文化']
import 圖檔 as G,txlib
D=R+'/模式測試/mods/S2Arm_Stadium_Mod/romfs/cdvdroot'
G.K.D=D;E=G.K.rdi(D+'/RES00.RDI')[2]
N=[e[0] for e in E if e[0].startswith('PEN_') and any(k in e[0] for k in('EV','HP','HELP','YEAR','FLOW','SCH','INTRO','TUTO','EXP','OPEN','OP_'))]
print(N)
for n in N:
  try:
    b=G.rd(D+'/RES10.RDB',next(e for e in E if e[0]==n));print(n,len(b),[(i,t['name'],t['w'],t['h']) for i,(t,o) in enumerate(txlib.locate(b))][:14])
  except Exception as x:print(n,'x',x)
