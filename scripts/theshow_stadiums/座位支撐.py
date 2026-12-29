"""每個座位腳下有沒有看台：由坐姿高度往下 1.6 公尺內要有朝上的面，否則就是漂浮觀眾"""
import numpy as np,ctypes,注入 as J
光影=J.光影
def dist(V,P,D,far=99.):
    """V 三角形、P 起點、D 方向 → 二分搜尋最近距離（用 bake 的遮蔽測試：把 md 當最長距離）"""
    V=np.ascontiguousarray(V.reshape(-1,9),'<f4');光影.C.build(光影.g(V),len(V));N=np.repeat(np.array([D],'<f4'),len(P),0);lo=np.zeros(len(P));hi=np.full(len(P),far)
    H=np.array([[0,0,1.]],'<f4')
    def free(md):   # 沒打到＝1
        o=np.zeros((len(P),3),'<f4');q=np.ascontiguousarray(P,'<f4');光影.C.bake(光影.g(q),光影.g(N),0,len(P),光影.g(H),1,光影.g(np.zeros((1,3),'<f4')),0,光影.g(np.zeros((1,4),'<f4')),0,ctypes.c_float(md),光影.g(o));return o[:,0]>.5
    return free
def ok(P,V,up=.9,down=1.7):
    """P 座位點（腳底高度）。True＝腳下有東西"""
    n=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);a=np.linalg.norm(n,axis=1);U=V[(np.abs(n[:,1])>.45*a)];f=dist(U,P+[0,up,0],(0,-1.,0));k=~f(down)
    for d in((.35,0),(-.35,0),(0,.35),(0,-.35)):   # 剛好落在縫上不算
        if k.all():break
        k|=~dist(U,P+[d[0],up,d[1]],(0,-1.,0))(down)
    return k
