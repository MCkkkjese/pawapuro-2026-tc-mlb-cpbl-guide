"""開機前掛好的音效監聽（不在執行中改程式）。
  python 音效監聽.py 裝   → 把 out.bin 加監聽寫成測試用主程式
  python 音效監聽.py 還原 → 放回 out.bin
  python 音效監聽.py 聽 檔名 秒數 → 每 0.3 秒讀環形紀錄，把播放事件存檔
監聽碼放在 0x2E83FC4（檔尾 60 bytes 空位），紀錄放在 0x5A57980（.data 空位）"""
import sys,os,time,json,struct,hashlib
H='/Volumes/威中Mac/實況野球2026';O=H+'/libs/模式自訂/重做主程式_1228b/out.bin';M=H+'/模式測試/mac/main.patched.bin'
PE=0x2E6D730;TR=0x2E83FC4;BUF=0x5A57980;N=128
def build():
    from asm import asm
    d=bytearray(open(O,'rb').read())
    assert d[TR:0x2E84000]==bytes(0x2E84000-TR) and d[BUF:BUF+8+N*8]==bytes(8+N*8)
    assert d[PE:PE+4]==bytes.fromhex('ff4304d1')
    c=asm(TR,f'''nop
add x9, x9, #{BUF&0xfff:#x}
ldr w10, [x9]
and w11, w10, #{N-1}
add w10, w10, #1
str w10, [x9]
add x9, x9, x11, lsl #3
stp w0, w2, [x9, #8]
sub sp, sp, #0x110
b {PE+4:#x}''')
    # adrp 直接編碼，避免組譯器以 0 為基準算錯頁
    im=(BUF>>12)-(TR>>12);c=struct.pack('<I',0x90000000|(im&3)<<29|((im>>2)&0x7ffff)<<5|9)+c[4:]
    assert len(c)<=0x2E84000-TR;d[TR:TR+len(c)]=c
    d[PE:PE+4]=asm(PE,f'b {TR:#x}');return d
def put(b):
    open(M+'.t','wb').write(b);os.replace(M+'.t',M);print(hashlib.md5(b).hexdigest())
def names():
    d=json.load(open(H+'/工作區/mlb_audio_stage/mlb30_events.json'));K={}
    for r,e in d['col16'].items():K[e]=f'MLB通用 列{r}'
    for c,t in d['teams'].items():
        for r,e in t['events'].items():K.setdefault(e,f"{t['abbr']} 列{r}")
    for s in d['stars']:K[s['event_id']]=f"球星 {s['abbr']} {s['name']}"
    for i,n in enumerate('中信兄弟 樂天桃猿 富邦悍將 統一獅 味全龍 台鋼雄鷹 中華隊(元年)'.split()):K[0x70000001+5*i]='中職開場 '+n
    return K
def listen(fn,sec):
    import mem;b=mem.b()+BUF;K=names();last=0;t0=time.time();f=open(fn,'w')
    while time.time()-t0<sec:
        try:
            r=mem.rd(b,8+N*8)
        except Exception as e:print('連線斷',e,file=f);break
        n=struct.unpack_from('<I',r)[0]
        if n-last>N:print('漏',n-last-N,file=f);last=n-N
        for i in range(last,n):
            e,g=struct.unpack_from('<II',r,8+(i%N)*8);print(f'{time.time()-t0:.1f} {e:#010x} {g} {K.get(e,"")}',file=f)
        last=n;f.flush();time.sleep(.3)
if __name__=='__main__':
    a=sys.argv[1]
    if a=='裝':put(build())
    elif a=='還原':put(open(O,'rb').read())
    else:listen(sys.argv[2],float(sys.argv[3]))
