"""補上 換螢幕_25座.py 漏掉的主螢幕（收在合併圖裡、或裁切過比對不到）。位置由 找舊螢幕.py 量出"""
import importlib.util,sys,cv2,json,os,numpy as np
A=sys.argv[1:];sys.argv=sys.argv[:1]
s=importlib.util.spec_from_file_location('h','換螢幕_25座.py');h=importlib.util.module_from_spec(s);s.loader.exec_module(h);SN=h.SN;RS=h.RS
# (貼圖, 內框 x0 y0 x1 y1, 橫重複, 直重複, 邊, 舊圖左右露出比例)
SL={'COL':[(159,0,226,1024,1024,1,1,0,.866)],'HOU':[(21,0,0,1024,1024,1,1,0,.785),(23,8,1576,1032,2024,1,1,8,1)],
'DET':[(23,8,1048,1032,1560,1,1,8,.961),(28,8,1048,1032,1560,1,1,8,.961)],'TOR':[(29,8,1048,1032,1560,1,1,8,.972)],
'STL':[(26,8,1576,1032,1896,2,1,8,1),(41,1064,536,1576,1048,1,2,8,1)]}
SL.update({'BOS':[(30,0,0,1024,1024,1,1,0,1),(354,0,0,1024,1024,1,1,0,1)],'NYM':[(93,8,1048,1032,1688,1,1,8,1)],'MIN':[(29,536,1576,1560,1896,1,1,8,1)]})
ROLE={('STL',0):('sub_lineup',1),('STL',1):('sub_lineup',1),('BOS',0):('sub_lineup',1),('BOS',1):('sub_pitcher',2),('NYM',0):('sub_lineup',1),('MIN',0):('wide_live',1)}
def run(c,pre):
    st=h.ST[c][0];src=(h.DAY_DIR if pre=='D' else h.NIGHT_DIR_PREF)+f'/{pre}{st}.CHK';out=f'{h.OUT_DIR}/{pre}{st}.CHK'
    raw=open(src,'rb').read();buf=bytearray(open(src if c in('HOU','DET','STL') else out,'rb').read());assert len(raw)==len(buf)
    M=h.chkmodel.parse(raw);L=h.txlib.locate(raw);q=RS.warp(RS.Q[c]);r0=q.shape[1]/q.shape[0];rec=[];used=set()
    for ti,x0,y0,x1,y1,nx,ny,pad,vis in SL[c]:
        w,hh=(x1-x0)//nx,(y1-y0)//ny;v=int(q.shape[1]*vis);k=(q.shape[1]-v)//2;o=q[:,k:k+v][...,::-1];sz=(L[ti][0]['w'],L[ti][0]['h'])
        def sc(i):
            t_,f_=L[i];z=h.SC.dec(raw,dict(t_,fmt=M['tex'][i]['fmt']),f_);return h.corr_norm(cv2.resize(z[y0:y0+hh,x0:x0+w,:3],(64,32)),cv2.resize(o,(64,32)))
        if pre=='N':
            got=[i for i in [ti]+[j for j in range(len(L)) if j!=ti] if L[i][0]['w']>=max(x1,512) and L[i][0]['h']>=max(y1,512) and M['tex'][i]['fmt'] in(71,75) and i not in used and sc(i)>.8];assert got,(c,pre,ti,'找不到');ti=got[0]
        used.add(ti);t,off=L[ti];t=dict(t,fmt=M['tex'][ti]['fmt']);assert bytes(buf[off:off+t['blob']])==raw[off:off+t['blob']],'這張已被改過'
        im=h.SC.dec(raw,t,off).copy();w,hh=(x1-x0)//nx,(y1-y0)//ny
        v=int(q.shape[1]*vis);k=(q.shape[1]-v)//2;o=q[:,k:k+v][...,::-1]
        s_=h.corr_norm(cv2.resize(im[y0:y0+hh,x0:x0+w,:3],(64,32)),cv2.resize(o,(64,32)));assert s_>.8,(c,pre,ti,s_)   # 確定是舊螢幕才蓋
        asp=r0*vis/1.35 if vis<1 else r0
        new=h.tint_glow(SN.render_screen(c,w,hh,role=ROLE.get((c,len(rec)),('main',0))[0],variant=ROLE.get((c,len(rec)),('main',0))[1],real_asp=asp),pre=='N');tile=np.tile(new,(ny,nx,1))
        if pad:   # 邊緣照重複鋪的規則補滿，遠看不會有縫
            H_,W_=tile.shape[:2];yy=np.arange(-pad,H_+pad)%H_;xx=np.arange(-pad,W_+pad)%W_;tile=tile[yy][:,xx]
        a,b=y0-pad,x0-pad;tile=tile[:im.shape[0]-a,:im.shape[1]-b];im[a:a+tile.shape[0],b:b+tile.shape[1],:3]=tile
        buf[off:off+t['blob']]=h.encode_safe(im,t,raw);rec.append((ti,round(s_,3)))
        if pre=='D':cv2.imwrite(f'補_{c}_{ti}.jpg',np.clip(new[...,::-1]/.8,0,255).astype('u1'))
    open(out+'.t','wb').write(buf);os.replace(out+'.t',out);print(c,pre,st,rec,flush=True)
if __name__=='__main__':
    for a in A:run(*a.split(':'))
