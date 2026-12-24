# Sanayi makineleri: sahibin resimlerinden (Paketler_2412/sanayi) doku atlası. Kurum yazıları ve bayrak alınmaz ya da silinir. python3 Tools/a9_is_doku.py
import cv2,numpy as np,os
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Kaynak_Varliklar/';R=K+'Paketler_2412/sanayi/'
A=cv2.imread(R+'A9_IS_MarsKepce.jpg');B=cv2.imread(R+'A9_IS_AyKazici.jpg');C=cv2.imread(R+'A9_IS_MarsTesis.jpg');G=cv2.imread(R+'A9_IS_Motor.jpg')
T=np.zeros((2048,2048,3),np.uint8);T[:]=(110,118,120);YER={}
def duz(I,p,w,h): return cv2.warpPerspective(I,cv2.getPerspectiveTransform(np.array(p,np.float32),np.array([[0,0],[w,0],[w,h],[0,h]],np.float32)),(w,h),flags=cv2.INTER_CUBIC) if I is not A and I is not C else soguk(cv2.warpPerspective(I,cv2.getPerspectiveTransform(np.array(p,np.float32),np.array([[0,0],[w,0],[w,h],[0,h]],np.float32)),(w,h),flags=cv2.INTER_CUBIC))
def soguk(a): return np.clip(a.astype(np.float32)*(1.42,1.16,1.02)*1.06,0,255).astype(np.uint8)     # resimdeki kızıl gün ışığını geri al: oyunda ışık yeniden gelir
def elips(I,c,a,b,n): u,v=np.meshgrid(np.linspace(-1,1,n),np.linspace(-1,1,n));return cv2.remap(I,(c[0]+a[0]*u+b[0]*v).astype(np.float32),(c[1]+a[1]*u+b[1]*v).astype(np.float32),cv2.INTER_CUBIC)
def ac(a,med,g=.8): f=a.astype(np.float32);m=np.median(f.reshape(-1,3),0).mean();return np.clip(255*(np.clip(f*med/m,0,255)/255)**g,0,255).astype(np.uint8)
def soluk(a,h): f=a.astype(np.float32);g=f.mean(2,keepdims=True);f=g+(f-g)*.35;return np.clip(f*h/np.median(g)*np.array((.95,.98,1.02)),0,255).astype(np.uint8)   # beyaz bez: gün ışığının rengi alınır
L=[]
def koy(ad,a): L.append((ad,a))
koy('KAPI',soluk(duz(A,[(642,510),(700,515),(700,645),(641,637)],256,480),104));koy('KAPI2',duz(A,[(599,508),(634,512),(635,722),(598,712)],160,480));koy('FOLYO',soluk(duz(A,[(978,662),(1150,648),(1150,764),(978,782)],560,400),176));koy('PALET',duz(A,[(940,925),(1084,908),(1090,1070),(940,1106)],400,480));koy('SASI',duz(A,[(612,872),(914,998),(914,1050),(612,918)],640,200))
koy('KOVA',duz(A,[(1885,955),(1975,950),(1955,1050),(1905,1075)],320,320));koy('NERVUR',duz(A,[(2005,935),(2078,945),(2075,1035),(1990,1035)],320,320));koy('KOL',duz(A,[(1602,735),(1735,792),(1716,828),(1590,765)],480,150));koy('RAY',duz(A,[(1632,522),(1692,500),(1795,655),(1735,695)],200,480));koy('DISLI',elips(A,(575,885),(24,2),(0,37),160));koy('GOZ',duz(A,[(822,226),(917,234),(915,266),(821,260)],300,110));koy('LAMBA',duz(A,[(906,438),(971,442),(970,480),(906,476)],160,100))
koy('TKAPAK',elips(B,(657,546),(75.5,-20),(-15.7,96),512));koy('TEKER',elips(B,(907,484),(44.6,-9),(-5.6,69),384));koy('LASTIK',duz(B,[(838,432),(866,424),(866,548),(836,538)],180,480));koy('ISRU',duz(B,[(931,266),(967,261),(967,294),(931,300)],420,220));koy('MLI',duz(B,[(704,296),(757,291),(755,358),(705,361)],320,360));koy('MLI2',duz(B,[(752,228),(800,226),(838,268),(765,255)],180,180));koy('TAMBUR',ac(duz(B,[(1050,232),(1088,228),(1084,338),(1052,332)],360,360),70.));koy('BEYAZ2',duz(B,[(655,276),(800,268),(806,284),(655,292)],420,120));koy('GOZ2',duz(B,[(735,133),(791,132),(791,153),(735,155)],260,110))
koy('SILO',soluk(duz(C,[(1576,470),(1640,470),(1637,690),(1578,690)],320,640),150));koy('CADIR',duz(C,[(1012,884),(1150,872),(1150,1045),(1012,1062)],520,480));koy('CADIR2',duz(C,[(1155,720),(1360,745),(1360,820),(1155,790)],520,220));koy('BANT',duz(C,[(700,722),(970,632),(970,668),(705,760)],640,120));koy('KASA',duz(C,[(1945,908),(2088,925),(2088,1022),(1945,1000)],420,300));koy('HUNI',duz(C,[(362,580),(440,588),(440,622),(365,612)],240,120));koy('PANO',duz(C,[(1845,692),(1960,680),(2000,722),(1880,738)],420,220));koy('METAL',cv2.resize(G[430:880,840:1050],(210,450)))
for q,(ad,a) in enumerate(L):                             # dolap kapağındaki arma izi silinir
    if ad=='KAPI': h,w=a.shape[:2];m=np.zeros((h,w),np.uint8);m[int(h*.30):int(h*.80),int(w*.08):int(w*.50)]=255;L[q]=(ad,cv2.inpaint(a,m,9,cv2.INPAINT_TELEA))
for o in np.arange(1,.5,-.02):                            # raf dizimi: sığana kadar küçült
    x=y=h0=0;YER={}
    for ad,a in sorted(L,key=lambda q:-q[1].shape[0]):
        h,w=int(a.shape[0]*o),int(a.shape[1]*o)
        if x+w>2048: x=0;y+=h0+4;h0=0
        YER[ad]=(x,y,w,h);x+=w+4;h0=max(h0,h)
    if y+h0<1944: break
for ad,a in L: X,Y_,w,h=YER[ad];T[Y_:Y_+h,X:X+w]=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA)
# palet: sekiz renk, 80 piksel (Aydaki beyaz, çelik, koyu, altın, zeytin, siyah, sarı, toz)
rg=np.random.default_rng(5)
for k,c in enumerate(((196,200,200),(142,148,150),(52,54,56),(44,120,178),(82,98,96),(22,23,24),(40,140,190),(70,110,160))):
    n=cv2.GaussianBlur(rg.normal(0,1,(100,256)).astype(np.float32),(0,0),3);T[1948:2048,k*256:(k+1)*256]=np.clip(np.array(c)+n[...,None]/n.std()*5,0,255)
print(o,y+h0);assert y+h0<1944
cv2.imwrite(K+'Mars/Doku/T_MU_Is.png',T);cv2.imwrite('/tmp/is.jpg',cv2.resize(T,(1400,1400),interpolation=cv2.INTER_AREA));open(os.path.dirname(os.path.abspath(__file__))+'/a9_is_yer.py','w').write('YER='+repr(YER)+'\n')
# Resimdeki yazının önünden payandalar geçiyor: gövde yan paneli temiz boyanır, yazı yeniden yazılır, aşınma eklenir.
def _isru():
    import cv2,numpy as np
    from PIL import Image,ImageDraw,ImageFont
    f=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Kaynak_Varliklar/Mars/Doku/T_MU_Is.png';a=cv2.imread(f,-1);x,y,w,h=YER['ISRU'];r=np.random.default_rng(3)
    p=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(0,0),26);p=np.array((196,202,204),np.float32)*(1+.05*(p/p.std())[...,None]-.10*(np.linspace(0,1,h)[:,None,None]**3))+cv2.GaussianBlur(r.normal(0,1,(h,w,1)).astype(np.float32),(0,0),1.2)[...,None]*9
    im=Image.fromarray(np.clip(p,0,255).astype(np.uint8));d=ImageDraw.Draw(im);F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',92);d.text((w*.5,h*.50),'ISRU-1',font=F,fill=(38,36,34),anchor='mm')
    q=np.asarray(im).astype(np.float32);k=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(0,0),2.2);k/=k.std();m=np.clip((k-1.5)*2,0,1)[...,None];q=q*(1-m)+m*(150,152,155)
    for yy in(8,h-9): cv2.line(q,(6,yy),(w-7,yy),(110,112,114),2)
    for xx in(16,w-17):
        for yy in(20,h-21): cv2.circle(q,(xx,yy),5,(96,98,100),-1,cv2.LINE_AA)
    a[y:y+h,x:x+w,:3]=np.clip(q,0,255);cv2.imwrite(f,a);cv2.imwrite('/tmp/isru.jpg',a[y:y+h,x:x+w,:3])
_isru()
