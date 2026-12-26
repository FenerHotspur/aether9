import cv2,numpy as np
C=cv2.imread('C.png').astype(np.float32);LW=cv2.imread('W.png',0)/255.;Bt=cv2.imread('/tmp/disao/A9_03/T_Head_LOD3_BC.png').astype(np.float32);R=2048;sm=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
ust=[(100,985),(118,1010),(150,900),(190,745),(250,652),(312,665),(405,650),(440,580),(482,512),(560,443),(650,398),(780,346),(900,326),(1022,310),(1160,331),(1300,370),(1425,432),(1512,503),(1592,592),(1650,645),(1752,657),(1850,722),(1885,850),(1917,1000),(1945,985)]
bone=np.zeros((R,R),np.uint8);cv2.fillPoly(bone,[np.int32([(0,985)]+ust+[(2047,985),(2047,0),(0,0)])],255);bone=cv2.dilate(bone,np.ones((13,13)))
var=((C.max(2)>30)&(LW>.06)&(bone==0)).astype(np.uint8);var=cv2.erode(var,np.ones((9,9)));var[(np.mgrid[:R,:R][0]<330)&((np.mgrid[:R,:R][1]<110)|(np.mgrid[:R,:R][1]>1940))]=0
ag=sm(var.astype(np.float32),5)*var;ag=np.clip(ag*1.25-.25,0,1)
# boşlukların kaba rengi: piramitle taşan ortalama. Saç, kaş ve göz rengi taşmasın diye yalnız açık cilt
L=cv2.cvtColor(np.clip(C,0,255).astype(np.uint8),cv2.COLOR_BGR2LAB);ct=((var>0)&(L[...,0]>np.where(np.mgrid[:R,:R][0]>1290,85,140))).astype(np.float32);dol=np.zeros_like(C);k_=np.zeros((R,R),np.float32)
for s in(6,16,40,100,240):
    q=max(1,int(s/6));a=cv2.resize(C*ct[...,None],(R//q,R//q),interpolation=cv2.INTER_AREA);b=cv2.resize(ct,(R//q,R//q),interpolation=cv2.INTER_AREA);a=cv2.resize(sm(a,s/q),(R,R));b=cv2.resize(sm(b,s/q),(R,R));w=np.clip(b*6,0,1)*(1-k_);dol+=(a/np.maximum(b,1e-4)[...,None])*w[...,None];k_+=w
dol/=np.maximum(k_,1e-3)[...,None]
Bh=Bt-sm(Bt,22);yag=((Bt[...,0]<95)&(Bt[...,2]>100)&(Bt[...,1]>95)).astype(np.float32);yag=sm(cv2.dilate(yag,np.ones((31,31))),6)     # taban dokudaki zeytin saç boyası
hs=cv2.cvtColor(Bt.astype(np.uint8),cv2.COLOR_BGR2HSV);atlet=((hs[...,1]<70)&(np.mgrid[:R,:R][0]>1650)).astype(np.float32);atlet=sm(cv2.dilate(atlet,np.ones((41,41))),8);yag=np.maximum(yag,np.clip(atlet*1.5,0,1))
taban=dol+Bh*.8*(1-yag)[...,None]
# dudağın içe dönen payı: kendi dudak rengi
dd=np.zeros((R,R),np.uint8);cv2.ellipse(dd,(1022,1196),(172,40),0,0,360,255,-1);dd=sm(dd.astype(np.float32)/255,5);taban=taban*(1-dd)[...,None]+(np.array([122,125,196],np.float32)+Bh*.5)*dd[...,None]
for x_ in(940,1105): m=np.zeros((R,R),np.uint8);cv2.ellipse(m,(x_,1022),(34,24),0,0,360,255,-1);m=sm(m.astype(np.float32)/255,7);taban=taban*(1-m)[...,None]+np.array([22,24,48.])*m[...,None]
# küçük delikler (göz kapağı kıvrımı, dudak kenarı) çevresinden boyanır; büyükler taban ciltten
yuzde=np.zeros((R,R),np.uint8);cv2.rectangle(yuzde,(560,560),(1500,1330),255,-1);dl=((ag<.6)&(yuzde>0)).astype(np.uint8);k2=cv2.inpaint(cv2.resize(np.clip(C,0,255).astype(np.uint8),(1024,1024),interpolation=3),cv2.dilate(cv2.resize(dl,(1024,1024),interpolation=0),np.ones((3,3))),4,cv2.INPAINT_TELEA);k2=cv2.resize(k2,(R,R),interpolation=cv2.INTER_CUBIC).astype(np.float32);yk=sm((yuzde/255.).astype(np.float32),25)[...,None]
taban=taban*(1-yk)+(sm(k2,1.5)+Bh*.4)*yk
for x_ in(940,1105): m=np.zeros((R,R),np.uint8);cv2.ellipse(m,(x_,1022),(40,30),0,0,360,255,-1);m=sm(m.astype(np.float32)/255,8);taban=taban*(1-m)[...,None]+np.array([26,30,62.])*m[...,None]
O=C*ag[...,None]+taban*(1-ag[...,None])
# çene altındaki fotoğraf gölgesi: yarısı alınır (ışığı oyun verir)
y,x=np.mgrid[:R,:R].astype(np.float32);bo=np.clip((y-1230)/120,0,1)*np.clip((1980-y)/100,0,1);lum=sm(O.mean(2),45);hd=np.median(lum[600:1100,500:1500]);O*=1+(np.clip(hd*.97/np.maximum(lum,20),.9,1.6)-1)[...,None]*bo[...,None]*.6
# gözenek: taban cildin ince ayrıntısı, saç, kaş, göz ve dudak hariç
g=(Bt.mean(2)-sm(Bt.mean(2),3.2));kas=np.zeros((R,R),np.uint8)
for r in((590,630,960,840),(1090,630,1440,840),(850,1105,1195,1275)): cv2.rectangle(kas,r[:2],r[2:],255,-1)
kas=sm(kas.astype(np.float32)/255,14);O+=(g*1.15*(1-kas)*(1-yag))[...,None]
# makyaj: mercan ruj ve ince rimel çizgisi (kaynak: 01_dort_yon.jpg)

# çiller: burun sırtı ve yanaklar yoğun, alın ve omuz seyrek; boy, koyuluk ve kenar her birinde ayrı
rg=np.random.default_rng(69);cil=np.zeros((R,R),np.float32)
def serp(n,cx,cy,sx,sy,k):
    for _ in range(n):
        x_,y_=rg.normal(cx,sx),rg.normal(cy,sy)
        if not(420<x_<1640 and 380<y_<1960) or (600<x_<960 and 690<y_<815) or (1085<x_<1450 and 690<y_<815) or (830<x_<1215 and 1085<y_<1290): continue
        r=np.clip(rg.lognormal(.72,.38),1.2,5.2);g_=k*rg.uniform(.35,1.);q=int(r*4+3);X,Y=int(x_),int(y_);yy,xx=np.mgrid[-q:q+1,-q:q+1].astype(np.float32);a_=rg.uniform(0,3.14);u=xx*np.cos(a_)+yy*np.sin(a_);v=(yy*np.cos(a_)-xx*np.sin(a_))*rg.uniform(1.,1.5);d=np.hypot(u,v)+.25*r*np.sin(3*np.arctan2(v,u)+a_);p=g_*np.clip((r-d)/(r*.75)+.5,0,1);c_=cil[Y-q:Y+q+1,X-q:X+q+1];c_[:]=np.maximum(c_,p)
serp(380,1022,905,80,60,.9);serp(620,760,930,130,80,.85);serp(620,1285,930,130,80,.85);serp(90,1022,560,260,90,.5);serp(70,1022,1350,230,50,.4);serp(420,1022,1800,520,110,.6)
cil=.45*sm(cil,1.3)+.55*sm(cil,2.6);O*=1-cil[...,None]*np.array([.36,.25,.12],np.float32)
# pembelik: yanak elması
yg,xg=np.mgrid[:R,:R];al=sm(np.float32(((xg-730)**2/120**2+(yg-940)**2/80**2<1)|((xg-1315)**2/120**2+(yg-940)**2/80**2<1)),55)[...,None];O*=1-al*np.array([.06,.05,-.005],np.float32)
# kırmızı ruj: dudağın kendi çizgileri altından görünür
du=np.zeros((R,R),np.uint8);cv2.fillPoly(du,[np.int32([(836,1192),(880,1156),(930,1128),(985,1112),(1022,1119),(1059,1112),(1114,1128),(1164,1156),(1208,1192),(1165,1232),(1105,1257),(1022,1268),(939,1257),(879,1232)])],255);du=sm(du.astype(np.float32)/255,3.4)[...,None]
gl=O.mean(2);ince=(gl-sm(gl,14))/np.maximum(sm(gl,14),20);ruj=np.array([34,24,158],np.float32)*(1+1.25*np.clip(ince,-.35,.35)[...,None])*(.80+.35*np.clip(sm(gl,14)/130,0,1.2))[...,None];O=O*(1-.90*du)+ruj*.90*du;np.save('du.npy',du[...,0].astype(np.float16))
for x0,x1,s in((655,868,1),(1180,1395,-1)):
    m=np.zeros((R,R),np.uint8);p=[(int(x0+(x1-x0)*t),int(777-15*np.sin(np.pi*(t if s>0 else 1-t))**.8-(0))) for t in np.linspace(0,1,30)];cv2.polylines(m,[np.int32(p)],False,255,7,cv2.LINE_AA);m=sm(m.astype(np.float32)/255,2.2);O=O*(1-.62*m[...,None])+np.array([28,30,40.])*.62*m[...,None]
for x_ in(845,1200):                                                             # ağız köşesindeki fotoğraf gölgesi hafifler
    m=np.zeros((R,R),np.uint8);cv2.ellipse(m,(x_,1186),(52,34),0,0,360,255,-1);m=sm(m.astype(np.float32)/255,14)[...,None];O=O*(1-m*.45)+sm(O,40)*m*.45
# saç kökü bölgesi: kendi koyu sarısı, ince tel
rg=np.random.default_rng(5);tel=cv2.resize(sm(rg.standard_normal((512,2048)).astype(np.float32),.8),(R,R));sac=np.array([62,96,128],np.float32)+tel[...,None]*16;h=sm((cv2.erode(bone,np.ones((9,9)))/255.).astype(np.float32),9)[...,None];O=O*(1-h)+sac*h
O[1650:]=O[1650:];np.save('O.npy',O);cv2.imwrite('T_BC.png',np.clip(O,0,255).astype(np.uint8));cv2.imwrite('o.jpg',cv2.resize(np.clip(O,0,255).astype(np.uint8),(1100,1100),interpolation=3))
