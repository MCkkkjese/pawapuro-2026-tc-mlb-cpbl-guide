exec(open('解燈.py').read().split("\nif __name__")[0])
import scene as SC
def one(c):
    s=ST[c][0];S=SC.Scene(open(f'{H}/輸出/D{s}.CHK','rb').read(),open(f'{Z}/小販/SPECT_{s}.CHK','rb').read());S.cu=[False]*len(S.cu);r=[];q=[]
    for p,t,f in(((0,9,14),(0,9,-120),70.),((0,14,-95),(0,9,20),75.)):
        a=S.render(np.array(p,float),np.array(t,float),f,W=640,H=300,ss=1);a=np.asarray(a[0] if isinstance(a,tuple) else a)[...,:3].astype(int);l=a.max(2);q.append(round(float((l[60:230]<38).mean()*100),1));r.append(a[...,::-1].astype('u1').copy())
    im=np.hstack(r);cv2.putText(im,f'{c} {q}',(6,20),0,.6,(0,0,255),2);cv2.imwrite(f'黑_{c}.jpg',im);print(c,'黑色比例%：外野、內野',q,flush=True)
for c in _c or ST:one(c)
