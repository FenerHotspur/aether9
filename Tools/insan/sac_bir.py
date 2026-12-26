import numpy as np,cv2
A,B=dict(np.load('sac.npz')),dict(np.load('sac_uzun.npz'));b,u=cv2.imread('sac_b.png',-1),cv2.imread('sac_u.png',-1);H=2048;cv2.imwrite('sac_a.png',np.hstack([b,u]))
A['UV'][:,0]=np.clip(A['UV'][:,0],0,.9995)*.5;B['UV'][:,0]=.5+B['UV'][:,0]*.5;B['kat']=B['kat']*.5+.45;o=len(A['P']);R={k:np.concatenate([A[k],B[k]+(o if k=='T' else 0)]) for k in('P','T','UV','N','TG','kat','s')};np.savez('sac.npz',**R);print('toplam ucgen',len(R['T']))
