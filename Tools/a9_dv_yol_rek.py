"""Road surface and paint from the owner's road pictures: ground plane rectified from the vanishing point and the two edge lines.
Writes Kaynak_Varliklar/Paket/Dis/yol_foto.npz for a9_dv_yol.py.  python3 -I Tools/a9_dv_yol_rek.py"""
import cv2,numpy as np
D='/home/claude/aether9/Kaynak_Varliklar/Paketler_2412/yollar/asil/'
def rek(n,vp,L,R,y0,y1,f,W=7.3,px=130):
    # L,R: x of the two white edge lines on row y0 ; straight road, flat ground
    I=cv2.imread(D+n);k=I.shape[1]/2576;vp=[z*k for z in vp];L,R,y0,y1,f=L*k,R*k,y0*k,y1*k,f*k;h=(y0-vp[1])*W/(R-L);cx=(L+R)/2
    d0,d1=f*h/(I.shape[0]-1-vp[1]),f*h/(y1-vp[1]);H=int((d1-d0)*px);w=int(W*px);v,u=np.mgrid[:H,:w].astype('f');d=d1-(v+.5)/px;s=f*h/d;y=vp[1]+s
    X=(u+.5)/px-W/2;xc=vp[0]+(cx-vp[0])*(s/(y0-vp[1]));x=xc+X*s/h
    print(n,I.shape,'h %.2f d %.1f-%.1f'%(h,d0,d1));return cv2.remap(I,x,y,cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
if __name__=='__main__':
    def ort(t,ho=(108,114,119)):                                     # even light over the strip, common grey
        t=t.astype('f');lo=cv2.GaussianBlur(t.mean(2),(0,0),150,borderType=cv2.BORDER_REFLECT);t=t/lo[...,None]*lo.mean();return t*(np.float32(ho)/t.mean((0,1)))
    def sil(t,x0,x1,dx):                                             # paint away: neighbouring asphalt slid over it
        m=np.zeros(t.shape[:2],'f');m[:,x0:x1]=1;m=cv2.GaussianBlur(cv2.dilate(m,np.ones((1,9))),(0,0),2.5)[...,None];return t*(1-m)+np.roll(t,dx,1)*m
    def dik(t,k=70):                                                 # last k rows melt into the first k: repeats along the road
        w=np.linspace(0,1,k)[:,None,None];a=t[k:].copy();a[-k:]=a[-k:]*(1-w)+t[:k]*w;return a
    a=rek('01_1km_yellow_centerline_1969_1972.jpg',(1288,460),0,2576,1212,880,2000);b=rek('03_3km_solid_yellow_line_1971_1973.jpg',(1290,620),0,2576,1310,960,2000)
    a=a[:640];b=b[-757:-60];u=b[:,440:486].astype(int);k=np.where((u[...,2]-u[...,0]>50).mean(0)>.72)[0];sari=b[:,440+k[0]:441+k[-1]].copy()
    A=sil(sil(a.astype('f'),455,512,62),0,1,0)[:,14:936];B=b[:,16:440].astype('f');B=np.hstack([B,B[:,::-1]])
    P=cv2.imread(D+'../../asinma/asil/01_damaged_asphalt_and_broken_curbs.jpg');P=cv2.resize(P,(2576,1449),interpolation=cv2.INTER_CUBIC)      # pothole: horizon y 188, eye 1.1 m
    v,u=np.mgrid[:1001,:780].astype('f');d=5.6-(v+.5)/260;X=-2.4+(u+.5)/260;c=cv2.remap(P,1288+X*2000/d,188+1.1*2000/d,cv2.INTER_LINEAR)
    cukur=c[60:640,20:520].astype('f');k=np.concatenate([cukur[:60].reshape(-1,3),cukur[-60:].reshape(-1,3)]).mean(0);cukur=np.clip(cukur*(np.float32((104,110,115))/k),0,255).astype('u1')
    np.savez_compressed('/home/claude/aether9/Kaynak_Varliklar/Paket/Dis/yol_foto.npz',A=np.clip(dik(ort(A)),0,255).astype('u1'),B=np.clip(dik(ort(B)),0,255).astype('u1'),sari=sari,cukur=cukur)
    cv2.imwrite('/tmp/r.jpg',np.vstack([cv2.resize(np.vstack([z,z]),(700,900)) for z in(ort(A),)]+[cv2.resize(np.vstack([dik(ort(B)),dik(ort(B))]),(700,900))]))
