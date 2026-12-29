import os,glob
S='/Volumes/威中Mac/Switch模擬器相關/';R=S+'重做實況野球/';T=R+'TheShow球場/'
L=[T+x for x in('輸出_清場0','輸出_1223k','輸出_1224f','輸出_1224g','輸出_1224i','輸出_1224j','輸出_光線_1227a備份','暫存_整排')]
L+=[T+'備份_整檔_'+x for x in('1224i','1224j','1225a','1225b','1225c','1225d')]+[T+'備份_輸出_1225'+x for x in 'abcde']
L+=[R+x for x in('backup_before_cpbl29_1222','backup_main_before_lineups_1797943180.bin','備份_安裝1227b前','備份_安裝1227c前','備份_安裝1227d前','備份_安裝1228a前','待安裝_1222c','待安裝_1224k','球場細節圖_1224c.zip','模式測試/mods_空','ootp_v27_pack')]
L+=[S+'拆包遊戲/mlb26_unpack',S+'拆包遊戲/prospi2021',S+'漢化遊戲/實況野球2026-2027_繁中_中職MLB30隊_真應援最終版.nsp','/Volumes/威中Mac/翻譯工作/pawapuro2024_cn']
