import sys,os;sys.path.insert(0,'.');from 場景26 import *;from PIL import Image,ImageDraw,ImageFont
s=Show('BOS');print('道具面數',sorted(((v[1],v[0],k) for k,v in s.pc.items()),reverse=True)[:14]);old=SC.load('Fenway');ft=ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',26)
C=[('打擊視角',(0,2.2,6.5),(0,4,-100),50),('本壘後方高處',(0,22,34),(0,2,-60),62),('左外野綠色怪物',(8,3,-45),(-62,9,-88),52),('右外野看台',(-10,4,-40),(60,8,-95),56),('外野看本壘',(0,9,-105),(0,8,20),62),('一壘側看台近看',(12,5,-30),(48,8,-12),48)]
os.makedirs('預覽',exist_ok=True);im=Image.new('RGB',(1920,540*len(C)));d=ImageDraw.Draw(im)
for k,(n,a,b,f) in enumerate(C):
    for j,(q,t) in enumerate(((old,'現在遊戲裡的'),(s,'The Show 26 抽出的'))):
        im.paste(Image.fromarray(q.render(a,b,f)),(j*960,k*540));x=j*960+14;y=k*540+10;d.rectangle((x-6,y-4,x+len(n+t)*26+30,y+34),fill=(0,0,0));d.text((x,y),f'{n}｜{t}',font=ft,fill=(255,255,255))
im.save('預覽/芬威_新舊比較.jpg',quality=90)
