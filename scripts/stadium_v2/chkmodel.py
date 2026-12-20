"""Parse a Pawapuro stadium CHK: SINF material table (all sub-materials), textures, GEOX meshes."""
import sys, struct
sys.path.insert(0,"/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/work")
sys.path.insert(0,"/Volumes/威中Mac/Switch模擬器相關/重做實況野球/實況野球3D球場工具")
import chklib, geox_tool
REC=0x2d8
def parse(raw):
    P=chklib.parse(raw); chunks=P['chunks']
    tex=[]; geo_by_chunk={}
    tex_chunk_to_idx={}
    for i,(cp,sz,ct) in enumerate(chunks):
        if ct==b'NX  SUR ':
            tex_chunk_to_idx[cp]=len(tex)
            tex.append(dict(idx=len(tex),chunk_i=i,chunk=cp,name=raw[cp+32:cp+64].split(b'\0')[0].decode(),
                            w=struct.unpack_from('<I',raw,cp+64)[0],h=struct.unpack_from('<I',raw,cp+68)[0],fmt=raw[cp+0x54]))
    meshes=geox_tool.parse_geox_meshes(raw)
    for m in meshes: geo_by_chunk[m['chunk_i']]=m
    # GPU slot index for each texture (sizes[] order = chunk order of NX SUR + GEOX)
    slot=0
    for i,(cp,sz,ct) in enumerate(chunks):
        if ct==b'NX  SUR ':
            tex[tex_chunk_to_idx[cp]]['slot']=slot; slot+=1
        elif ct[:4]==b'GEOX': slot+=1
    sinf_cp=chunks[0][0]; assert raw[sinf_cp+16:sinf_cp+20]==b'SINF'
    nmat=struct.unpack_from('<I',raw,sinf_cp+0x1c)[0]
    mats=[]
    o=sinf_cp+0x90
    for k in range(nmat):
        h,fl,gi=struct.unpack_from('<III',raw,o)
        nsub=struct.unpack_from('<I',raw,o+0x20c)[0]
        subs=[]
        for s in range(nsub):
            ids=list(struct.unpack_from('<16H',raw,o+12+s*0x20))
            subs.append([x for x in ids if x!=0xffff])
        mats.append(dict(k=k,off=o,flags=fl,geo_chunk=gi,nsub=nsub,subs=subs,mesh=geo_by_chunk.get(gi)))
        o+=REC
    return dict(P=P,tex=tex,meshes=meshes,mats=mats,geo_by_chunk=geo_by_chunk)
