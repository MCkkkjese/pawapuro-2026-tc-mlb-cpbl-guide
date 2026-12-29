# 收集所有真正的 28 列表：起點必須對齊到「前一個值不屬於表」；以第 13=14 列相同定位
import pickle,numpy as np,struct,glob,re
T=pickle.load(open('cz/tabs.pkl','rb'))
M=open('ios/Tbak/main.patched.bin.new','rb').read();A=np.array([struct.unpack_from('<3f',M,0x42FAC78+24*k) for k in range(25)])
C={}
for n,t in T.items():
    for o,r in t:
        q=r[:26]
        # y 在第1欄、角度在第3欄；第 0、1 列 x 與 z 為合理球場座標
        if np.abs(q[:,1]).max()>200 or (np.abs(q[:,0])<5).any():continue
        if np.abs(q[:,3]).max()<25:continue
        if not (np.abs(q[:,1])<=np.abs(q[:,0])).all():continue
        k=q.tobytes();C.setdefault(k,[]).append((n,o))
print(len(C))
out=[]
for k,l in C.items():
    q=np.frombuffer(k,'<f4').reshape(26,4)
    # 只留列13=14 且 12≠13、14≠15（真正對齊）
    al=(q[13]==q[14]).all() and not (q[12]==q[13]).all() and not (q[14]==q[15]).all()
    d=q[:11,[0,2]]-A[:11][:,[0,2]];
    if al:
        out.append((q,l));print(len(out)-1,len(l),{a:sum(1 for x in l if x[0]==a) for a in{x[0] for x in l}},hex(l[0][1]),'離休息室點',d.mean(0).round(0),'散',d.std(0).round(0),'高',(round(float(q[:,1].min()),1),round(float(q[:,1].max()),1)),'列15',q[15].round(1).tolist(),'列0',q[0].round(0).tolist())
pickle.dump(out,open('cz/類.pkl','wb'))
