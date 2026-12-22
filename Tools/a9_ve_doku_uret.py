# Vizor dokulari: kabin yansimasi (oyunun kendi paketli kokpit karesinden) ve cizik / leke / bugu maskesi (islemsel).
# python3 Tools/a9_ve_doku_uret.py <kokpit.png> Kaynak_Varliklar/VisualEvolution/Dokular
import sys,numpy as np,cv2
g=cv2.imread(sys.argv[1]);O=sys.argv[2];g=cv2.resize(g,(1024,1024),interpolation=cv2.INTER_AREA)
cv2.imwrite(O+'/T_VE_KabinYansima.png',cv2.GaussianBlur(g,(0,0),2))
n=1024;r=np.random.default_rng(9)
c=np.zeros((n*2,n*2),np.uint8)
for i in range(420):
    x,y=r.uniform(0,n*2,2);a=r.normal(.35,.9);l=r.exponential(90)+12;k=r.uniform(-.004,.004)
    t=np.linspace(0,l,14);p=np.stack([x+np.cos(a+k*t)*t,y+np.sin(a+k*t)*t],1).astype(np.int32);m=np.zeros_like(c) if 0 else c
    cv2.polylines(m,[p],False,int(r.uniform(40,210)),1,cv2.LINE_AA)
for i in range(260): x,y=r.integers(0,n*2,2);cv2.circle(c,(int(x),int(y)),1,int(r.uniform(60,220)),-1,cv2.LINE_AA)
c=cv2.resize(c,(n,n),interpolation=cv2.INTER_AREA)
def gur(s): f=cv2.resize(r.random((s,s)).astype(np.float32),(n,n),interpolation=cv2.INTER_CUBIC);return f
l=gur(5)*.5+gur(11)*.3+gur(37)*.2;l=np.clip((l-.45)*3,0,1);s=cv2.GaussianBlur(gur(190),(0,0),1.2);l=l*(.7+.3*s)
b=np.clip(gur(4)*.45+gur(9)*.35+gur(23)*.2,0,1)
cv2.imwrite(O+'/T_VE_VizorMaske.png',np.dstack([b*255,l*255,c]).astype(np.uint8))
