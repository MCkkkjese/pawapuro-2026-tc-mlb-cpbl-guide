# 生涯模式（My Life）開頭四聯盟選單：大聯盟（30隊任選＋14隊安全聯盟）／日職12／中職6／自由組隊
import re
import cc
from asm import asm

Z = '/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b/'
LO, HI = 0x62f344, 0x62fff8   # 3,252B 已驗證無人引用 dead code（jt_hits=0）
C2, C2_HI = 0x1573000, 0x1573c24  # 整個沒人用的函式（找空位.py）。原本的 0x1f42d94 是開季算球員成長的查表跳轉目標，會卡死
TT = 0x5315a00                # 共用 patch_menu.py 的字串與球隊表

def adrp(pc, t, rd):
  d = ((t >> 12) - (pc >> 12)) & 0x1fffff
  return '.word %#x' % (0x90000000 | ((d & 3) << 29) | ((d >> 2) << 5) | rd)

def patches():
  r = []
  a2 = C2
  # G(n): 放在 C2 區段，節省主 cave 空間
  L = []; pc = a2
  def e(x):
    nonlocal pc
    L.append(x); pc += 4
  tg = [
    (0x6727a58, 1),
    (0xc5340f8, 1),
    (0x5451070, 4),   # 4 = ldr [x0]; ldr [x0]; ldr [x0, #0x58]
    (TT, 0),
    (0x59dc680, 0),
    (0x5a53ed0, 0),
    (0x5a53ed4, 0),
    (0x11296d80, 0),
    (0x36a2f19, 0),
    (0x33c8a61, 0),
    (0x11333245, 0),
  ]
  for i, (t, d) in enumerate(tg):
    e('cmp w0,#%d' % i); e('b.ne L%d' % i); e(adrp(pc, t, 0)); e('add x0,x0,#%#x' % (t & 0xfff))
    if d == 1:
      e('ldr x0,[x0]')
    elif d == 4:
      e('ldr x0,[x0]'); e('ldr x0,[x0]'); e('ldr x0,[x0,#0x58]')
    e('ret'); L.append('L%d:' % i)
  e('ret')
  g = asm(a2, '\n'.join(L)); G = a2; r.append((a2, g)); a2 += len(g)
  a = LO

  sy = dict(
    G=G, pos=0x2e83e10, snd=0x2e83e24,
    alloc=0x2b37570, grid_new=0x1e708f0, grid_init=0x1e70170, grid_cell=0x1e70c68,
    node1=0x2db8d20, node2=0x2db99f0, tname=0xd16770, anim=0x275c860,
    chk=0x2e5de40, win=0x2743eb8, upd=0x2745ee0, fade=0x2738da8,
  )
  src = open(Z + 'menu/myl_menu.c').read()
  for n in ('myl_kill2', 'myl_menu'):
    t = src
    for o in ('myl_kill2', 'myl_menu'):
      if o != n:
        if o == 'myl_kill2':
          t = re.sub(r'\nvoid myl_kill2\(u8\*sc\)', '\nextern void myl_kill2(u8*);static inline void myl_kill2_(u8*sc)', t)
        else:
          t = re.sub(r'\nint myl_menu\(u8\*sc\)', '\nstatic inline int myl_menu_(u8*sc)', t)
    f = Z + 'menu/_%s.c' % n
    open(f, 'w').write(t)
    if n == 'myl_kill2':
      c = cc.build(f, a2, sy); sy[n] = a2; r.append((a2, c)); a2 += len(c)
    else:
      c = cc.build(f, a, sy); sy[n] = a; r.append((a, c)); a += len(c)

  # Trampolines 放在 C2 區段
  hk = a2
  st = asm(a2, '''
    ldr w8,[x19,#0x88]
    cmp w8,#2
    b.ne L0
    mov x0,x19
    bl %#x
    cbz w0,L0
    b 0x1527ab8
    L0:
    ldr w8,[x19,#0x88]
    b 0x1527608
  ''' % sy['myl_menu'])
  r.append((a2, st)); a2 += len(st)

  kd = a2
  de = asm(a2, '''
    stp x29,x30,[sp,#-0x10]!
    mov x0,x19
    bl %#x
    ldr x0,[x19,#0x78]
    ldp x29,x30,[sp],#0x10
    ret
  ''' % sy['myl_kill2'])
  r.append((a2, de)); a2 += len(de)

  zk = a2
  zr = asm(a2, '''
    stp xzr,xzr,[x0,#0xa0]
    stp xzr,xzr,[x0,#0xd0]
    stp xzr,xzr,[x0,#0xe0]
    stp xzr,xzr,[x0,#0xf0]
    stp xzr,xzr,[x0,#0x100]
    ret
  ''')
  r.append((a2, zr)); a2 += len(zr)

  assert a <= HI, (hex(a), hex(HI))
  assert a2 <= C2_HI, (hex(a2), hex(C2_HI))
  patches.end = a
  patches.c2_end = a2

  J = lambda x, s: r.append((x, asm(x, s)))
  J(0x1506a04, 'mov w0,#0x110')
  J(0x1506aa8, 'bl %#x' % zk)
  J(0x1527604, 'b %#x' % hk)
  J(0x15298e8, 'bl %#x' % kd)
  return r

if __name__ == '__main__':
  r = patches()
  print('patch_myl_menu:', len(r), '處, 用到', hex(patches.end), '剩', HI - patches.end)
