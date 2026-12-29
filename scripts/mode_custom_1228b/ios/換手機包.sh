#!/bin/zsh
# 把 ios/main、ios/i1 換進手機包並重簽；之後要「推到 iPhone」
cd /Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b
PYTHONDONTWRITEBYTECODE=1 /Applications/S2Arm.app/Contents/Resources/Runtime/python/bin/python3 - <<'E'
import sys,os,shutil
sys.path.insert(0,'/Applications/S2Arm.app/Contents/Resources/Engine/pack/jobs')
from pathlib import Path
import programs as p
L=Path('/Volumes/威中Mac/本地switch'); D=L/'tool-cache/cache/programs/01007E8023F36000'; I=Path('ios')
for f in ('patched.bin','fixups.tsv','gates.tsv','sites.tsv','gaps.tsv','widen.tsv'):
    t=D/'kit'/('main.'+f+'.tmpx'); shutil.copyfile(I/'i1'/('main.'+f),t); os.replace(t,D/'kit'/('main.'+f))
t=D/'exefs/main.tmpx'; shutil.copyfile(I/'main',t); os.replace(t,D/'exefs/main')
x=D/'exefs'; fs=[x/n for n in os.listdir(x) if n in p.MODULES or n=='main.npdm']
a=L/'.programs/01007E8023F36000/exefs.tar.zst'; p._write(a,x,fs); print([f.name for f in fs],a.stat().st_size)
import tarfile,io
t=tarfile.open(fileobj=io.BytesIO(p._decompress(a.read_bytes()))); print('核對',all(t.extractfile(m).read()==(x/m.name).read_bytes() for m in t.getmembers()),p.build_matches(x,D/'kit'))
E
/Applications/S2Arm.app/Contents/Resources/s2armctl selfsign 01007E8023F36000 2>&1 | tail -8
