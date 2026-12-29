import mem,numpy as np,sys,struct,json
def find():
    r=[];sig=struct.pack('<2f',*np.frombuffer(open('scn2/SCN_06NF.CHK','rb').read(),'<f4',2,open('scn2/SCN_06NF.CHK','rb').read().find(b'LPRM')+36))
    for a,z,p in mem.regs():
        if 0x4000<=z<=0x20000000 and p&2 and a>=0x7000000000:
            for q in range(0,z,1<<24):
                try:d=mem.rd(a+q,min((1<<24)+8,z-q))
                except Exception:continue
                i=d.find(sig)
                while i>=0:r.append(a+q+i-4);i=d.find(sig,i+4)
    return r
if __name__=='__main__':
    b=mem.b();R=find();d=mem.rd(b+0x5a00000,0x5940000);sig=struct.pack('<2f',34.68,135.07);i=d.find(sig)
    while i>=0:R.append(b+0x5a00000+i-4);i=d.find(sig,i+4)
    print([hex(x) for x in R]);json.dump(R,open('cz/lprm.json','w'))
    for a in R:print(hex(a),np.frombuffer(mem.rd(a,57*4),'<f4').round(3).tolist())
