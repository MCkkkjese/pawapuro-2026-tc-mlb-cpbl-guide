import csv,re,json,random,subprocess,urllib.parse,glob,statistics
from concurrent.futures import ThreadPoolExecutor
RR='/Volumes/威中Mac/實況野球2026/data_2026/'
s=open('gem1.txt').read()
s=re.sub(r'\\+n','\n',s)
R=list(csv.reader(open(RR+'二軍能力值_gemini.csv')));H=R[0];rows={int(r[0]):r for r in R[1:]}
for r in s.split('\n'):
  c=re.sub(r'\\*"','',r.strip()).split('|')
  if len(c)==19 and c[0].isdigit():rows[int(c[0])]=c
L=list(csv.DictReader(open(RR+'二軍缺漏清單.csv',encoding='utf-8-sig')))
if 500 not in rows:rows[500]=['500','Ryan Fernandez','1998-06-11','183','1','9','10','34','64','50','50','156','48','36','滑球 (SL) 4、四縫線速球 (FF)、變速球 (CH) 3、卡特球 (FC) 3','','','','低']
print(len(rows),[i for i in range(1,643) if i not in rows],'姓名不符',[ (i,rows[i][1],x['姓名']) for i,x in enumerate(L,1) if i in rows and rows[i][1]!=x['姓名']][:5])
bad=0
for r in rows.values():
  for k,a,b in [(4,1,4)]+[(k,1,100) for k in(5,6,7,8,9,10,12,13)]:
    if r[k] and not a<=int(r[k])<=b:bad+=1
  if '投手' in L[int(r[0])-1]['守備位置'] and not r[14]:print('投手無球種',r[:2])
print('超出範圍',bad)
w=csv.writer(open(RR+'二軍能力值_gemini.csv','w',newline=''));w.writerow(H);w.writerows(rows[i] for i in sorted(rows))
S=random.Random(5).sample([i for i in rows if i>166],60)+[500]
def q(i):
  o=subprocess.run(['curl','-s','-m','15','https://statsapi.mlb.com/api/v1/people/search?names='+urllib.parse.quote(rows[i][1])],capture_output=True,text=True).stdout
  try:return i,json.loads(o)['people']
  except Exception:return i,None
ok=no=0
with ThreadPoolExecutor(6) as ex:
  for i,d in ex.map(q,S):
    if not d:print('查無',rows[i][1]);continue
    if any(p.get('birthDate')==rows[i][2] for p in d):ok+=1
    else:no+=1;print('生日不符',rows[i][1:4],[(p['fullName'],p.get('birthDate')) for p in d[:2]])
print('MLB 抽查：生日相符',ok,'不符',no)
