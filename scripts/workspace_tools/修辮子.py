"""把髮型代碼 34（遊戲裡是辮子，舊對照表誤寫成短髮微蓬）從不該有的人身上拿掉。輸出 辮子修正/SEN_*.CHK 與清單"""
import sys,struct,csv,os;sys.path[:0]=['.','../TheShow球場']
import lgimg as g
nm=lambda r:r[:84].split(b'\0')[0].decode('utf8','replace');H=lambda r:(struct.unpack_from('<Q',r,0x1c8)[0]>>47)&255;FX=lambda r:struct.unpack_from('<H',r,0x1c0)[0]
W={};b=g.L.read('SEN_WBC.CHK')
for o in range(0x20,len(b)-523,524):
    r=b[o:o+524]
    if nm(r) and not FX(r):W.setdefault(nm(r),H(r))
KEEP={'張育成'};REAL={'F.Tatis Jr.','C.Abrams','M.Harris II','L.Butler','A.Uribe','E.De La Cruz'}
os.makedirs('辮子修正',exist_ok=True);L=[]
for n in('SEN_SCS.CHK','SEN_OB.CHK','SEN_JPN.CHK'):
    b=bytearray(g.L.read(n));o0=bytes(b)
    for i in range((len(b)-32)//524):
        o=32+i*524;r=bytes(b[o:o+524]);a=nm(r)
        if not a or FX(r):continue
        h=H(r);t=None
        if a in REAL and h not in(34,52):t=W.get(a) if W.get(a) in(34,52) else 34
        elif a in('C.Rafaela','W.Abreu'):t=W[a]
        elif h==34 and a not in KEEP:
            t=W.get(a)
            if t in(None,34):t=(39,93,2,72)[i%4] if a[0]>'z' or a in('K.Senga','H.Lee') else (97,127,74)[i%3]
        if t and t!=h:
            w=struct.unpack_from('<Q',b,o+0x1c8)[0];struct.pack_into('<Q',b,o+0x1c8,w&~(255<<47)|t<<47);L.append((n,i,a,h,t))
    d=[k for k in range(len(b)) if b[k]!=o0[k]];assert all(0x1c8<=(k-32)%524<0x1d0 for k in d);open('辮子修正/'+n,'wb').write(b)
csv.writer(open('../data_2026/辮子修正_1229b.csv','w',encoding='utf-8-sig')).writerows([('檔','編號','球員','原髮型','新髮型')]+L)
print(len(L));print([x[2:] for x in L if x[4] in(34,52)]);print([x[2:] for x in L][:70])
