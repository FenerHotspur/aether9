"""Ana ekranın Dünya ve Mars levhaları (sahip, 28 Aralık 2026 06:29: karakter hangi dünyadaysa ana ekranda o görünsün). Ay levhasıyla aynı kadraj: merkez (324,6; 1946), yarıçap 2261 piksel, 3840 x 2160; ışık sağ üstten sıyırır.
Dünya: oyunun kendi yüzey, deniz ve bulut haritaları. Mars: sahibin A9_ORB_Mars_Full_Globe_01 resmi küreye geri giydirilir; ince kabartı üretilmiştir.  python3 Tools/a9_menu_gezegen.py"""
import numpy as np,cv2
K='/home/claude/aether9/Kaynak_Varliklar/';W,H=3840,2160;CX,CY,R=324.6,1946.,2261.;np.seterr(all='ignore');yy,xx=np.mgrid[0:H,0:W].astype('f');x=(xx-CX)/R;y=(CY-yy)/R;r2=x*x+y*y;ic=r2<1;z=np.sqrt(np.clip(1-r2,0,1));r=np.sqrt(r2);N=np.dstack([x,y,z])
L=np.array([.80,.46,-.385]);L/=np.linalg.norm(L);ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1));rg=np.random.default_rng(1969)
def don(lat,lon,roll):      # ekrandaki yön -> cisim ekseni; (lat,lon) noktası ekranda görünen (px,py) yönüne gelir
    la,lo,ro=np.radians([lat,lon,roll]);f=np.array([np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)]);e=np.array([-np.sin(lo),np.cos(lo),0]);u=np.cross(f,e);return np.stack([e*np.cos(ro)+u*np.sin(ro),-e*np.sin(ro)+u*np.cos(ro),f],1)
def bak(px,py,roll=0.):      # ekranda (px,py) yönündeki noktayı önümüze getirir
    f=np.array([px,py,np.sqrt(1-px*px-py*py)]);e=np.cross([0,1.,0],f);e/=np.linalg.norm(e);u=np.cross(f,e);c,s_=np.cos(np.radians(roll)),np.sin(np.radians(roll));return N@np.stack([e*c+u*s_,-e*s_+u*c,f],1)
def gur(n,s0,o,p=.5):
    a=np.zeros((n,n),'f');g=1.
    for k in range(o): m=max(4,int(s0*2**k));q=cv2.resize(rg.normal(0,1,(m,m)).astype('f'),(n,n),interpolation=cv2.INTER_CUBIC);a+=q*g;g*=p
    return a/a.std()
def yildiz(o):
    s=rg.random((H,W));k=(s>.99996)&~(r<1.02);g=np.zeros((H,W),'f');g[k]=rg.uniform(.05,.40,k.sum());g=cv2.GaussianBlur(g,(0,0),.9)*2.2;return o+g[...,None]*np.float32((1.,.96,.9))
def yaz(o,ad): 
    o=np.clip(o,0,None);o=o/(1+o*.22);o=np.clip(o,0,1)**(1/2.2);o=o+rg.normal(0,.004,(H,W,1));cv2.imwrite(K+'AnaMenu/'+ad+'.png',(np.clip(o,0,1)[...,::-1]*255+.5).astype('uint8'));print(ad)
nl=N@L
# ------------------------------------------------ Dünya: Florida ışıkta
B=bak(.50,.52,12.)@don(28.,-81.,0.).T;lat=np.arcsin(np.clip(B[...,2],-1,1));lon=np.arctan2(B[...,1],B[...,0])
def orn(im): h,w=im.shape[:2];return cv2.remap(im,((lon/(2*np.pi)+.5)*w-.5).astype('f'),((.5-lat/np.pi)*h-.5).astype('f'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
yz=(np.clip(orn(cv2.imread(K+'Dunya/T_A9_Dunya_Yuzey.jpg').astype('f')/255),0,1)[...,::-1])**2.2;bu=np.clip(orn(cv2.imread(K+'Dunya/Paket/T_A9_DunyaBulut.png',0).astype('f')/255),0,1)
de=ss(.02,.10,yz[...,2]-np.maximum(yz[...,0],yz[...,1]*.95)) if False else ss(1.35,2.1,yz[...,2]/np.maximum(yz[...,0]+.004,.004))
yz=yz*(1-de[...,None])*1.25+(np.float32((.010,.030,.075))+yz*.35)*de[...,None]
d=ss(-.03,.55,nl)*np.clip(nl+.06,0,1);kiz=np.float32((1.,.93,.82))+(np.float32((1.25,.62,.32))-np.float32((1.,.93,.82)))*np.exp(-((nl-.03)/.07)**2)[...,None]
Hv=L+np.array([0,0,1.]);Hv/=np.linalg.norm(Hv);sp=np.clip(N@Hv,0,1)**60*de*ss(0,.2,nl)*.5
gb=cv2.warpAffine(bu,np.float32([[1,0,-9],[0,1,7]]),(W,H));b=ss(.16,.82,bu)*.95;o=yz*(1-.55*ss(.2,.9,gb))[...,None]*3.1+sp[...,None]*np.float32((1.,.9,.75));o=o*(1-b[...,None])+np.float32((.98,.99,1.02))*b[...,None]*2.3
o=o*(d[...,None]*kiz+.0035);mu=np.clip(z,.02,1);hv=(1-np.exp(-.075/mu));o=o*(1-hv[...,None]*.75)+np.float32((.22,.48,1.05))*hv[...,None]*ss(-.16,.45,nl)[...,None]*1.25
o*=ic[...,None];ha=np.exp(-np.maximum(r-1,0)/.0065)*(r>=1)+np.exp(-np.maximum(r-1,0)/.028)*(r>=1)*.16;yn=(np.dstack([x,y])/np.maximum(r,1e-6)[...,None])@(L[:2]);o+=ha[...,None]*np.float32((.26,.55,1.15))*ss(-.25,.75,yn)[...,None]*1.25
k=np.clip((1-r)*R+.5,0,1)[...,None];yaz(yildiz(o),'T_A9_Menu_Dunya')
# ------------------------------------------------ Mars
g=cv2.imread(K+'Paketler_2412/mars_kutuphane/02_Orbital_Views/A9_ORB_Mars_Full_Globe_01.jpg').astype('f')[...,::-1]/255;gx,gy,gr=672.,378.*1.0,338.
q=(g.sum(2)>.12);ys,xs=np.nonzero(cv2.morphologyEx(q.astype('uint8'),cv2.MORPH_OPEN,np.ones((9,9))));gx,gy,gr=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2,(xs.max()-xs.min())/4+(ys.max()-ys.min())/4;print('küre',gx,gy,gr)
Q=bak(.50,.36,-18.)      # görünen parça resmin ortasına yakın düşer
u=(gx+Q[...,0]*gr*.985).astype('f');v=(gy-Q[...,1]*gr*.985).astype('f');al=cv2.remap(g**2.2,u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);al=np.clip(al,0,1);go=np.clip(Q[...,2],0,1);al/=(.35+.65*go)[...,None]      # resmin kendi kenar kararması geri alınır
al=cv2.GaussianBlur(al,(0,0),2.2);n=4096;t=gur(n,6,9,.62);kr=np.zeros((n,n),'f')
for s_,ad in((60,26),(26,150),(12,900),(6,3600)):
    for _ in range(ad):
        c=rg.uniform(0,n,2);s=s_*rg.uniform(.6,1.5);x0,y0=int(c[0]),int(c[1]);m=int(s*1.7)+2;X0,X1,Y0,Y1=max(0,x0-m),min(n,x0+m),max(0,y0-m),min(n,y0+m);Y_,X_=np.mgrid[Y0:Y1,X0:X1];dd=np.hypot(X_-c[0],Y_-c[1])/s;kr[Y0:Y1,X0:X1]+=(np.where(dd<1,(dd**2-1)*.8,0)+.35*np.exp(-((dd-1.02)/.16)**2))*s*.055*rg.uniform(.4,1.)
h=t*1.5+kr*1.0;U=(1.15*np.arctan2(Q[...,0],Q[...,2])/np.pi+.5)*n;V=(.5-np.arcsin(np.clip(Q[...,1],-1,1))/np.pi*1.15)*n;hh=cv2.remap(h,U.astype('f'),V.astype('f'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT);lu=al@np.float32((.3,.6,.1));hh=hh+cv2.GaussianBlur(lu,(0,0),2.)*26      # Valles ve yanardağlar resimdeki koyuluktan kabarır
dx,dy=cv2.Sobel(hh,cv2.CV_32F,1,0,ksize=3)/8,cv2.Sobel(hh,cv2.CV_32F,0,1,ksize=3)/8;eg=np.clip(z*2.2,0,1);n2=N+np.dstack([-dx,dy,np.zeros_like(dx)])*.34*eg[...,None];n2/=np.linalg.norm(n2,axis=2,keepdims=True);m2=n2@L;d=np.clip(m2+.02,0,1)*ss(-.05,.12,nl)
al*=(1+.10*cv2.remap(t,U.astype('f'),V.astype('f'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT))[...,None];o=np.clip(al,0,1)*np.float32((1.12,.92,.80))*(d[...,None]*4.6+.004);hv=(1-np.exp(-.045/np.clip(z,.02,1)));o=o*(1-hv[...,None]*.6)+np.float32((.75,.46,.27))*hv[...,None]*ss(-.10,.5,nl)[...,None]*.95;o*=ic[...,None]
o+=(np.exp(-np.maximum(r-1,0)/.0040)*(r>=1)+.10*np.exp(-np.maximum(r-1,0)/.02)*(r>=1))[...,None]*np.float32((.80,.55,.38))*ss(-.2,.8,yn)[...,None]*.55;yaz(yildiz(o),'T_A9_Menu_Mars')
