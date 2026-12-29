"""大聯盟球場：球打出去、鏡頭跟球時一律收起內野看台，不再蓋住邊線與角落（1225a）。python patch_field_camera.py [apply|--revert]（不給＝試算）
原廠只有打擊鏡頭 4~6、8~11 型會收（0x2849F48 依 [使用者*0x128+0x3E6C]），0~3、7 型整場不收。
掛點：跟球鏡頭啟動 0x2C5E258、0x2C675E4 → 收內野；側邊鏡頭每格 0x2A78B04 → 看向一壘後方右邊線（x>30m 且 x+z>-12m）才收。
下一球／過場由遊戲原本的程式（0x2849F48、0x2A64DBC、0x28A4438）恢復。球場編號＝模型+0x230；日職 0~0xB、北海道、西宮、大阪完全不動。程式放在 0x480140：OpenSSL RIPEMD-160 內部（遊戲用不到），原內容存 patch_field_camera.bin。"""
import os,shutil,struct,subprocess,sys,time,tempfile,hashlib
F=__import__("os").environ["MAIN"];CAVE=0x480140;HIDE=0x2914390
IDS=[0xc,0xd,0xe,0xf,0x10,0x11,0x12,0x15,0x16,0x17,0x18,0x19,0x1a,0x1b,0x1c,0x1d,0x1e,0x1f,0x20,0x22,0x23,0x24,0x28,0x29,0x2a,0x2b];MASK=sum(1<<i for i in IDS)
q=[(MASK>>16*i)&0xffff for i in range(3)]
ASM=f""".text
_go:                      // x0=模型；是大聯盟球場才收起內野
  cbz x0,1f
  ldr w8,[x0,#0x230]
  cmp w8,#0x2b
  b.hi 1f
  movz x9,#{q[0]}
  movk x9,#{q[1]},lsl #16
  movk x9,#{q[2]},lsl #32
  lsr x9,x9,x8
  tbz w9,#0,1f
  mov w1,#0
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
def bl(a,t):return 0x94000000|((t-a)>>2)&0x3ffffff
def main():
    b=bytearray(open(F,"rb").read());m0=hashlib.md5(b).hexdigest();c,T=code();u=lambda a:struct.unpack_from("<I",b,a)[0];rev="--revert" in sys.argv
    P=[(0x2C5E258,0x52802028,bl(0x2C5E258,CAVE+T["_follow"])),(0x2C675E4,0x52802028,bl(0x2C675E4,CAVE+T["_follow"])),(0x2A78B04,0xA9002289,bl(0x2A78B04,CAVE+T["_side"]))]
    on=u(P[0][0])==P[0][2];print("目前","已套用" if on else "未套用",m0,{k:hex(CAVE+v) for k,v in T.items()},"長度",len(c))
    for a,o,n in P:assert u(a)==(n if on else o),(hex(a),hex(u(a)),hex(o))
    O="/Volumes/威中Mac/實況野球2026/TheShow球場/反組譯/舊_patch_field_camera_1225a.bin";S={int(l.split()[0],16) for f in("main.sites.tsv","main.widen.tsv","main.gates.tsv") for l in open("/Volumes/威中Mac/本地switch/games/2026-2027/image/mac/"+f) if l.startswith("0x")}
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
