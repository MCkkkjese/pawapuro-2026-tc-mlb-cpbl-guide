"""用 The Show 各球場官方螢幕版面＋2026 真實成績畫大螢幕。draw(碼,版面名) → RGB 陣列"""
import os,json,re,functools,numpy as np,cv2
import 螢幕版面 as K,tex26 as T
from romfs import read,IDX
from PIL import Image,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__));FT='/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf';FA='/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf'
ID=dict(LAA=108,ARZ=109,BAL=110,BOS=111,CHC=112,CIN=113,CLE=114,COL=115,DET=116,HOU=117,KC=118,LAD=119,WSH=120,NYM=121,ATH=133,PIT=134,SD=135,SEA=136,SF=137,STL=138,TB=139,TEX=140,TOR=141,MIN=142,PHI=143,ATL=144,CWS=145,MIA=146,NYY=147,MIL=158)
RIV=dict(NYY='BOS',BOS='NYY',LAD='SF',SF='LAD',CHC='STL',STL='CHC',ATL='NYM',NYM='PHI',PHI='ATL',SD='LAD',SEA='HOU',HOU='TEX',TEX='HOU',LAA='SEA',BAL='NYY',COL='ARZ',ARZ='SD',CLE='DET',DET='CLE',MIL='CHC',PIT='CIN',CIN='PIT',TOR='BAL',MIN='KC',KC='MIN')
def H(s):
    h=0;s=s.lower()
    for i,c in enumerate(s):h^=ord(c)<<(8*((len(s)-1-i)%4))
    return h|0x80000000
@functools.lru_cache(None)
def stats(f):return json.load(open(f'{HERE}/../data_2026/mlb_stats_2026/{f}.json'))['stats'][0]['splits']
@functools.lru_cache(None)
def team(c):
    b=sorted([s for s in stats('hitting') if s.get('team',{}).get('id')==ID[c]],key=lambda s:-s['stat']['plateAppearances']);p=sorted([s for s in stats('pitching') if s.get('team',{}).get('id')==ID[c]],key=lambda s:(-s['stat']['gamesStarted'],float(s['stat']['era'])));u=[];B=[]
    for s in b:
        q=s['position']['abbreviation'];q='DH' if q in u else q
        if q in u or q=='P':continue
        u.append(q);B.append(dict(s,pos=q))
        if len(B)==9:break
    p=sorted(p[:4],key=lambda s:float(s['stat']['era']));return B,p[0]
up=lambda s:s.upper()
def ln(s):return up(s['player']['lastName'])
@functools.lru_cache(None)
def art(c):
    D={}
    for k in(f'NSW/STADIUMS/{c}/SCOREBOARD/{c}.TEX',):
        b=read(k)
        for e in T.entries(b):
            try:im=np.asarray(T.image(b,e))
            except Exception:continue
            D[H(e['name'])]=(e['name'],im if im.shape[2]==4 else np.dstack([im,np.full(im.shape[:2],255,'u1')]))
    return D
@functools.lru_cache(None)
def shot(c):
    s=max(team(c)[0],key=lambda s:float(s['stat']['ops']));q=s['player'];z=lambda t:re.sub('[^A-Z]','',__import__('unicodedata').normalize('NFD',t.upper()))
    k=f"/{z(q['lastName'])}_{z(q['firstName'])}.TEX";k=next((i for i in IDX if 'ACTIONSHOTS' in i and i.endswith(k)),None)
    if not k:return None
    b=read(k);return np.asarray(T.image(b,T.entries(b)[0]))
LAB={'AVG':'avg','HR':'homeRuns','RBI':'rbi','OPS':'ops','OPS%':'ops','OBP':'obp','OBP%':'obp','SLG':'slg','SLG%':'slg','H':'hits','HITS':'hits','R':'runs','RUNS':'runs','AB':'atBats','SB':'stolenBases','2B':'doubles','3B':'triples','BB':'baseOnBalls','SO':'strikeOuts','K':'strikeOuts','G':'gamesPlayed','GM':'gamesPlayed','PA':'plateAppearances','ERA':'era','WHIP':'whip','IP':'inningsPitched','W':'wins','L':'losses','WINS':'wins','LOSSES':'losses','K/9':'strikeoutsPer9Inn','SO/9':'strikeoutsPer9Inn','BB/9':'walksPer9Inn','H/9':'hitsPer9Inn','ER':'earnedRuns','SV':'saves','CG':'completeGames'}
def fnt(z,f=FT):return ImageFont.truetype(f,max(6,int(z)))
class Scr:
    def __init__(s,c,debug=0):
        s.c=c;s.R,s.S,_=K.load(c);s.A=art(c);s.dbg=debug;s.o=RIV[c];s.B,s.P=team(c);s.oB,s.oP=team(s.o);s.miss={};s.memo={}
        s.star=max(s.B,key=lambda x:float(x['stat']['ops']));nk=lambda t:up(next(x['team']['name'] for x in stats('hitting') if x.get('team',{}).get('id')==ID[t]).split()[-1]);s.nh,s.na=nk(c),nk(s.o)
        s.KN={0x7e7d132f:'2',0x5a36fc7c:'1',0x5dfb4639:'1',0x8e5aae43:'96',0x136f87ef:'24',0x7f7791f6:'47',0xf3ee9a96:'71',0xc929689b:'2',0x3e141452:'5',0x1fb97ff:'0',0x9cca98ba:'4',0x9f4685ab:'4',0xab77317a:'8',0x4de46498:'1',0x73f6b220:'6',0xe3540f13:s.nh,0x374fa079:s.na,0x5e5c4c50:ln(s.star),0x7ce3ce0c:ln(s.star),0xa002bfe7:up(s.star['player']['firstName']),0xc129e7b0:ln(s.oP),0x34b4672f:s.star['pos'],0x5894e8bc:'▶',0x856aa856:'',0x281f44a:'',0x9ec3f19e:'2026 SEASON'}
        g=lambda t,v:s.KN.update({int(h,16):v[i] for i,h in enumerate(t.split())})
        full={k&0xffff0000:k for k in ()}
        s.pre={}
        for t,v in(('482e 692e 5780 a6ea 6205 177f 569d 42bf f385','0 1 0 0 3 0'),('9a26 7447 824c 7e44 3639 3111 675f ae43 4717','1 0 0 0 0 1'),('c301 84c0 848f cfee 7f2e b4ee df02 4317 6ffe','1 2 3 4 5 6 7 8 9')):
            v=v.split()
            for i,h in enumerate(t.split()):s.pre[int(h,16)]=v[i] if i<len(v) else ''
    def walk(s,n,X,Y,al,L,Q):
        a=(n['c']>>24)/255*al
        if a<.04:return
        x,y=X+n['x'],Y+n['y'];t=n['t']
        if t==0x22:
            v=s.S.get(n['s']);L.append(dict(x=x,y=y,w=n['w'],h=n['h'],c=n['c'],a=a,s=n['s'],v=v,z=n['f'][22]/16,al=n['f'][28]&3));Q.append(('t',L[-1]))
        elif t in(0x18,0x13):Q.append(('r',dict(x=x,y=y,w=n['w'],h=n['h'],c=n['c'],a=a,tex=n['tex'],img=t==0x13)))
        elif t==0x0f:
            ks=n['kids'];cut=set();bx={}
            for i,k in enumerate(ks):
                if k['t']==0x0f:
                    l=s.memo.get(id(k))
                    if l is None:l=[];s.walk(k,0,0,1,l,[]);s.memo[id(k)]=l
                    if len(l)>2:bx[i]=(min(q['x'] for q in l),min(q['y'] for q in l),max(q['x']+q['w'] for q in l),max(q['y']+q['h'] for q in l),sum(2 if q['v'] in LAB else 1 for q in l)+50*any(q['v']=='AVG' for q in l))
            for i in bx:
                for j in bx:
                    if i<j and i not in cut and j not in cut:
                        p,q=bx[i],bx[j];w=min(p[2],q[2])-max(p[0],q[0]);h=min(p[3],q[3])-max(p[1],q[1])
                        if w>0 and h>0 and w*h>.45*min((p[2]-p[0])*(p[3]-p[1]),(q[2]-q[0])*(q[3]-q[1])):cut.add(i if p[4]<q[4] else j)
            for i,k in enumerate(ks):
                if i not in cut:s.walk(k,x,y,al,L,Q)
    def solve(s,L):
        lab=[q for q in L if q['v'] and q['v'].strip(' :') in LAB]
        for q in L:
            if q['v'] is not None:q['out']=q['v'].replace('^n^','\n');continue
            q['out']=s.KN.get(q['s'],s.pre.get(q['s']>>16))
            if q['out'] is not None:continue
            b=None
            for l in lab:
                dx=abs(l['x']+l['w']/2-q['x']-q['w']/2);dy=abs(l['y']+l['h']/2-q['y']-q['h']/2);d=dx*1.5+dy if dx<.5*max(l['w'],q['w']) else dx+dy*4
                if dx<1.2*(l['w']+q['w']) and dy<2.2*max(l['h'],q['h']) and (b is None or d<b[0]):b=(d,l)
            if b:
                k=LAB[b[1]['v'].strip(' :')];grp=[l['v'] for l in lab if abs(l['y']-b[1]['y'])<300 and abs(l['x']-b[1]['x'])<900]
                pit=any(g.strip(' :') in('ERA','WHIP','IP','K/9','BB/9') for g in grp) and not any(g.strip(' :')=='AVG' for g in grp) or k in('era','whip','inningsPitched','wins','losses','strikeoutsPer9Inn','walksPer9Inn','hitsPer9Inn')
                v=(s.oP if pit else s.star)['stat'].get(k);q['out']='' if v is None else str(v)
    def draw(s,name,W=1024):
        h=H(name);r=next(v for k,v in s.R.items() if int(k,16)==h if k.startswith('0x')) if hex(h) in s.R else s.R.get(name) or next(v for k,v in s.R.items() if k.lower()==name.lower())
        g=W/r['w'];hh=int(round(r['h']*g));L=[];Q=[];s.walk(r,-r['x'],-r['y'],1,L,Q);s.solve(L);im=Image.new('RGB',(W,hh),(8,8,8))
        col=lambda c:(c&255,c>>8&255,c>>16&255)
        for t,q in Q:
            x,y,w,h_=[v*g for v in(q['x'],q['y'],q['w'],q['h'])]
            if w<1 or h_<1:continue
            if t=='r':
                x0,y0,x1,y1=[int(round(v)) for v in(x,y,x+w,y+h_)];w_,hh_=max(1,x1-x0),max(1,y1-y0)
                if w_>4*W or hh_>4*W:continue
                tx=q['tex'];A=None
                if tx==0x80000000 or not tx:A=np.full((hh_,w_,4),255,'u1')
                elif tx in s.A:A=cv2.resize(s.A[tx][1],(w_,hh_),interpolation=cv2.INTER_AREA if w_<s.A[tx][1].shape[1] else cv2.INTER_CUBIC)
                else:
                    s.miss.setdefault(name,[]).append((hex(tx),int(q['w']),int(q['h'])));p=shot(s.c)
                    if p is not None and .6<w_/hh_<1.7 and w_*hh_>.02*W*hh_ and hh_>60:
                        f=min(w_/p.shape[1],hh_/p.shape[0]);z=cv2.resize(p,(max(1,int(p.shape[1]*f)),max(1,int(p.shape[0]*f))),interpolation=cv2.INTER_AREA);A=np.zeros((hh_,w_,4),'u1');o=(w_-z.shape[1])//2;A[hh_-z.shape[0]:,o:o+z.shape[1]]=z if z.shape[2]==4 else np.dstack([z,np.full(z.shape[:2],255,'u1')])
                    else:continue
                A=A.astype('f4');A[...,:3]*=np.array(col(q['c']),'f4')/255;A[...,3]*=q['a'];im.paste(Image.fromarray(A[...,:3].astype('u1')),(x0,y0),Image.fromarray(A[...,3].astype('u1')))
            else:
                v=q['out']
                if v is None:
                    s.miss.setdefault(name,[]).append((hex(q['s']),int(q['w']),int(q['h'])))
                    if not s.dbg:continue
                    v=hex(q['s'])[2:6]
                if not v:continue
                d=ImageDraw.Draw(im);z=q['z']*g*1.12
                if '\n' not in v and len(v)<2 or 1:
                    f=fnt(z)
                    b=d.textbbox((0,0),v,font=f)
                    while b[2]>w*1.02 and z>6:z*=.93;f=fnt(z);b=d.textbbox((0,0),v,font=f)
                l=q['al'];X=x if l==1 else x+(w-b[2])/2;Y=y+h_/2-(b[1]+b[3])/2;d.text((X,Y),v,font=f,fill=col(q['c']) if q['out'] is not None else (255,0,255),align='center')
        return np.array(im)
if __name__=='__main__':
    import sys
    c,W=sys.argv[1],int(sys.argv[2]);S=Scr(c,len(sys.argv)>3)
    for k in S.R:
        try:Image.fromarray(S.draw(k,W)).save(f"{os.environ['Z']}/w3/scr/{c}_{k}.png")
        except Exception as e:print(c,k,repr(e))
