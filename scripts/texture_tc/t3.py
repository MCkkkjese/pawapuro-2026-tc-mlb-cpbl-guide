import pickle,re,collections
R=[r for r in pickle.load(open('tex.pkl','rb')) if len(r)>2]
SK=re.compile(r'^(PS_D_|PU_D_|PM_D_|SCN_|LSN_ST|NPFONE|DPFONE|THIL_|BTS|BTL_\d|PT_P|FLAG_|ORIFONT|TEAMLG|PETMK|L\d+D_|LMAP|RABOU|FES_FC|SCS_RENICON|FES_LAP|STAFF)')
stad={r[0] for r in R if r[4] in(71,)}  # 有法線貼圖 = 3D
def keep(r):
    n,nm,w,h,f,bl=r[:6]
    if SK.match(n) or n in stad:return 0
    if f not in(75,0,17,255,2,6,36,69,66):return 0
    if w<48 or h<16:return 0
    return 1
K=[r for r in R if keep(r)];U={}
for r in K:U.setdefault(r[9],r)



