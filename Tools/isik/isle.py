# gi çıktısını işler: yön hücrelerini yumuşat, katı içindeki sondaları komşudan doldur, yarım duyarlıkla yaz
import numpy as np,sys
GX,GY,GZ=18,18,14;OC=12;P=GX*GY*GZ;b=np.fromfile('/tmp/gi/out.bin',np.float32,P*OC*OC*8).reshape(2,GZ,GY,GX,OC,OC,4);ok=np.fromfile('/tmp/gi/out.bin',np.uint8)[-P:].reshape(GZ,GY,GX).astype(bool)
c=(np.arange(OC)+.5)/OC*2-1;v,u=np.meshgrid(c,c,indexing='ij');z=1-abs(u)-abs(v);x=np.where(z<0,(1-abs(v))*np.sign(u),u);y=np.where(z<0,(1-abs(u))*np.sign(v),v);L=np.sqrt(x*x+y*y+z*z);D=np.stack([x,y,z],-1)/L[...,None];Om=(2/OC)**2/L**3
print('kati aci toplami',Om.sum()/4/np.pi)
b/=Om[None,None,None,None,:,:,None]   # birim aydınlıktaki güneşe yanıt
W=np.exp((D.reshape(-1,3)@D.reshape(-1,3).T-1)/.018);W/=W.sum(1,keepdims=True);b=np.einsum('ab,sijkbc->sijkac',W,b.reshape(2,GZ,GY,GX,-1,4))
for _ in range(6):   # doldur
    s=np.zeros_like(b);n=np.zeros((GZ,GY,GX))
    for d in((0,0,1),(0,0,-1),(0,1,0),(0,-1,0),(1,0,0),(-1,0,0)):
        q=np.roll(ok,d,(0,1,2)).copy();r=np.roll(b,d,(1,2,3))
        for a in range(3):
            if d[a]: i=[slice(None)]*3;i[a]=0 if d[a]>0 else -1;q[tuple(i)]=False
        s+=r*q[None,...,None,None];n+=q
    f=~ok&(n>0);b[:,f]=(s/np.maximum(n,1)[None,...,None,None])[:,f];ok=ok|f
print('dolu',ok.mean(),'en buyuk',abs(b).max(),'ort',b[...,0].mean((1,2,3,4)))
np.save('/tmp/gi/b.npy',b.astype(np.float32));np.save('/tmp/gi/D.npy',D);np.save('/tmp/gi/Om.npy',Om)
open('/home/claude/aether9/Content/Data/A9_KokpitIsik.bin','wb').write(b'A9GI'+np.array([GX,GY,GZ,OC],np.int32).tobytes()+np.array([-74,-104,376,138,104,556],np.float32).tobytes()+np.clip(b,-60000,60000).astype(np.float16).tobytes())
