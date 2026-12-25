import cv2,numpy as np
a=cv2.resize(cv2.imread('/mnt/user-data/uploads/45af408a-image.jpg'),(1288,724),interpolation=3);r=[cv2.imread('/tmp/pen/r_%s.png'%k) for k in('orta','sag','sol')]
m=cv2.resize(cv2.imread('/tmp/pen/cerceve.png',-1)[...,3],(1288,724))>250
print('cerceve ort fark %',np.abs(a.astype(float)-r[0])[m].mean()/255*100)
cv2.imwrite('/tmp/pen/kar.jpg',cv2.vconcat([cv2.hconcat([a,r[0]]),cv2.hconcat(r[1:])]))
