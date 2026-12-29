import cv2,numpy as np,sys
I=[cv2.resize(cv2.imread(f'c{i}.jpg'),(600,338)) for i in range(6)];cv2.imwrite('m.jpg',np.vstack([np.hstack(I[:3]),np.hstack(I[3:])]))
