# 快速奪冠／大賽模式（Championship）：開頭四聯盟選單＋補齊全部 48 隊（含國民／運動家／落磯／白襪）
import re, struct
import cc
from asm import asm

Z = '/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b/'
LO, HI = 0x1571a90, 0x1573000   # 整個沒人用的函式（找空位.py）。原本的 0x1a5196c 在 29 處呼叫的函式中間
TT = 0x5315a00                  # 共用 patch_menu.py 的按鈕標題字串表
TT_CMP = 0x5315c40              # 緊接在 TT (0x5315a00..0x5315c37) 後方的空位，至 0x5316000 (960B)

MLB30 = [
  # AL (15): NYY BOS TOR BAL TB CLE MIN DET KC CHW HOU SEA TEX LAA OAK
  0xfc, 0xfd, 0x113, 0x103, 0x11b, 0x114, 0x117, 0x119, 0x118, 0x124, 0xfe, 0x112, 0x105, 0x11f, 0x122,
  # NL (15): ATL NYM PHI MIA WSH MIL CHC STL PIT CIN LAD SD SF ARI COL
  0x102, 0x100, 0x101, 0x120, 0x121, 0x115, 0x104, 0x11d, 0x11e, 0x11c, 0xfb, 0xff, 0x11a, 0x116, 0x123,
]
NPB12 = [0xb, 7, 9, 6, 8, 0xa, 5, 4, 0, 1, 2, 3]
CPBL6 = [0xf5, 0xf6, 0xf7, 0xf8, 0xf9, 0xfa]
ALL48 = MLB30 + CPBL6 + NPB12
MLB19 = [0x11d, 0x119, 0x11b, 0x118, 0x11a, 0x11c, 0x117, 0x116, 0x112, 0x113, 0x114, 0x115, 0x11f, 0x11e, 0x120, 0x121, 0x122, 0x123, 0x124]

CS = [
  '大聯盟　全３０隊任選（２～８隊）',
  '日本職棒　全１２隊任選（２～８隊）',
  '中華職棒　全６隊任選（２～８隊）',
  '全部４８隊（大聯盟＋中職＋日職）自由混搭',
]

def table():
  assert len(set(MLB30)) == 30 and len(set(ALL48)) == 48 and len(set(MLB19)) == 19
  b = bytearray()
  b += struct.pack('<30H', *MLB30)   # +0x00 (60B)
  b += struct.pack('<12H', *NPB12)   # +0x3c (24B)
  b += struct.pack('<6H', *CPBL6)    # +0x54 (12B)
  b += struct.pack('<48H', *ALL48)   # +0x60 (96B)
  b += struct.pack('<19H', *MLB19)   # +0xc0 (38B)
  b += bytes(2)                      # +0xe6 (2B align -> +0xe8)
  assert len(b) == 0xe8
  hdr = bytearray(8)
  txt = b''
  for i, s in enumerate(CS):
    struct.pack_into('<H', hdr, i * 2, 0xf0 + len(txt))
    txt += s.encode() + b'\0'
  out = bytes(b + hdr + txt)
  assert TT_CMP + len(out) <= 0x5316000, hex(TT_CMP + len(out))
  return out

def adrp(pc, t, rd):
  d = ((t >> 12) - (pc >> 12)) & 0x1fffff
  return '.word %#x' % (0x90000000 | ((d & 3) << 29) | ((d >> 2) << 5) | rd)

def patches():
  T = table()
  r = [(TT_CMP, T)]
  a = LO

  # CG(n): 0:pad 1:disp_env([[0x54560d0]]+0x10) 2:TT 3:TT_CMP 4:ok_key 5:back_key 6:chk_mgr 7:"CMP_TEAM_ENTRY.CHK" 8:"CMP_tmjoin_01_win_choice" 9:CMP_STATE(0x11333246)
  L = []; pc = a
  def e(x):
    nonlocal pc
    L.append(x); pc += 4
  tg = [
    (0x6727a58, 1),
    (0x54560d0, 3),   # 3 = ldr [x0]; ldr [x0]; ldr [x0, #0x10]
    (TT, 0),
    (TT_CMP, 0),
    (0x5a53ed0, 0),
    (0x5a53ed4, 0),
    (0x11296d80, 0),
    (0x2f7b3d8, 0),   # "COMMON_2D.CHK"
    (0x3309374, 0),
    (0x11333246, 0),
  ]
  for i, (t, d) in enumerate(tg):
    e('cmp w0,#%d' % i); e('b.ne L%d' % i); e(adrp(pc, t, 0)); e('add x0,x0,#%#x' % (t & 0xfff))
    if d == 1:
      e('ldr x0,[x0]')
    elif d == 3:
      e('ldr x0,[x0]'); e('ldr x0,[x0]'); e('ldr x0,[x0,#0x10]')
    e('ret'); L.append('L%d:' % i)
  e('ret')
  g = asm(a, '\n'.join(L)); CG = a; r.append((a, g)); a += len(g)

  sy = dict(
    CG=CG, pos=0x2e83e10, snd=0x2e83e24,
    alloc=0x2b37570, box_new=0x27402a4, btn_new=0x2792780, add_child=0x2789200, btn_reg=0x2757700,
    node1=0x2db8d20, node2=0x2db99f0,
    chk=0x2e5de40, cmp_init=0x26ffb10,
  )
  src = open(Z + 'menu/cmp_menu.c').read()
  for n in ('cmp_kill2', 'cmp_menu'):
    t = src
    for o in ('cmp_kill2', 'cmp_menu'):
      if o != n:
        if o == 'cmp_kill2':
          t = re.sub(r'\nvoid cmp_kill2\(u8\*v\)', '\nextern void cmp_kill2(u8*);static inline void cmp_kill2_(u8*v)', t)
        else:
          t = re.sub(r'\nint cmp_menu\(u8\*sc\)', '\nstatic inline int cmp_menu_(u8*sc)', t)
    f = Z + 'menu/_%s.c' % n
    open(f, 'w').write(t)
    c = cc.build(f, a, sy)
    sy[n] = a; r.append((a, c)); a += len(c)

  # Dynamic cat 1 table pointer helper (returns x28 = MLB30 / NPB12 / CPBL6 / ALL48)
  tptr = a; pc = a; L = []
  e(adrp(pc, 0x11333246, 9)); e('add x9,x9,#%#x' % (0x11333246 & 0xfff))
  e('ldrb w9,[x9]')
  e(adrp(pc, TT_CMP, 28)); e('add x28,x28,#%#x' % (TT_CMP & 0xfff))
  e('cmp w9,#1'); e('b.ne T2'); e('add x28,x28,#0x3c'); e('ret')
  L.append('T2:'); e('cmp w9,#2'); e('b.ne T3'); e('add x28,x28,#0x54'); e('ret')
  L.append('T3:'); e('cmp w9,#3'); e('b.ne T0'); e('add x28,x28,#0x60')
  L.append('T0:'); e('ret')
  c = asm(a, '\n'.join(L)); r.append((a, c)); a += len(c)

  # Dynamic cat 1 count compare helper (sets flags for cmp x19, count)
  tcnt = a; pc = a; L = []
  e(adrp(pc, 0x11333246, 9)); e('add x9,x9,#%#x' % (0x11333246 & 0xfff))
  e('ldrb w9,[x9]')
  e('mov w8,#0x1e')           # mode 0: MLB 30
  e('cmp w9,#1'); e('b.ne C2'); e('mov w8,#0xc'); e('b C0')
  L.append('C2:'); e('cmp w9,#2'); e('b.ne C3'); e('mov w8,#0x6'); e('b C0')
  L.append('C3:'); e('cmp w9,#3'); e('b.ne C0'); e('mov w8,#0x30')
  L.append('C0:'); e('cmp x19,x8'); e('ret')
  c = asm(a, '\n'.join(L)); r.append((a, c)); a += len(c)

  # Hook at 0x26ffca4 (CMP_TEAM_ENTRY update, BEFORE jump table -> 0 jt hits)
  hk = a
  st = asm(a, '''
    ldr w8,[x0,#0x68]
    cmp w8,#1
    b.ne L0
    stp x29,x30,[sp,#-0x20]!
    str x0,[sp,#0x10]
    bl %#x
    mov w8,w0
    ldr x0,[sp,#0x10]
    ldp x29,x30,[sp],#0x20
    cbz w8,L0
    mov w0,#1
    ret
    L0:
    ldr w8,[x0,#0x68]
    b 0x26ffca8
  ''' % sy['cmp_menu'])
  r.append((a, st)); a += len(st)

  # View dtor hook at 0x26fd644
  kd = a
  de = asm(a, '''
    stp x29,x30,[sp,#-0x10]!
    mov x0,x19
    bl %#x
    ldr x0,[x19,#0x98]
    ldp x29,x30,[sp],#0x10
    ret
  ''' % sy['cmp_kill2'])
  r.append((a, de)); a += len(de)

  # Zero-init extended view fields [x0,#0xb8..#0xef] at 0x26ffba8
  zk = a
  zr = asm(a, '''
    stp xzr,xzr,[x0,#0xa0]
    stp xzr,xzr,[x0,#0xb8]
    stp xzr,xzr,[x0,#0xc8]
    stp xzr,xzr,[x0,#0xd8]
    str xzr,[x0,#0xe8]
    ret
  ''')
  r.append((a, zr)); a += len(zr)

  assert a <= HI, (hex(a), hex(HI))
  patches.end = a

  J = lambda x, s: r.append((x, asm(x, s)))
  # 1. cat 3 MLB19 fix (add WSH/OAK/COL/CHW)
  J(0x2704b44, 'cmp x19,#0x13')
  r.append((0x2704b4c, asm(0x2704b4c, adrp(0x2704b4c, TT_CMP + 0xc0, 8) + '\nadd x8,x8,#%#x' % ((TT_CMP + 0xc0) & 0xfff))))
  # 2. cat 1 dynamic league table
  J(0x270391c, 'bl %#x' % tptr)
  J(0x2703920, 'nop')
  J(0x2703964, 'bl %#x' % tcnt)
  # 3. CMP_TEAM_ENTRY view extension + dtor + opening 4-league menu
  J(0x26ffb58, 'mov w0,#0xf0')
  J(0x26ffba8, 'bl %#x' % zk)
  J(0x26fd644, 'bl %#x' % kd)
  J(0x26ffca4, 'b %#x' % hk)
  return r

if __name__ == '__main__':
  r = patches()
  print('patch_cmp_menu:', len(r), '處, 用到', hex(patches.end), '剩', HI - patches.end, 'TT_CMP len', len(table()))
