"""大聯盟球場：球打出去、鏡頭跟球時一律收起內野看台，不再蓋住邊線與角落（1227a）。python patch_field_camera.py [apply|--revert]（不給＝試算；環境變數 MAIN 可改目標檔）
1225a 只在 A/B 兩個跟球鏡頭「啟動」時收一次，漏了：(1) 比賽自動鏡頭 D（vtable 0x54044c0，每格 0x283E660）完全沒掛；(2) 收了之後又被 0x2849F48 等處打開；(3) 編號表漏芬威(6)、誤放宮城(0xc)。
現在：A 每格 0x2C5E678、B 每格 0x2C67CC4 都收；D 每格依鏡頭判斷：往外野看且（高 10m 以上或在本壘後 15m 外）→ 收，在外野往回看 → 放回。側邊鏡頭 0x2A78B04 同前。
下一球／過場由遊戲原本的程式恢復（0x2A64DBC、0x28A4438）。球場編號＝模型+0x230；日職 0~5、7~0xC、北海道、西宮、大阪完全不動。程式放在 0x480140：OpenSSL RIPEMD-160 內部（遊戲用不到），原內容存 patch_field_camera.bin。"""
import os,shutil,struct,subprocess,sys,time,tempfile,hashlib
F=os.environ.get("MAIN") or "/Volumes/威中Mac/本地switch/games/2026-2027/image/mac/main.patched.bin";CAVE=0x480140;HIDE=0x2914390
IDS=[6,0xd,0xe,0xf,0x10,0x11,0x12,0x15,0x16,0x17,0x18,0x19,0x1a,0x1b,0x1c,0x1d,0x1e,0x1f,0x20,0x22,0x23,0x24,0x28,0x29,0x2a,0x2b];MASK=sum(1<<i for i in IDS)
q=[(MASK>>16*i)&0xffff for i in range(3)]
ASM=f""".text
_go:                      // x0=模型；是大聯盟球場才收起內野
  mov w1,#0
_sw:                      // w1=0 收 1 放
  cbz x0,1f
  ldr w8,[x0,#0x230]
  cmp w8,#0x2b
  b.hi 1f
  movz x9,#{q[0]}
  movk x9,#{q[1]},lsl #16
  movk x9,#{q[2]},lsl #32
  lsr x9,x9,x8
  tbz w9,#0,1f
  b _go+{HIDE-CAVE}
1: ret
_follow:                  // 取代 mov w8,#0x101
  stp x29,x30,[sp,#-0x20]!
  mov x29,sp
  str x0,[sp,#0x10]
  ldr x8,[x0,#8]
  ldr x8,[x8,#0x4e48]
  ldr x0,[x8,#0x88]
  bl _go
  ldr x0,[sp,#0x10]
  ldp x29,x30,[sp],#0x20
  mov w8,#0x101
  ret
_side:                    // 取代 stp x9,x8,[x20]；s0 要保留
  stp x9,x8,[x20]
  ldr s1,[x20]
  ldr s2,[x20,#8]
  mov w8,#{0x43960000>>16},lsl #16   // 300.0
  fmov s3,w8
  fcmp s1,s3
  b.le 2f
  fadd s1,s1,s2
  mov w8,#{0xC2F00000>>16},lsl #16   // -120.0
  fmov s3,w8
  fcmp s1,s3
  b.le 2f
  stp x29,x30,[sp,#-0x20]!
  mov x29,sp
  str s0,[sp,#0x10]
  ldr x0,[x19,#0x228]
  bl _go
  mov x0,x19
  ldr s0,[sp,#0x10]
  ldp x29,x30,[sp],#0x20
2: ret
_mdl:                     // x0=鏡頭 → 模型
  ldr x8,[x0,#8]
  ldr x8,[x8,#0x4e48]
  cbz x8,3f
  ldr x0,[x8,#0x88]
  ret
3: mov x0,#0
  ret
_hide:                    // 保留 x0
  stp x29,x30,[sp,#-0x20]!
  mov x29,sp
  str x0,[sp,#0x10]
  bl _mdl
  bl _go
  ldr x0,[sp,#0x10]
  ldp x29,x30,[sp],#0x20
  ret
_frA:                     // 0x2C5E678 str d10,[sp,#-0x40]!
  stp x29,x30,[sp,#-0x10]!
  bl _hide
  ldp x29,x30,[sp],#0x10
  str d10,[sp,#-0x40]!
  b _go+{0x2C5E67C-CAVE}
_frB:                     // 0x2C67CC4 b 0x2C67670
  stp x29,x30,[sp,#-0x10]!
  bl _hide
  ldp x29,x30,[sp],#0x10
  b _go+{0x2C67670-CAVE}
_frD:                     // 0x283E660 sub sp,sp,#0xc0
  ldr s0,[x0,#0x94]       // 鏡頭高
  ldr s1,[x0,#0x98]       // 鏡頭 z（本壘後為正）
  ldr s2,[x0,#0xa8]       // 目標 z
  fsub s2,s2,s1
  fcmp s2,#0.0
  b.pl 5f
  movz w8,#0x42c8,lsl #16 // 100.0
  fmov s3,w8
  fcmp s0,s3
  b.ge 4f
  movz w8,#0x4316,lsl #16 // 150.0
  fmov s3,w8
  fcmp s1,s3
  b.lt 6f
4: stp x29,x30,[sp,#-0x10]!
  bl _hide
  ldp x29,x30,[sp],#0x10
  b 6f
5: movz w8,#0x42c8,lsl #16
  fmov s3,w8
  fcmp s2,s3
  b.lt 6f
  movz w8,#0xc396,lsl #16 // -300.0
  fmov s3,w8
  fcmp s1,s3
  b.gt 6f
  stp x29,x30,[sp,#-0x20]!
  mov x29,sp
  str x0,[sp,#0x10]
  bl _mdl
  mov w1,#1
  bl _sw
  ldr x0,[sp,#0x10]
  ldp x29,x30,[sp],#0x20
6: sub sp,sp,#0xc0
  b _go+{0x283E664-CAVE}
"""
def code():
    d=tempfile.mkdtemp();s=ASM.replace("mov w8,#17302,lsl #16","movz w8,#17302,lsl #16").replace(f"mov w8,#{0xC2F0},lsl #16",f"movz w8,#{0xC2F0},lsl #16");open(d+"/a.s","w").write(s);subprocess.run(["clang","-arch","arm64","-c",d+"/a.s","-o",d+"/a.o"],check=True)
    o=open(d+"/a.o","rb").read();n=struct.unpack_from("<I",o,16)[0];p=32;T={}
    for _ in range(n):
        c,sz=struct.unpack_from("<2I",o,p)
        if c==0x19:off=struct.unpack_from("<I",o,p+72+48)[0];ln=struct.unpack_from("<Q",o,p+72+40)[0]
        if c==2:so,ns,st,_=struct.unpack_from("<4I",o,p+8);T={o[st+struct.unpack_from("<I",o,so+16*i)[0]:].split(b"\0",1)[0].decode():struct.unpack_from("<Q",o,so+16*i+8)[0] for i in range(ns)}
        p+=sz
    return o[off:off+ln],T
def bb(a,t):return 0x14000000|((t-a)>>2)&0x3ffffff
def bl(a,t):return 0x94000000|((t-a)>>2)&0x3ffffff
def main():
    b=bytearray(open(F,"rb").read());m0=hashlib.md5(b).hexdigest();c,T=code();u=lambda a:struct.unpack_from("<I",b,a)[0];rev="--revert" in sys.argv
    P=[(0x2C5E258,0x52802028,bl(0x2C5E258,CAVE+T["_follow"])),(0x2C675E4,0x52802028,bl(0x2C675E4,CAVE+T["_follow"])),(0x2A78B04,0xA9002289,bl(0x2A78B04,CAVE+T["_side"])),(0x2C5E678,0xFC1C0FEA,bb(0x2C5E678,CAVE+T["_frA"])),(0x2C67CC4,bb(0x2C67CC4,0x2C67670),bb(0x2C67CC4,CAVE+T["_frB"])),(0x283E660,0xD10303FF,bb(0x283E660,CAVE+T["_frD"]))]
    on=u(P[0][0])==P[0][2];print("目前","已套用" if on else "未套用",m0,{k:hex(CAVE+v) for k,v in T.items()},"長度",len(c))
    O=os.path.splitext(os.path.abspath(__file__))[0]+".bin";S={int(l.split()[0],16) for f in("main.sites.tsv","main.widen.tsv","main.gates.tsv") for l in open("/Volumes/威中Mac/本地switch/games/2026-2027/image/mac/"+f) if l.startswith("0x")}
    for a,o,n in P:assert not {a-4,a,a+4}&S,hex(a)
    for a,o,n in P:assert u(a)==(n if on else o),(hex(a),hex(u(a)),hex(o))
    assert not any(CAVE-4<=a<CAVE+len(c)+4 for a in S) and (not on or b[CAVE:CAVE+len(c)]==c)
    if not on:
        old=bytes(b[CAVE:CAVE+len(c)])
        if not os.path.exists(O):open(O,"wb").write(old)
        assert open(O,"rb").read()==old
    if len(sys.argv)<2 or on!=rev:return print("不寫入")
    for a,o,n in P:struct.pack_into("<I",b,a,o if rev else n)
    b[CAVE:CAVE+len(c)]=open(O,'rb').read() if rev else c
    bk=F+f".bak_before_field_camera_{int(time.time())}";shutil.copy2(F,bk);open(F+".tmp","wb").write(b);shutil.copymode(F,F+".tmp");os.replace(F+".tmp",F);print("寫入完成",hashlib.md5(b).hexdigest(),"備份",bk)
if __name__=="__main__":main()
