from asm import asm
# ①大賽選隊：從清單往下跳回參賽隊時，欄位不可超過實際隊數（2 隊賽原本會停在不存在的第 3 格→讀到亂碼閃退）
# ②戰力條保險：守位超出範圍的球員跳過不計
C=0x3ef100;D=0x3ef120
def patches():return [(0x2dcf000,asm(0x2dcf000,'b %#x'%C)),(C,asm(C,'ldr w28,[x21,#0x20];cmp w28,#12;b.lo %#x;b 0x2dcefe0;b 0x2dcf004'%(C+16))),
  (0x2706d50,asm(0x2706d50,'b %#x'%D)),(D,asm(D,'ldr w8,[x0,#0x178];ldr x9,[x0,#0x1a0];ldp x10,x9,[x9];sub x9,x9,x10;asr x9,x9,#5;cbz x9,%#x;cmp w8,w9;csel w8,w9,w8,hi;b 0x2706d54'%(D+32)))]
