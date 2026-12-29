# 小販/、燈/ → 遊戲檔名，放進 球場裝/
import os,re,sys,shutil
Z='/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b/';H='/Volumes/威中Mac/實況野球2026/TheShow球場/'
ST=eval(re.search(r'^ST=(dict\(.*?\))\n',open(H+'裝球場.py').read(),re.M)[1]);os.makedirs(Z+'球場裝',exist_ok=True);n=0
A={x for x in open(Z+'names.txt').read().split()}
for c,(s,k) in ST.items():
  for y in('','HS','NM'):
    if f'SPECT{k}{y}.CHK' in A and os.path.exists(Z+f'小販/SPECT_{s}.CHK'):
      d=Z+f'球場裝/SPECT{k}{y}.CHK';os.path.exists(d) and os.remove(d);os.link(Z+f'小販/SPECT_{s}.CHK',d);n+=1
  if os.path.exists(Z+f'燈/N{s}.CHK'):
      d=Z+f'球場裝/N{s}.CHK';os.path.exists(d) and os.remove(d);os.link(Z+f'燈/N{s}.CHK',d);n+=1
print(n)
