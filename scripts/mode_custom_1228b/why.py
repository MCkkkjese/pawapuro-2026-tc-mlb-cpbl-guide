import json,sys,glob,os,re
Z='/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b/'
base=int(open(Z+'base.txt').read().split()[1])
t=open(Z+'host.log','rb').read().decode('utf8','replace')
for l in t.splitlines():
  if '崩溃原始现场' in l:
    print(l[:120]);pc=int(re.search(r'pc (\w+)',l)[1],16);lr=int(re.search(r'lr (\w+)',l)[1],16);print('pc',hex(pc-base),'lr',hex(lr-base));print(l[120:900]);break
i=t.find('崩溃原始现场');print(t[i+900:i+3000])
F=max(glob.glob(os.path.expanduser('~/Library/Logs/DiagnosticReports/s2arm-host*')),key=os.path.getmtime)
s=open(F).read();j=json.loads(s[s.index('\n'):]);th=j['threads'][j['faultingThread']];print(F);print([hex(j['usedImages'][f['imageIndex']]['base']+f['imageOffset']-base) for f in th['frames'][6:26]])
