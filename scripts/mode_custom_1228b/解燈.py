exec(open('燈圖.py').read().split("if __name__=='__main__'")[0])
import texture2ddecoder as TD,cv2,txlib
def lin(B,i):
    t=B.tdict(i);w,h=t['w'],t['h'];n=16 if t['fmt']!=69 else 8
    return txlib.unswizzle(np.frombuffer(B.gpu[t['slot']],'u1')[:t['blob']] if 0 else B.gpu[t['slot']][:t['blob']],(w+3)//4*n,(h+3)//4,1<<t['bh']).tobytes(),w,h
def lm(B,i,how='bc7'):
    d,w,h=lin(B,i)
    if how=='bc6':a=np.frombuffer(TD.decode_bc6(d,w,h),'u1')
    elif how=='bc4':a=np.frombuffer(TD.decode_bc4(d,w,h),'u1')
    else:a=np.frombuffer(TD.decode_bc7(d,w,h),'u1')
    return a.reshape(h,w,4)[...,[2,1,0,3]]
def find(B,s):return [i for i,t in B.T.items() if s in t['name']][0]
if __name__=='__main__':
    pass
    exec(open('base.py').read());K_=J.Body(rd0([e for e in E if e[0]=='NKOSHIEN.CHK'][0]))
    B=SB('燈備/NKOBE.CHK');RR=[]
    for b in(K_,B):
        r=[]
        for n,h in(('lm_infield_ngt','bc7'),('lm_infield_ngt','bc6'),('lm_outfield_ngt','bc6'),('lm_soto_ngt','bc6'),('ls_infield_ngt','bc4'),('lm_ground_ngt','bc6')):
            a=lm(b,find(b,n),h);print(n,h,a.reshape(-1,4).mean(0).round(1).tolist(),np.percentile(a[...,:3].max(2),[5,25,50,75,95]));r.append(cv2.resize(a[...,2::-1].copy(),(380,380)))
        RR.append(np.hstack(r))
    cv2.imwrite('m.jpg',np.vstack(RR))
