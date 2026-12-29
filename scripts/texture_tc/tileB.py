import pickle,live;from dec import *
V={r[0]:r for r in pickle.load(open('uni.pkl','rb')) if r[0].startswith('CSNB')}
def allb():
    L=live.Live();return {n:decode(L.read(f'CSNB{n:03}.CHK'),V[f'CSNB{n:03}.CHK']) for n in range(1,419)}
if __name__=='__main__':
    D=allb();np.save('csnb.npy',np.stack([D[n] for n in range(1,419)]))
    S=np.stack([D[n] for n in range(1,419)]).astype(int);S[S[...,3]<40]=0
    ro=S.std(0).sum(2);print('列',[(y,int(ro[y].mean())) for y in range(80,128)]);
    print('欄',[(x,int(ro[100:126,x].mean())) for x in list(range(0,6))+list(range(150,170))+list(range(310,330))+list(range(470,512))])
    for x0 in(0,160,320):
        for cp in(0,1,2,3):
            b=[]
            for y in range(92,120):
                h=8;src=S[:,y:y+h,x0+cp]
                for mc in(508,509,510,511):
                    for my in range(0,92-h):b.append((np.abs(S[:,my:my+h,mc]-src).mean(),y,mc,my,my-y))
            b.sort();print(x0,cp,[(round(q[0],1),)+q[1:] for q in b[:4]])
