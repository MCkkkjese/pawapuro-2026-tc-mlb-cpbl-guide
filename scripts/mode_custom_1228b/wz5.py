exec(open('wz1.py').read().split("for r,c in((12,12)")[0])
def show(R,e,nm):
  ty,x=R[e];print(nm,hex(e),'動作',x[0])
  for q in range(x[0]):
    a=struct.unpack_from('<I',x,1+4*q)[0];y=R[a][1];g=struct.unpack_from('<I',y,2)[0];print('  動作',hex(a),'類',hex(struct.unpack_from('<H',y,0)[0]),'→',hex(g),R[g][0] if g in R else '不在庫',len(y))
    if g in R and y[1]==4:
      t,z=R[g];ids=[(o,hex(v)) for o in range(len(z)-3) for v in[struct.unpack_from('<I',z,o)[0]] if v in R];print('    目標型',t,'長',len(z),'內含',ids[:12])
      for o,h in ids:
        v=int(h,16)
        if R[v][0]==2:print('      聲音',h,'音檔',hex(struct.unpack_from('<I',R[v][1],5)[0]),'編碼',hex(struct.unpack_from('<I',R[v][1],0)[0]),R[v][1][:24].hex())
show(A,0x4a26702,'現 通用');show(Z,0x4a26702,'原 通用');show(A,0x7000001f,'現 中華隊')
