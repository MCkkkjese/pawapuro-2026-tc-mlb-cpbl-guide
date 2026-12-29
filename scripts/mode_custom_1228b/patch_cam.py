"""大聯盟球場跟球／側邊鏡頭自動隱藏內野看台（1228b 邊線提前隱藏修復）
1. 修正 _frD (0x283E660) 鏡頭位置 (+0xa0) 與注視目標 (+0x90) 偏移寫反的 Bug，
   並在往外野看且球接近任一側外野／內野邊線 (|target_x| > 15m 且 |target_x| + target_z > -14m) 時立刻隱藏內野看台。
2. 放寬並左右對稱化 _side (0x2A78B04)：|ball_x| > 15m 且 |ball_x| + ball_z > -14m 即提前隱藏內野看台（距左右邊線垂直距離 < ~10m）。
3. 完整覆寫 1227a 的 0x480140..0x4802DF（嚴格 <= 0x1A0 bytes，0 處 x18/w18，不跨入 0x4802E0）。"""
import os, struct, subprocess, tempfile

CAVE = 0x480140
MAX_LEN = 0x1A0
HIDE = 0x2914390
IDS = [6, 0xd, 0xe, 0xf, 0x10, 0x11, 0x12, 0x15, 0x16, 0x17, 0x18, 0x19, 0x1a, 0x1b, 0x1c, 0x1d, 0x1e, 0x1f, 0x20, 0x22, 0x23, 0x24, 0x28, 0x29, 0x2a, 0x2b]
MASK = sum(1 << i for i in IDS)
Q = [(MASK >> 16 * i) & 0xffff for i in range(3)]

ASM = f""".text
_go:                          // x0=模型；大聯盟球場收起內野看台
  mov w1, #0
_sw:                          // w1=0 收, 1 放
  cbz x0, 1f
  ldr w8, [x0, #0x230]
  cmp w8, #0x2b
  b.hi 1f
  movz x9, #{Q[0]}
  movk x9, #{Q[1]}, lsl #16
  movk x9, #{Q[2]}, lsl #32
  lsr x9, x9, x8
  tbz w9, #0, 1f
  b _go+{HIDE - CAVE}
1: ret

_do:                          // x0=鏡頭, w1=0收/1放；保留 x0
  stp x29, x30, [sp, #-0x20]!
  mov x29, sp
  str x0, [sp, #0x10]
  ldr x8, [x0, #8]
  cbz x8, 3f
  ldr x8, [x8, #0x4e48]
  cbz x8, 3f
  ldr x0, [x8, #0x88]
  bl _sw
3: ldr x0, [sp, #0x10]
  ldp x29, x30, [sp], #0x20
  ret

_follow:                      // 0x2C5E258, 0x2C675E4 取代 mov w8,#0x101
  stp x29, x30, [sp, #-0x10]!
  mov w1, #0
  bl _do
  ldp x29, x30, [sp], #0x10
  mov w8, #0x101
  ret

_side:                        // 0x2A78B04 取代 stp x9,x8,[x20]；保留 s0，返回前 x0=x19
  stp x9, x8, [x20]
  ldr s1, [x20]               // ball_x (0.1m)
  ldr s2, [x20, #8]           // ball_z (0.1m)
  fabs s1, s1                 // |ball_x|
  movz w8, #0x4316, lsl #16   // 150.0 (15.0m)
  fmov s3, w8
  fcmp s1, s3
  b.le 2f
  fadd s1, s1, s2             // |ball_x| + ball_z
  movz w8, #0xC30C, lsl #16   // -140.0 (-14.0m, 距左右邊線垂直距離 < ~9.9m)
  fmov s3, w8
  fcmp s1, s3
  b.le 2f
  stp x29, x30, [sp, #-0x20]!
  mov x29, sp
  str s0, [sp, #0x10]
  ldr x0, [x19, #0x228]
  bl _go
  mov x0, x19
  ldr s0, [sp, #0x10]
  ldp x29, x30, [sp], #0x20
2: ret

_frA:                         // 0x2C5E678 取代 str d10,[sp,#-0x40]!
  stp x29, x30, [sp, #-0x10]!
  mov w1, #0
  bl _do
  ldp x29, x30, [sp], #0x10
  str d10, [sp, #-0x40]!
  b _go+{0x2C5E67C - CAVE}

_frB:                         // 0x2C67CC4 取代 b 0x2C67670
  stp x29, x30, [sp, #-0x10]!
  mov w1, #0
  bl _do
  ldp x29, x30, [sp], #0x10
  b _go+{0x2C67670 - CAVE}

_frD:                         // 0x283E660 取代 sub sp,sp,#0xc0
  ldr s0, [x0, #0xa4]         // cam_y 鏡頭高 (0.1m)
  ldr s1, [x0, #0xa8]         // cam_z 鏡頭 z (0.1m, 本壘後為正)
  ldr s2, [x0, #0x98]         // target_z 目標/球 z (0.1m)
  fsub s4, s2, s1             // target_z - cam_z (<0 往外野看, >=0 往本壘回看)
  fcmp s4, #0.0
  b.pl 5f
  movz w8, #0x42c8, lsl #16   // 100.0 (10.0m)
  fmov s3, w8
  fcmp s0, s3                 // cam_y >= 10m -> 收
  b.ge 4f
  movz w8, #0x4316, lsl #16   // 150.0 (15.0m)
  fmov s3, w8
  fcmp s1, s3                 // cam_z >= 15m -> 收
  b.ge 4f
  ldr s5, [x0, #0x90]         // target_x 目標/球 x (0.1m)
  fabs s5, s5                 // |target_x|
  fcmp s5, s3                 // |target_x| > 15m? (s3=150.0)
  b.le 6f
  fadd s5, s5, s2             // |target_x| + target_z
  movz w8, #0xC30C, lsl #16   // -140.0 (-14.0m)
  fmov s3, w8
  fcmp s5, s3                 // |target_x| + target_z > -14m -> 收
  b.le 6f
4: mov w1, #0
  b 7f
5: movz w8, #0x42c8, lsl #16  // 100.0 (10.0m)
  fmov s3, w8
  fcmp s4, s3                 // target_z - cam_z >= 10m?
  b.lt 6f
  movz w8, #0xc396, lsl #16   // -300.0 (-30.0m)
  fmov s3, w8
  fcmp s1, s3                 // cam_z <= -30m? (鏡頭在外野往回看)
  b.gt 6f
  mov w1, #1
7: stp x29, x30, [sp, #-0x10]!
  bl _do
  ldp x29, x30, [sp], #0x10
6: sub sp, sp, #0xc0
  b _go+{0x283E664 - CAVE}
"""

def _compile():
    with tempfile.TemporaryDirectory() as d:
        s_path = os.path.join(d, "cam.s")
        o_path = os.path.join(d, "cam.o")
        open(s_path, "w").write(ASM)
        subprocess.run(["clang", "-arch", "arm64", "-c", s_path, "-o", o_path], check=True)
        o = open(o_path, "rb").read()
    n = struct.unpack_from("<I", o, 16)[0]
    p = 32
    T = {}
    off = ln = 0
    for _ in range(n):
        c, sz = struct.unpack_from("<2I", o, p)
        if c == 0x19:
            off = struct.unpack_from("<I", o, p + 72 + 48)[0]
            ln = struct.unpack_from("<Q", o, p + 72 + 40)[0]
        if c == 2:
            so, ns, st, _ = struct.unpack_from("<4I", o, p + 8)
            T = {
                o[st + struct.unpack_from("<I", o, so + 16 * i)[0]:].split(b"\0", 1)[0].decode():
                struct.unpack_from("<Q", o, so + 16 * i + 8)[0]
                for i in range(ns)
            }
        p += sz
    code = o[off:off + ln]
    assert len(code) <= MAX_LEN, f"cave overflow: {len(code)} > {MAX_LEN}"
    # Pad remainder up to MAX_LEN (0x1A0) with ARM64 NOP to clear stale 1227a tail
    if len(code) < MAX_LEN:
        code += struct.pack("<I", 0xD503201F) * ((MAX_LEN - len(code)) // 4)
    return code, T

def _b(a, t):
    return struct.pack("<I", 0x14000000 | (((t - a) >> 2) & 0x3ffffff))

def _bl(a, t):
    return struct.pack("<I", 0x94000000 | (((t - a) >> 2) & 0x3ffffff))

def patches():
    code, T = _compile()
    return [
        (CAVE, code),
        (0x2C5E258, _bl(0x2C5E258, CAVE + T["_follow"])),
        (0x2C675E4, _bl(0x2C675E4, CAVE + T["_follow"])),
        (0x2A78B04, _bl(0x2A78B04, CAVE + T["_side"])),
        (0x2C5E678, _b(0x2C5E678, CAVE + T["_frA"])),
        (0x2C67CC4, _b(0x2C67CC4, CAVE + T["_frB"])),
        (0x283E660, _b(0x283E660, CAVE + T["_frD"])),
    ]

if __name__ == "__main__":
    code, T = _compile()
    print("patch_cam OK:", {k: hex(CAVE + v) for k, v in sorted(T.items(), key=lambda x: x[1])}, "len:", hex(len(code)))
