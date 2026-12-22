# okyanus dokularinin dikissiz turevleri (kaynaklar DEGISMEZ)
import cv2,numpy as np
K='/home/claude/aether9/Kaynak_Varliklar/EarthReturn/Dokular/'
def kos(a):  # kenarlari karsi kenarla karistir
    for ax in(0,1):
        n=a.shape[ax];b=n//5;w=(np.linspace(0,1,b)**1)[:,None,None];w=w*w*(3-2*w)
        x=np.moveaxis(a,ax,0);bas=x[:b].copy();son=x[-b:].copy();x=x[:-b].copy();x[:b]=bas*w+son*(1-w);a=np.moveaxis(x,0,ax)
    return cv2.resize(a.astype(np.float32),(1024,1024),interpolation=cv2.INTER_AREA)
def duz(a,s=90):
    g=a.mean(2);return a*(g.mean()/np.maximum(cv2.GaussianBlur(g,(0,0),s),1))[...,None]
for n in('Albedo.jpg','Height.png','Roughness.png','Normal.png'):
    a=cv2.imread(K+'A9_REENTRY_OceanSurface_'+n).astype(np.float32)
    if 'Normal' in n:
        v=a/127.5-1;v-=np.array([0,v[...,1].mean(),v[...,2].mean()],np.float32);v=kos(v);v/=np.linalg.norm(v,axis=2,keepdims=True);o=(v+1)*127.5
    else: o=kos(duz(a))
    cv2.imwrite(K+'T_ER_OceanSurface_Dikissiz_'+n.replace('.jpg','.png'),np.clip(o,0,255).astype(np.uint8))
