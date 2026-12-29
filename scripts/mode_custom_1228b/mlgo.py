# 生涯：走到比賽日 → 指定日程快轉 → 往後翻 N 個月、往下 M 格
import sys;N,M=int(sys.argv[1]),int(sys.argv[2]);sys.argv=['x','0']
exec(open('mylife.py').read().split('t=time.time()')[0])
def pop(j):  # 比賽選單：五個按鈕、中間空白間隙固定
  return cv2.matchTemplate(j[70:210,200:440],cv2.imread('popT.png'),cv2.TM_CCOEFF_NORMED).max()>.75
for _ in range(60):
  i=shot()
  if pop(i):
      cv2.imwrite('g0.jpg',i);j=i;ys=[93,117,142,166,190];c=[j[y,240:260].astype(int).mean(0) for y in ys];cur=max(range(5),key=lambda k:c[k][2]-c[k][0]);print('游標',cur)
      K(*(['DOWN','w250']*((3-cur)%5)),'A','w2000',*(['R','w900']*N),*(['DOWN','w300']*M),'A','w1500');shot();break
  if has(i,TM,(330,25,560,60))>.8:
    m=cv2.matchTemplate(i[180:250,20:260],R[195:232,130:165],cv2.TM_CCOEFF_NORMED);_,v,_,p=cv2.minMaxLoc(m)
    if v>.7:K(*(['RIGHT','w250']*round((p[0]+20+17-82)/65)),'A','w600','A','w500')
    else:
      K('A','w1200');continue
  elif has(i,TB,(5,240,200,310))>.75 or has(i,TR,(380,18,640,48))>.85:K('B','w700')
  else:K('UP','w120','A','w500')
