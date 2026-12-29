import subprocess,re,asm
def build(src,addr,syms,opt='-Oz'):
  r=subprocess.run(['clang','-target','aarch64-linux-gnu',opt,'-ffreestanding','-fno-pic','-mgeneral-regs-only','-fno-jump-tables','-fomit-frame-pointer','-fno-asynchronous-unwind-tables','-fno-stack-protector','-mno-outline','-ffixed-x18','-S','-o','-',src],capture_output=True,text=True)
  if r.returncode:raise SystemExit(r.stderr)
  if re.search(r'\badrp\b|\.rodata',r.stdout):raise SystemExit('有常數表:\n'+'\n'.join(l for l in r.stdout.splitlines() if 'adrp' in l or 'rodata' in l))
  o=[]
  for l in r.stdout.splitlines():
    l=l.split('//')[0].rstrip()
    if re.match(r'\s*\.(?!L)',l) and not re.match(r'\s*\.p2align',l):continue
    for k,v in syms.items():l=re.sub(r'\b(bl?)\s+%s$'%k,r'\1 %#x'%v,l)
    o.append(l)
  return asm.asm(addr,'\n'.join(o))
if __name__=='__main__':
  b=build('gen_c.c',0x2e83740,dict(F_start=0x1f2f5ac,F_rec=0x1f334d0,F_star=0x1f31414));print(len(b),hex(len(b)))
