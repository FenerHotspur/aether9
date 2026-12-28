# Earl'ün toprak yolu ve avlusunun aşınması: T_FL3_Zemin_Garaj.png -> T_FL3_Zemin_Ciftlik.png (yeni dosya; yükseklik değişmez).   python3 Tools/a9_cv_zemin.py
# Aşınma yürüyüşten hesaplanır: kapı, basamak, tulumba, kümes, kulübe, bostan ve bisikletin yolu arasındaki günlük gidişler çimi toprağa çevirir.
import cv2,numpy as np,json,math
K='/home/claude/aether9/Kaynak_Varliklar/Florida/';A=cv2.imread(K+'T_FL3_Zemin_Garaj.png',-1);s=4096/3025;J=json.load(open(K+'Ciftlik/avlu.json'))
W=lambda x,y:((-560.-x+1150)*s,(-800.+y+1700)*s)      # çiftlik ekseni -> dünya -> doku
sub=8;x0,y0=int(W(24,0)[0]),int(W(0,-135)[1]);x1,y1=int(W(-26,0)[0]),int(W(0,24)[1]);w,h=(x1-x0),(y1-y0);m=np.zeros((h*sub,w*sub),'f')
def yol(P,en,guc):
    q=np.zeros_like(m);cv2.polylines(q,[np.int32([((a-x0)*sub,(b-y0)*sub) for a,b in (W(*p) for p in P)])],False,1.,max(1,int(en*s*sub)),cv2.LINE_AA);np.maximum(m,cv2.GaussianBlur(q,(0,0),en*s*sub*.35)*guc,out=m)
cv=lambda P,n=24:[tuple((1-t)**2*np.array(P[0])+2*t*(1-t)*np.array(P[1])+t*t*np.array(P[2])) for t in np.linspace(0,1,n)]
yol([(3,-133),(3,-60),(3,-20)],3.0,.95);yol(cv([(3,-20),(3.4,-10),(9.5,-6)])+cv([(9.5,-6),(14,-4),(15,1.5)]),3.2,.90)      # araba yolu kulübeye kıvrılır
yol([(3,-14),(0,-8.4)],1.1,.8);pm=J['tulumba'];yol([(1.4,6.2),(pm[0],pm[1]-.9)],.8,.8);yol([(1.4,6.2),(-4,6.4),(-9,2.5)],.7,.7);yol([(1.4,6.2),(8,5.5),(14.4,2.)],.7,.65);yol(cv([(-4,6.4),(-8,-2),(-9.4,-8)]),.7,.65);yol([(pm[0],pm[1]),(8.6,12)],.6,.45);yol([(1.4,5.2),(2.5,7.8)],1.6,.8)
def leke(x,y,r,g): q=np.zeros_like(m);a,b=W(x,y);cv2.circle(q,(int((a-x0)*sub),int((b-y0)*sub)),int(r*s*sub),1.,-1);np.maximum(m,cv2.GaussianBlur(q,(0,0),r*s*sub*.35)*g,out=m)
k=J['kumes'];leke((k[0]+k[1])/2,(k[2]+k[3])/2,2.6,.95);leke(pm[0],pm[1]-.6,1.0,.9);leke(15,1.0,2.2,.8);leke(0,-8.,1.2,.7)
g=np.random.default_rng(1969);n=cv2.GaussianBlur(g.normal(0,1,m.shape).astype('f'),(0,0),6);m*=np.clip(1+.22*n/n.std(),.4,1.1);m=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA);b=A[y0:y1,x0:x1].astype('f')
b[...,2]=np.maximum(b[...,2]*(1-m),m*235);b[...,1]*=(1-m);b[...,0]*=(1-m)      # R: kum ve toprak
yy,xx=np.mgrid[0:h,0:w];X=-560-((xx+x0)/s-1150);Y=(yy+y0)/s-1700+800;av=((X>-22)&(X<21)&(Y>-19)&(Y<18)).astype('f');av=cv2.GaussianBlur(av,(0,0),2.5);b[...,1]*=1-av;b[...,0]*=1-av
A[y0:y1,x0:x1,:3]=np.clip(b[...,:3],0,255);cv2.imwrite(K+'T_FL3_Zemin_Ciftlik.png',A);cv2.imwrite('/tmp/cz.png',cv2.resize(A[y0-20:y1+20,x0-20:x1+20,:3],None,fx=5,fy=5));print('yazildi',m.max())
