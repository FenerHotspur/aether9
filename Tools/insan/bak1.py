import sys;sys.path.insert(0,'/tmp/cn')
from ciz import *
S=[]
for no in('01','03','05'):
    K=dict(np.load('/tmp/cn/kafa_%s.npz'%no));d='/tmp/%s/A9_%s/'%('disa' if no=='01' else 'disao',no);import os
    f=d+'T_Head_LOD3_BC.png';f=f if os.path.exists(f) else d+'T_Head_LOD5to7_BC.png'
    def goz(s):
        a=cv2.imread(d+'T_EyeSclera%s_BC.png'%s);i=cv2.imread(d+'T_EyeIris%s_BC.png'%s);
        h=a.shape[0];y,x=np.mgrid[0:h,0:h];r=np.hypot(x-h/2,y-h/2)/h;R=.17;k=cv2.remap(i,((x-h/2)/(2*R)+h/2).astype('f'),((y-h/2)/(2*R)+h/2).astype('f'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);w=np.clip((R-r)/.012,0,1)[...,None];o=a*(1-w)+k*w;o*=(1-np.clip((.06-r)/.008,0,1))[...,None];return o.astype(np.uint8)
    D={0:cv2.imread(f),1:cv2.imread(d+'T_Teeth_BC.png'),2:goz('L'),3:goz('R')}
    use=K['mi'];s=np.isin(use,(0,1,2,3));K['T'],K['UV'],K['mi']=K['T'][s],K['UV'][s],K['mi'][s];tp=K['P'][:,2].max();mer=np.array([0,-2.,tp-12.])
    S.append(np.hstack([resim(K,kam(K['P'],y,0,17.,200,230,mer,150.),D,400,520)[0] for y in(-90,-35,0,35,90)]))
cv2.imwrite('/tmp/cn/bak1.jpg',np.vstack(S))
