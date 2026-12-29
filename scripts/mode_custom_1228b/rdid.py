import mem;b=mem.b();print('路由收到',hex(mem.u32(b+0x11333248)),'觀眾次數',mem.u32(b+0x113367f0),[(hex(mem.u32(b+0x113367f8+8*i)),mem.u32(b+0x113367fc+8*i)) for i in range(8)])
