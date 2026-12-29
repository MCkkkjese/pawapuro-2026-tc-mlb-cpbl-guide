import sys;a=sys.argv[1:];sys.argv=['x']
exec(open('refs.py').read())
for x in a:
  l=int(x,16);print(x,cs(l).decode('utf8','replace')[:24],[hex(p) for p,_ in adr(l,l+1)])
