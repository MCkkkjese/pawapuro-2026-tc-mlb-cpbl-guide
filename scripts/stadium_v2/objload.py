import numpy as np, os, re
def load_obj_by_material(obj_path):
    """Return {mtl: dict(pos[N,3], norm[N,3], uv[N,2]) per-triangle-corner arrays (Konami Y-up, v flipped)}, and mtl info."""
    V=[];VT=[];VN=[];groups={};cur=None
    with open(obj_path,encoding="utf-8",errors="ignore") as f:
        for ln in f:
            if ln.startswith("v "): V.append([float(x) for x in ln.split()[1:4]])
            elif ln.startswith("vt "): VT.append([float(x) for x in ln.split()[1:3]])
            elif ln.startswith("vn "): VN.append([float(x) for x in ln.split()[1:4]])
            elif ln.startswith("usemtl"): cur=ln.split(None,1)[1].strip(); groups.setdefault(cur,[])
            elif ln.startswith("f "):
                c=[]
                for tok in ln.split()[1:]:
                    sp=tok.split("/")
                    c.append((int(sp[0])-1, int(sp[1])-1 if len(sp)>1 and sp[1] else -1, int(sp[2])-1 if len(sp)>2 and sp[2] else -1))
                for k in range(1,len(c)-1): groups.setdefault(cur,[]).append((c[0],c[k],c[k+1]))
    V=np.array(V,np.float32);VT=np.array(VT if VT else [[0,0]],np.float32);VN=np.array(VN if VN else [[0,0,1]],np.float32)
    out={}
    for m,tris in groups.items():
        if not tris: continue
        a=np.array(tris,np.int64)  # T,3,3
        p=V[a[:,:,0]]; t=np.where(a[:,:,1:2]>=0, VT[np.maximum(a[:,:,1],0)], 0.0); n=VN[np.maximum(a[:,:,2],0)]
        # Blender Z-up -> Konami Y-up (X, Z, -Y)
        pos=np.stack([p[...,0],p[...,2],-p[...,1]],-1); nor=np.stack([n[...,0],n[...,2],-n[...,1]],-1)
        uv=t.copy(); uv[...,1]=1.0-uv[...,1]
        out[m]=dict(pos=pos,norm=nor,uv=uv)
    return out
def load_mtl(mtl_path):
    mats={};cur=None
    for ln in open(mtl_path,encoding="utf-8",errors="ignore"):
        s=ln.strip().split(None,1)
        if not s: continue
        if s[0]=="newmtl": cur=s[1]; mats[cur]=dict(Kd=(1,1,1),map=None)
        elif s[0]=="Kd" and cur: mats[cur]["Kd"]=tuple(float(x) for x in s[1].split()[:3])
        elif s[0]=="map_Kd" and cur:
            p=s[1].strip()
            mats[cur]["map"]=p if os.path.isabs(p) else os.path.join(os.path.dirname(mtl_path),p)
    return mats
