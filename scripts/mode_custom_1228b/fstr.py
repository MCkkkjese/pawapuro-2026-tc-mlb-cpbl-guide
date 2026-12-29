import sys
b=open('/Volumes/威中Mac/實況野球2026/模式測試/mac/main.patched.bin','rb').read()
for s in sys.argv[1:]:
  k=s.encode();i=b.find(k)
  while i>=0:
    a=b.rfind(b'\0',0,i)+1;e=b.find(b'\0',i);print(hex(a),b[a:e].decode('utf8','replace')[:120].replace('\n','/'));i=b.find(k,e)
