# 按 A 直到季賽主畫面；mm.py [最多次數]
import cv2,subprocess,sys,numpy as np
R=cv2.imread('MMref.jpg')
def is_main():
  subprocess.run(['./s.sh','mmx']);i=cv2.imread('mmx.jpg')
  # 左側選單第 2~7 項的圖示固定不變
  a=R[85:270,30:112].astype(int);b=i[85:270,30:112].astype(int)
  return np.abs(a-b).mean()<9 and np.abs(R[10:20,585:630].astype(int)-i[10:20,585:630]).mean()<12
if __name__=='__main__':
  for n in range(int(sys.argv[1]) if len(sys.argv)>1 else 25):
    if is_main():print('主畫面',n);break
    if subprocess.run(['./k.sh','A','w1300']).returncode:break
  else:print('沒到')
