import json,os,glob
f=max(glob.glob(os.path.expanduser('~/Library/Logs/DiagnosticReports/s2arm-host-*.ips')),key=os.path.getmtime)
t=open(f).read();h,b=t.split('\n',1);d=json.loads(b);print(f[-24:],d['captureTime'],d['exception'].get('subtype'))
for x in d['threads'][d['faultingThread']]['frames'][:14]:
  a=d['usedImages'][x['imageIndex']].get('base',0)+x['imageOffset'];print(hex(a),hex(a-0x7802000000) if a>>36==7 else '',x.get('symbol'))
