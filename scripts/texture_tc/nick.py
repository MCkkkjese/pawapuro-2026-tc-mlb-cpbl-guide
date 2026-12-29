"""稱號：由主程式 RELA 表取 (r_offset → 日文, 現行繁中)"""
import struct,json
M='/Volumes/威中Mac/本地switch/games/2026-2027/image/mac/main.patched.bin'
b=open(M,'rb').read();S=json.load(open('../../拆包遊戲/pawapuro2026/work/rodata_jp_all.json'));A={s['va']:s['jp'] for s in S['strings']}
fo,va,n=S['info']['ro']
def txt(v):
    if v in A:e=v+[s for s in[1]][0]
    q=v;e=b.index(b'\0',q);return b[q:e].decode('utf8','replace')
def run(anchor):
    """anchor=addend 所在檔案位移；沿 r_offset 每 8 連續往前後延伸"""
    q=anchor-16;r=lambda q:struct.unpack_from('<QQq',b,q);T={}
    o,i,a=r(q);k=0;info=i
    return o
if __name__=='__main__':
    p=0x58fe428-16
    for k in(-60,-50,-49,-48,-47,-46,-1,0,1,2):
        o,i,a=struct.unpack_from('<QQQ',b,p+24*k);print(k,hex(o),hex(i),hex(a),A.get(a),txt(a) if va<=a<va+n else None)
    for k in(-3,-2,-1,0,1,2):print(b[p+8*k:p+8*k+8].hex(),end=' ')
    base=0x58fe428-47*8;rows=[]
    for i in range(-700,1400):
        a=struct.unpack_from('<Q',b,base+8*i)[0]
        rows.append((i,A.get(a),txt(a) if va<=a<va+n else None))
    json.dump(rows,open('nick.json','w'),ensure_ascii=False)
    for i in list(range(-6,6))+list(range(380,470))+list(range(820,960)):print(rows[i+700],end=' ')
