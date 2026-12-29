"""sheet.py out.png <chk regex> [start] [n] : 有日文的圖做成總覽，標 md5 前 6 碼"""
import sys,json,re,pickle
from PIL import Image,ImageDraw,ImageFont
out,rx=sys.argv[1:3];st=int(sys.argv[3]) if len(sys.argv)>3 else 0;n=int(sys.argv[4]) if len(sys.argv)>4 else 60
V={r[9]:r for r in pickle.load(open('uni.pkl','rb'))};J=re.compile('[ぁ-んァ-ヶ一-龥]');S=[]
for k in range(4):
    for l in open(f'ocr{k}.jsonl'):
        try:d=json.loads(l)
        except ValueError:continue
        m=d['f'][4:-4]
        if re.search(rx,V[m][0]) and any(t[1]>=.3 and len(J.findall(t[0]))>=2 for t in d['t']):S.append(V[m])
S.sort();print(len(S),'張');S=S[st:st+n]
W=1600;x=y=rh=0;im=Image.new('RGB',(W,2400),(70,0,70));d=ImageDraw.Draw(im);f=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',11)
for r in S:
    t=Image.open(f'jpg/{r[9]}.jpg').convert('RGB');t.thumbnail((392,300))
    if x+max(t.width,120)>W:x=0;y+=rh+16;rh=0
    if y+t.height+14>2400:break
    d.text((x,y),f'{r[9][:6]} {r[0][:-4]} {r[2]}x{r[3]}',font=f,fill=(255,255,0));im.paste(t,(x,y+13));x+=max(t.width,150)+6;rh=max(rh,t.height)
im.crop((0,0,W,min(2400,y+rh+16))).save(out)
