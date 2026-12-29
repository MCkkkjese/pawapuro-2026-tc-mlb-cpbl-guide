"""唯讀存取 MLB The Show 26 的 romfs.std：index()、read(path)、extract(prefix)"""
import struct,os,pickle,sys
SRC='/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/mlb26_unpack/romfs.std'
H=os.path.dirname(os.path.abspath(__file__));C=H+'/索引.pkl'
def index():
    if os.path.exists(C):return pickle.load(open(C,'rb'))
    with open(SRC,'rb') as f:
        q=struct.unpack('<10Q',f.read(0x50));f.seek(q[3]);D=f.read(q[4]);f.seek(q[7]);F=f.read(q[8]);base=q[9]
    out={};st=[(0,'')];N=0xffffffff
    while st:
        o,p=st.pop();_,sib,cd,cf,_,nl=struct.unpack_from('<6I',D,o);n=D[o+24:o+24+nl].decode('utf8','replace');me=p+n+'/' if n else p
        if sib!=N:st.append((sib,p))
        if cd!=N:st.append((cd,me))
        while cf!=N:
            _,cs,a,z,_,nl=struct.unpack_from('<IIQQII',F,cf);out[me+F[cf+32:cf+32+nl].decode('utf8','replace')]=(base+a,z);cf=cs
    pickle.dump(out,open(C,'wb'));return out
IDX=index()
def read(p):
    a,z=IDX[p]
    with open(SRC,'rb') as f:f.seek(a);return f.read(z)
def extract(pre):
    for p in IDX:
        if p.startswith(pre):
            o=H+'/抽出/'+p;os.makedirs(os.path.dirname(o),exist_ok=True);open(o,'wb').write(read(p))
if __name__=='__main__':
    print(len(IDX),sum(z for _,z in IDX.values())/1e9)
    for a in sys.argv[1:]:extract(a)
