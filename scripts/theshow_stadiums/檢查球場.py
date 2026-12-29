"""python 檢查球場.py D|N 底檔名 [資料夾]  裝之前必過：
死槽＝放進遊戲不畫的樓梯槽；舊件＝舊球場留下的零件；投影＝舊球場的投影網格；地面＝用遊戲真正讀的座標（@40）取樣壘包、草皮；觀眾＝T 檔舊觀眾"""
import sys,os;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/../球場工具v2',H+'/../libs',H+'/../球場預覽']
import numpy as np,struct,chkmodel,txlib,gds,scene as SC
def main(k,st,dr='輸出'):
    raw=open(f'{H}/{dr}/{k}{st}.CHK','rb').read();M=chkmodel.parse(raw);old=gds.raw(k+st+'.CHK',0);O={m['mesh']['name']:m['mesh'] for m in chkmodel.parse(old)['mats'] if m['mesh']};dead=SC.dead_rule(M);bad=[]
    P=lambda b,e:np.frombuffer(b,np.uint8,e['v_cnt']*e['stride'],e['v_off']).reshape(-1,e['stride'])[:,:12].copy().view('<f4');see=lambda p:p[:,1]>-300
    if st!='KOBE':
        for m in M['mats']:
            e=m['mesh']
            if not e or '_p01_' in e['name']:continue
            p=P(raw,e);v=see(p)
            if not v.any():
                o=O.get(e['name'])
                if o and (o['v_cnt'],o['i_cnt'])!=(e['v_cnt'],e['i_cnt']):bad.append(('誤清',e['name'][-34:],len(p)))
                continue
            if dead(m):bad.append(('死槽',e['name'][-34:],int(v.sum())))
            o=O.get(e['name'])
            if o and o['v_cnt']==len(p) and (P(old,o)==p).all() :bad.append(('舊件',e['name'][-34:],len(p)))
    for e in M['meshes']:
        if 'shadow_obj' in e['name'] and see(P(raw,e)).any():bad.append(('投影',e['name'][-40:],1))
    L=txlib.locate(raw);pts=[(n,q,1) for n,q in(('本壘',(0,2.2)),('投手丘',(0,-17.2)),('一壘',(20.5,-20.5)),('二壘',(0,-41)),('三壘',(-20.5,-20.5)))]+[('內野草',(5,-25),0),('中外野',(0,-85),0),('左外野',(-40,-75),0),('右外野',(40,-75),0)];S={}
    for m in M['mats']:
        e=m['mesh']
        if not(e and e['stride']==68 and '_p01_' in e['name']):continue
        v=np.frombuffer(raw,np.uint8,e['v_cnt']*68,e['v_off']).reshape(-1,68);p=P(raw,e)
        if not see(p).any():continue
        i=[t for t in m['subs'][0] if '_lym' in M['tex'][t]['name']]
        if not i:continue
        i=i[0];S.setdefault(i,SC.dec(raw,dict(L[i][0],fmt=M['tex'][i]['fmt']),L[i][1])[...,:3].astype(int));a=S[i];u=v[:,40:44].copy().view('<f2').astype(float);x=np.frombuffer(raw,'<u2',e['i_cnt'],e['i_off']).astype(int);t=np.stack([x[:-2],x[1:-1],x[2:]],1);t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])];A,B,C=(p[t[:,j]][:,[0,2]].astype(float) for j in range(3));D=(B[:,1]-C[:,1])*(A[:,0]-C[:,0])+(C[:,0]-B[:,0])*(A[:,1]-C[:,1]);hi=p[t][:,:,1].min(1)
        for n,q,d in pts:
            with np.errstate(all='ignore'):l0=((B[:,1]-C[:,1])*(q[0]-C[:,0])+(C[:,0]-B[:,0])*(q[1]-C[:,1]))/D;l1=((C[:,1]-A[:,1])*(q[0]-C[:,0])+(A[:,0]-C[:,0])*(q[1]-C[:,1]))/D
            j=np.flatnonzero((np.abs(D)>1e-6)&(l0>=0)&(l1>=0)&(l0+l1<=1)&(hi>-300))
            if len(j):
                z=j[hi[j].argmax()];w=(l0[z]*u[t[z,0]]+l1[z]*u[t[z,1]]+(1-l0[z]-l1[z])*u[t[z,2]])%1;c=a[int(w[1]*a.shape[0]),int(w[0]*a.shape[1])];S.setdefault(n,[]).append((hi[z],bool(c[0]>c[1])==bool(d),c.tolist(),e['name'][-14:-4]))
    if st!='KOBE':
        for n,q,d in pts:
            r=max(S.get(n,[(-9,False,'沒有地面','')]),key=lambda t:t[0])
            if not r[1]:bad.append(('地面',n,r[2:]))
    t=f'{H}/{dr}/{k}{st}T.CHK'
    if os.path.exists(t):
        b=open(t,'rb').read();i=b.find(b'000\0\0\0\0\0');c=struct.unpack_from('<I',b,i+16)[0]
        if c:bad.append(('觀眾',c,''))
    else:bad.append(('觀眾','沒有 T 檔',''))
    print(k+st,'全部通過' if not bad else f'不通過 {len(bad)} 項',bad[:8]);return not bad
if __name__=='__main__':sys.exit(not main(*sys.argv[1:]))
