import sys;sys.path.insert(0,'t30');sys.path.insert(0,'.')
import build30,cc,asm,mem
r,pl,sz=build30.build();c=cc.build('t30/tst.c',0x630fb8,dict(fill30=pl['fill30']));b=mem.b()
mem.code(b+0x630fb8,c);mem.code(b+0x1effa10,asm.asm(0x1effa10,'bl 0x630fb8'));print('測試選隊已套',len(c))
