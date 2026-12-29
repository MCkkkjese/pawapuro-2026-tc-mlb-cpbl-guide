exec(open('/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b/解燈.py').read().split("\nif __name__")[0])
R=[]
for c in _c:
    r=[]
    for f in(f'燈備/N{ST[c][0]}.CHK',f'燈/N{ST[c][0]}.CHK',f'{H}/輸出/D{ST[c][0]}.CHK'):
        B=SB(f);i=sorted({struct.unpack_from('<H',B.hdr,m['off']+18)[0] for m in B.M['mats'] if m['mesh'] and m['mesh']['stride']==68 and '_p01_' in m['mesh']['name'] and vb(B,m['mesh'])[3][:,:12].copy().view('<f4')[:,1].max()>-50});i=[j for j in i if j in B.T and '_lym' in B.T[j]['name'] and B.tdict(j)['w']>=512][:3]
        r+=[cv2.resize(B.img(j)[...,2::-1].copy(),(260,260)) for j in i]+[np.zeros((260,260,3),'u1')]*(3-len(i))
    cv2.putText(r[0],c,(5,20),0,.6,(0,0,255),2);R.append(np.hstack(r))
cv2.imwrite(Z+'/看4.jpg',np.vstack(R))
