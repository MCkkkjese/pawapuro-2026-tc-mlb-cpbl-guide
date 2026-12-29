"""python 單面.py [apply] CHK名…  換成新模型的網格一律打開「背面不畫」(材質+0 的 0x200)。原廠零件不動"""
import sys,struct,os;sys.path[:0]=['.','../libs','../球場工具v2'];import chkmodel,gds
def go(n,ap):
    p=f'輸出/{n}.CHK';r=open(p,'rb').read();o=gds.raw(n+'.CHK',0);O={e['name']:e for e in chkmodel.parse(o)['meshes']};b=bytearray(r);c=0;hid=0
    for m in chkmodel.parse(r)['mats']:
        e=m['mesh']
        if not e:continue
        q=O.get(e['name']);same=q and (q['v_cnt'],q['i_cnt'])==(e['v_cnt'],e['i_cnt'])
        if same or '_p01_' in e['name']:continue
        v,=struct.unpack_from('<I',b,m['off'])
        if not v&0x200:struct.pack_into('<I',b,m['off'],v|0x200);c+=1
        hid+=1
    if ap:open(p,'wb').write(b)
    print(n,'換過的網格',hid,'補開關',c)
if __name__=='__main__':
    ap=sys.argv[1]=='apply'
    for n in sys.argv[1+ap:]:go(n,ap)
