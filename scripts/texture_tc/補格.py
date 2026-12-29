"""補譯.txt ＋ 補_auto.pkl → 補格.pkl（build.py 會讀）。整詞一律用整詞的框，同框只畫一次"""
import pickle,re,collections
from work import V,K,N;from obox import B
F,left=pickle.load(open('補_auto.pkl','rb'));R=pickle.load(open('併塊.pkl','rb'));I=pickle.load(open('補清單.pkl','rb'));D={int(l.split('=',1)[0]):l.rstrip('\n').split('=',1)[1] for l in open('補譯.txt') if '=' in l}
EX=collections.defaultdict(list)
def add(k,tc,wh=False,hit=None):
    m,x0,y0,x1,y1,t,c,w=R[k];b=[x0,y0,x1,y1];w=w or []
    for q in B.get(m,[]):
        if q[2]-4<(x0+x1)/2<q[4]+4 and q[3]-4<(y0+y1)/2<q[5]+4 and (wh or hit and N(q[0])==hit and (q[4]-q[2])>1.15*(x1-x0)):b=[min(b[0],int(q[2])),min(b[1],int(q[3])),max(b[2],int(q[4])),max(b[3],int(q[5]))]
    if V[m][0]=='G2D_COMMON.CHK' and tc=='變速球':tc='攻守交換'
    L=EX[m]
    for i,o in enumerate(L):
        if o[5]==tc and min(o[2],b[2])-max(o[0],b[0])>.5*min(o[2]-o[0],b[2]-b[0]) and min(o[3],b[3])-max(o[1],b[1])>.5*min(o[3]-o[1],b[3]-b[1]):
            L[i]=(min(o[0],b[0]),min(o[1],b[1]),max(o[2],b[2]),max(o[3],b[3]),o[4],tc);return
    L.append((*b,(w[0] if w else t),tc))
SK=re.compile('^(FES_SSCBASE|FES_MGR_NAME|FES_TNM|FES_BOOK|LIFE_GIRLSFILE|COL_|DEBUG|TEAM|SCBD|VERSUS_ST)')
for i,(k,ks,v) in I.items():
    tc=D.get(i,'')
    if tc:
        for q in ks:add(q,tc.lstrip('+'),tc[0]=='+')
for k,v in F.items():
    if v[3]==1 and not SK.match(V[R[k][0]][0]):add(k,v[2],hit=v[0])
# 純漢字、字距太開而被切成單字的（情 報、昇 進…）
from cells import C;from tr import tr
KJ={'情報':'資訊','昇進':'晉升'};nk=0;show=collections.Counter()
for m,qs in C.items():
    if SK.match(V[m][0]) or V[m][0].startswith(('VERSUS','SCS_REN')):continue
    for q in B.get(m,[]):
        w=N(q[0])
        if K.search(w) or not 2<=len(w)<=8 or q[1]<.25:continue
        tc=KJ.get(w) or tr(w)
        if not tc:continue
        inn=[c for c in qs if q[2]-4<(c[0]+c[2])/2<q[4]+4 and q[3]-4<(c[1]+c[3])/2<q[5]+4]
        if len(inn)<2 or any(len(c[4])>1 for c in inn) or any(tr(c[4]) for c in inn if len(c[4])>1):continue
        b=[int(min(c[0] for c in inn)),int(min(c[1] for c in inn)),int(max(c[2] for c in inn)),int(max(c[3] for c in inn))]
        if any(min(o[2],b[2])>max(o[0],b[0]) and min(o[3],b[3])>max(o[1],b[1]) for o in EX.get(m,[])):continue
        EX[m].append((*b,w,tc));nk+=1;show[(w,tc)]+=1
print('純漢字',nk,show.most_common(60))
# 自動做不好的改在 手工3.py
for m in [m for m in EX if m.startswith(('501663','1361b6'))]:del EX[m]
pickle.dump(dict(EX),open('補格.pkl','wb'));print('補格',sum(map(len,EX.values())),'貼圖',len(EX))
