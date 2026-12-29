# 把目前所有修改熱套進執行中的測試遊戲
import patch_gen,patch_pen,sys
P=patch_gen.patches()+patch_pen.patches()
try:
  import patch_more,patch_myl,patch_cmp,patch_sch,patch_star,patch_uni;P+=patch_more.patches()+patch_myl.patches()+patch_cmp.patches()+patch_sch.patches()+patch_star.patches()+patch_uni.patches()
except ImportError:pass
import os;sys.path.insert(0,'t30')
import build30;P+=build30.patches()
import patch_lgo,patch_unj,patch_nm;P+=patch_lgo.patches()+patch_unj.patches()+patch_nm.patches()
import patch_save;P+=patch_save.patches();import patch_home;P+=patch_home.patches()
import patch_night;P+=patch_night.patches();import patch_pos;P+=patch_pos.patches();import patch_crowd,patch_song;P+=patch_crowd.patches()+patch_song.patches()
import abbr,patch_bar,patch_age,patch_ucode,patch_menu,patch_txt,patch_lg,patch_farm,patch_img;import patch_ab2,patch_js,patch_help;P+=patch_help.patches();P+=patch_js.patches();P+=patch_ab2.patches()+patch_img.patches()+patch_farm.patches()+patch_txt.patches()+patch_lg.patches()+patch_menu.patches()+patch_ucode.patches()+abbr.patches()+patch_bar.patches()+patch_age.patches();import patch_scene;P+=patch_scene.patches(patch_img.LO+12);import patch_cam;P+=patch_cam.patches();import patch_myl_menu,patch_cmp_menu;P+=patch_myl_menu.patches()+patch_cmp_menu.patches()
for a,m in((0x1a59840,0x1a59830),):pass
if __name__=='__main__':
  import mem;b=mem.b()
  for a,c in P:mem.code(b+a,c)
  print(len(P),'處')
