import sys,collections
sys.path.insert(0,"/Volumes/威中Mac/Switch模擬器相關/重做實況野球/球場工具v2")
import chkmodel, build_cpbl_mod
rdi=build_cpbl_mod.RepackRdiIndex()
KEEP=("p01_ground","sky","kumo","cloud","sora")
for n in ("DKOBE.CHK","NKOBE.CHK"):
    _,raw=rdi.read_chk(n); M=chkmodel.parse(raw)
    kept=[m for m in M['mats'] if m['mesh'] and any(k in m['mesh']['name'].lower() for k in KEEP)]
    kept_tex={t for m in kept for s in m['subs'] for t in s}
    op=[m for m in M['mats'] if m['mesh'] and m['flags']==32 and m['nsub']==1 and m['mesh']['stride']==60 and len(m['mesh']['vtx_counts'])==1
        and not any(k in m['mesh']['name'].lower() for k in KEEP+("bench","shadow"))]
    al=[m for m in M['mats'] if m['mesh'] and m['flags'] in (176,177,144,128) and m['nsub']==1 and m['mesh']['stride']==60 and len(m['mesh']['vtx_counts'])==1]
    pool75=[t for t in M['tex'] if t['fmt']==75 and t['idx'] not in kept_tex]
    pool71=[t for t in M['tex'] if t['fmt']==71 and t['idx'] not in kept_tex]
    print(n,"mats",len(M['mats']),"kept",len(kept),"opaque pool",len(op),"alpha pool",len(al),"tex75 pool",len(pool75),"tex71 pool",len(pool71))
    print("  alpha:",[(m['flags'],m['mesh']['name'][6:]) for m in al])
    print("  op groups:",collections.Counter(m['mesh']['name'].split('_')[1] for m in op))
