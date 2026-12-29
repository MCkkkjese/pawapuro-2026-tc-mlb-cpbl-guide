# 把目前所有修改熱套進執行中的測試遊戲
import patch_gen,patch_pen,sys
P=patch_gen.patches()+patch_pen.patches()
try:
  import patch_more,patch_myl,patch_cmp,patch_sch,patch_star,patch_uni;P+=patch_more.patches()+patch_myl.patches()+patch_cmp.patches()+patch_sch.patches()+patch_star.patches()+patch_uni.patches()
except ImportError:pass
import os;sys.path.insert(0,'t30')
import build30;P+=build30.patches()
import abbr,patch_bar,patch_age,patch_ucode,patch_menu,patch_txt;P+=patch_menu.patches()+patch_ucode.patches()+abbr.patches()+patch_bar.patches()+patch_age.patches()
for a,m in((0x1a59840,0x1a59830),):pass
if __name__=='__main__':
  import mem;b=mem.b()
  for a,c in P:mem.code(b+a,c)
  print(len(P),'處')
