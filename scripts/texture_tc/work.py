import re,collections,unicodedata
from obox import V,B
J=re.compile('[ぁ-んァ-ヶ一-龥]');K=re.compile('[ぁ-んァ-ヶ]')
SKIP=re.compile(r'^(CSN|RSB|PEN_BG_S|PEN_BG_E|CMP_BG_|ATL_BG|ORG_AUD|SCBDTEX|SCOREBOARD|HSIM_BGBASE|HSIM_BG|SCSMAPMDL|LEG_WBC_BOOK|UTL_FACE|LIFE_BG|SCS_BU|SCS_RENI|LIVE_STG|SSC_ONMTP|RSB|AVN|FES_BOSS_F|G2D_HIGHSPEED|SCS_END|PEN_FA_BG|COMMON_2D_TM|ORG_ICON|LIFE_FA|FES_BG|FES_SPS_BG)')
N=lambda s:unicodedata.normalize('NFKC',s).replace(' ','').replace('　','')
def items():
    for m,ts in B.items():
        r=V[m]
        if SKIP.match(r[0]):continue
        t=[(i,x) for i,x in enumerate(ts) if x[1]>=.3 and len(J.findall(x[0]))>=1]
        if any(len(J.findall(x[0]))>=2 for _,x in t):yield r,t
if __name__=='__main__':
    c=collections.Counter();n=collections.defaultdict(collections.Counter)
    for r,t in items():
        g=re.sub(r'\d+','#',r[0][:-4]);c[g]+=1
        for _,x in t:n[g][N(x[0])]+=1
    print(sum(c.values()),len(set().union(*n.values())))
    print(' '.join(f'{g}:{k}/{len(n[g])}' for g,k in c.most_common()))
