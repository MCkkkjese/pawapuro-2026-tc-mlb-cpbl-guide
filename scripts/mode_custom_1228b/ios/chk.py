import sys,tarfile,io,json,glob,os,zstandard
B='/Volumes/威中Mac/實況野球2026/備份_手機版換程式前/'
M='/Volumes/威中Mac/本地switch/'
new=open('ios/i1/main.patched.bin','rb').read();old=open(M+'games/2026-2027/image/mac/main.patched.bin.stadium_names.bak','rb').read()
for f in glob.glob(M+'S2Arm 游戏包/*.s2arm')+glob.glob(B+'*.s2arm'):
    t=tarfile.open(fileobj=io.BytesIO(zstandard.ZstdDecompressor().stream_reader(open(f,'rb')).read()));ms=t.getmembers()
    j=json.load(t.extractfile(ms[0]));print(os.path.getsize(f),{k:v for k,v in j.items() if k in('signer','image_sha256','format','rewriter_id','team')},len(ms))
    d=[m for m in ms if m.name.endswith('.dylib')][0];b=t.extractfile(d).read()
    for nm,s in(('新',new),('原',old)):
        x=b.find(s[0x2a4000:0x2a8000]);y=b.find(s[0x3000000:0x3004000])
        print(nm,'程式區',x>0 and b[x:x+0x2bd8000]==s[0x2a4000:0x2a4000+0x2bd8000],'唯讀區',y>0 and b[y:y+0x2000000]==s[0x3000000:0x5000000])
