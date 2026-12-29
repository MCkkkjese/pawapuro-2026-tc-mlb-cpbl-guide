"""（1227b 起停用：輸出/光線 改放原廠檔。這裡的數值是在內野全黑時調的，會讓白天像傍晚）
python 光線.py  → 輸出/光線/SCN_*.CHK"""
import sys,os,struct,numpy as np;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/../球場工具v2',H+'/../libs',H+'/../../拆包遊戲/pawapuro2026/work']
import chklib,rdblib
from 裝球場 import rdi
G={'06':(.120,.048),'13':(.073,.063),'15':(.110,.046),'16':(.099,.051),'17':(.075,.060),'26':(.095,.051),'27':(.126,.063),'28':(.105,.055),'29':(.093,.049),'30':(.090,.052),'39':(.115,.044)}
def patch(b,k):
    P=chklib.parse(b);o=[cp for cp,sz,ct in P['chunks'] if b[cp:cp+4]==b'LPRM' and sz==560];assert len(o)==1;o=o[0];b=bytearray(b);f=np.frombuffer(b,'<f4',132,o+32).copy();Ld,Ln=G[k];e=(.80,1.08) if k=='06' else (.85,1.15);sun=.6 if k=='06' else .52
    R=[[5000,1,1,1,1,sun/5000,4,-16,Ld*e[0],Ld*e[1],1],[8000,1,1,1,1,.55/8000,4,-16,Ld*(e[0]+.03),Ld*(e[1]-.1),1]]+[[1,1,1,1,1,1,1,-16,Ln*1.7,Ln*2.2,1e-4]]*2
    for r in range(4):f[13+11*r:24+11*r]=R[r]
    for q,v in zip((57,64,71,78,85,92),(.02,.04,.08,.02,.04,.08)):f[q]=v
    b[o+32:o+560]=f.astype('<f4').tobytes();return bytes(b)
if __name__=='__main__':
    ri=rdblib.RdiIndex();os.makedirs(H+'/輸出/光線',exist_ok=True);n=0
    for e in sorted(rdi()[2]):
        if e[0][:4]=='SCN_' and e[0][4:6] in G and e[0].endswith('.CHK'):
            b=ri.read_chk(e[0])[1]
            try:c=patch(b,e[0][4:6])
            except AssertionError:print('沒有 LPRM，略過',e[0]);continue
            d=[i for i in range(0,len(b),4) if b[i:i+4]!=c[i:i+4]] if n==0 else [];assert len(b)==len(c);open(H+'/輸出/光線/'+e[0],'wb').write(c);n+=1
            if d:print(e[0],'改動',len(d),'個數值，位置',hex(d[0]),hex(d[-1]),'旗標',hex(e[3]))
    print('光線檔',n)
