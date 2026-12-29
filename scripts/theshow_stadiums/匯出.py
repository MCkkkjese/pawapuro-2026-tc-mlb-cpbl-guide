"""python 匯出.py BOS … → 匯出/<碼>/<碼>.obj＋.mtl＋tex/*.png，外加 預覽/<碼>.jpg（六個角度）"""
import sys,os,json,cv2;sys.path.insert(0,'.');from 場景26 import *;from PIL import Image,ImageDraw,ImageFont
N=dict(BOS='芬威球場',NYY='洋基球場',LAA='天使球場',ARZ='大通銀行球場',PHI='市民銀行球場',ATL='信託球場',SEA='T-Mobile 球場',LAD='道奇球場');ft=ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',26)
def obj(s,c):
    d=f'匯出/{c}';os.makedirs(d+'/tex',exist_ok=True);used={}
    with open(f'{d}/{c}.obj','w') as f,open(f'{d}/{c}.mtl','w') as g:
        f.write(f'mtllib {c}.mtl\n');k=1
        for i,n in enumerate(s.names):
            m=re.sub(r'\W+','_',n);m=f'{m}_{i}';cv2.imwrite(f'{d}/tex/{m}.png',s.img[s.mats[i][0]][...,[2,1,0,3]]);g.write(f'newmtl {m}\nmap_Kd tex/{m}.png\n\n');A=s.V[s.mt==i].reshape(-1,12)
            f.write(f'usemtl {m}\n'+''.join('v %.3f %.3f %.3f\nvn %.3f %.3f %.3f\nvt %.5f %.5f\n'%(*v[:6],v[6],1-v[7]) for v in A)+''.join(f'f {j}/{j}/{j} {j+1}/{j+1}/{j+1} {j+2}/{j+2}/{j+2}\n' for j in range(k,k+len(A),3)));k+=len(A)
for c in sys.argv[1:]:
    s=Show(c,log=0);C=[('打擊視角',(0,2.2,6.5),(0,4,-100),50),('本壘後方高處',(0,22,34),(0,2,-60),62),('外野看本壘',(0,9,-105),(0,8,20),62),('右外野',(-28,3,-16),(60,12,-80),60),('左外野',(28,3,-16),(-60,12,-60),60),('一壘側看台',(12,5,-30),(48,8,-12),48)]
    im=Image.new('RGB',(1920,1620));d=ImageDraw.Draw(im)
    for k,(n,*q) in enumerate(C):x,y=k%2*960,k//2*540;im.paste(Image.fromarray(s.render(*q)),(x,y));t=f'{N[c]}｜{n}';d.rectangle((x+8,y+6,x+22+ft.getlength(t),y+44),fill=(0,0,0));d.text((x+14,y+10),t,font=ft,fill=(255,255,255))
    im.save(f'預覽/{c}_{N[c].replace(" ","")}.jpg',quality=90);obj(s,c)
    u=[s.img[i] for i in s.mats[:,0]];v=len(np.unique(s.V.reshape(-1,12)[:,:8].round(4),axis=0));px=sum(a.shape[0]*a.shape[1] for a in {id(a):a for a in u}.values())
    print(c,N[c],'三角形',len(s.V),'頂點',v,'材質',len(s.mats),'不重複貼圖',len({id(a) for a in u}),'貼圖約MB',round(px*4/3/1e6,1),'問題',len(s.bad))
