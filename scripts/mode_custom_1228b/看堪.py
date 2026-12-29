exec(open('解燈.py').read().split("\nif __name__")[0])
import scene as SC;S=SC.Scene(open(f'{H}/輸出/DRADISH.CHK','rb').read());S.cu=[False]*len(S.cu);r=[]
for p,t in(((0,4,-60),(0,6,-130)),((0,4,-60),(-45,6,-115)),((0,4,-60),(45,6,-115)),((0,30,-60),(0,0,-140))):
    a=S.render(np.array(p,float),np.array(t,float),60.,W=800,H=450,ss=1);a=a[0] if isinstance(a,tuple) else a;r.append(np.asarray(a)[...,:3][...,::-1].astype('u1'))
cv2.imwrite('堪.jpg',np.vstack([np.hstack(r[:2]),np.hstack(r[2:])]))
