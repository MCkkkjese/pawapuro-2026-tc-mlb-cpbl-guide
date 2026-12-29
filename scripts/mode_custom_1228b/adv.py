# adv.py 秒 標籤：每秒截圖並按 A 推進；存 標籤_XXX.jpg（480 寬）
import subprocess,sys,time
T=float(sys.argv[1]);n=sys.argv[2];key=(sys.argv[3] if len(sys.argv)>3 else 'A');t=time.time();i=0
while time.time()-t<T:
  subprocess.run(['./s.sh',f'{n}_{i:03d}','480'],stdout=subprocess.DEVNULL)
  if i%2==0 and key!='-':subprocess.run(['./k.sh',key,'w100'],stdout=subprocess.DEVNULL)
  i+=1
print(i)
