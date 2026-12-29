import glob,json,re,subprocess
src={}
for f in glob.glob('上傳/P*.txt'):
    for l in open(f).read().split('===資料===\n')[-1].split('\n'):
        a=l.split('\t')
        if len(a)==3:src[int(a[0])]=(a[2],int(a[1]))
ok=json.load(open('合格譯文.json'))
R=[('メタヤンス',r'梅塔矢部|元宇宙矢部|Metayans|梅塔揚斯','元宇宙'),('アバター','虛擬化身|化身|頭像','分身'),
('オーバースロー','高壓投法|上手投法|高壓','上肩投法'),('スリークォーター','斜肩投法|四分之三側投','四分之三投法'),('アンダースロー','低肩側投|低肩投法','下勾投法'),('クラウチング','蹲姿打法|蹲姿','蹲踞式'),
('ダイジョーブ','大丈夫博士|戴喬布博士','沒問題博士'),('ヤンビーズ','洋比隊|洋比斯|燕比隊','洋基隊'),('オクタヴィア','歐塔維亞|奧克塔維亞','奧克塔薇亞'),('イレブン工科','十一人工科','伊雷文工科'),('ミゾット','米佐特','MIZOTTO'),('ときめき青春','心跳青春','心動青春'),('カイザース','凱撒隊','凱薩隊'),('ガンダーロボ','頑達機器人','鋼達機器人'),('パワフルズ','實況隊','強力隊'),('アンドロメダ','安朵美達|安德洛美達','仙女座')]
out=[]
for i,(j,n) in sorted(src.items()):
    c=ok.get(j)
    if not c:continue
    d=c
    for k,p,t in R:
        if k in j:d=re.sub(p,t,d)
    if d!=c:
        if len(d)<=n:out.append(f'{i}|{d}')
        else:print('太長',i,n,j,d)
print(len(out));print(out[::7][:25])
print(subprocess.run(['python3','改2.py'],input='\n'.join(out)+'\n',text=True,capture_output=True).stdout[-200:])
