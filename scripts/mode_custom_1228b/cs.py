# cs.py 秒：每 0.3 秒記錄日期與高潮/日本大賽紀錄的變化
import mem,sea,sys,time,struct
s=sea.S();old=None;t=time.time()
def f(r):return 'T%d/%d/%d S1 %s F %s adv%02x'%(r[0],r[1],r[2],' '.join('%x:%d-%d'%tuple(r[3+3*i:6+3*i]) for i in range(3)),' '.join('%x:%d-%d'%tuple(r[12+3*i:15+3*i]) for i in range(7)),r[0x21])
while time.time()-t<float(sys.argv[1]):
  try:
    d=struct.unpack('<H',mem.rd(s+0x69ff18,2))[0];r=mem.rd(s+0xaf575c,0x80)
  except Exception as e:print('斷線',e);break
  if (d,r)!=old:print('%.1f'%(time.time()-t),'日',d,'|',f(r[:0x2c]),'|',f(r[0x2c:0x58]),'| JS',r[0x58:0x78].hex(' '),flush=True);old=(d,r)
  time.sleep(.3)
