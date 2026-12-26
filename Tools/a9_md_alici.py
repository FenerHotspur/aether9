# Çalışan radyo ve televizyon (sahibin 26 Aralık medya paketi 07-08; ön yüz onun resminden düzeltilir, kadran ve yazılar yeniden çizilir)
# -> Paket/Medya/SM_MD_{Radyo,Ibre,Dugme,Tv,Ekran}.fbx + T_MD_Kasa.png (alfa: <45 kendi ışığı, sonrası pürüz) + T_MD_Kare.png (televizyon resimleri, 2x2).  python3 Tools/a9_md_alici.py
# Eksen: önü +X, altı z=0, cm'ye yazılırken 100 ile çarpılır. Yerler A9MediaSet.cpp Place ile aynı; Unreal y'yi çevirir.
R_='/home/claude/aether9/';k_=open(R_+'Tools/a9_sl_alet.py',encoding='utf-8').read();exec(k_[:k_.index("ciz=lambda h,w")]);exec(k_[k_.index("Ftn=lambda"):k_.index("# --- fener")].replace("'SL_Alet'","MAL").replace("K+'isikli/'","K"))
K=R_+'Kaynak_Varliklar/Paket/Medya/';AS=R_+'Kaynak_Varliklar/Paketler_2612/medya/asil/';S_=2048;A=np.zeros((S_,S_,4),'uint8');A[:]=(60,60,60,150);Y={};MAL='MD_Kasa'
def duz(f,k,w,h): a=cv2.imread(AS+f);s=a.shape[1]/2576;return cv2.warpPerspective(a,cv2.getPerspectiveTransform(np.float32(k)*s,np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_AREA)
def firca(im,x0,y0,x1,y1):                                                  # bölgeyi fırçalı metalle kapatır: kenar renginden yumuşak geçiş, yatay çizgi
    h,w=y1-y0,x1-x0;p=im[y0:y1,x0:x1].astype('f');L=cv2.GaussianBlur(p[:,:8].mean(1,keepdims=True),(1,0),sigmaX=.1,sigmaY=40).reshape(h,1,3);Q=cv2.GaussianBlur(p[:,-14:].mean(1,keepdims=True),(1,0),sigmaX=.1,sigmaY=40).reshape(h,1,3);t=np.linspace(0,1,w)[None,:,None];g=cv2.GaussianBlur(L*(1-t)+Q*t,(0,0),9);g=g+cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=40,sigmaY=.6)[...,None]*28
    m=np.zeros((h,w),'f');m[8:-8,8:-8]=1;m=cv2.GaussianBlur(m,(0,0),4)[...,None];im[y0:y1,x0:x1]=(p*(1-m)+g*m).clip(0,255)
def yazi(im,L):
    p=Image.fromarray(im[:,:,::-1]);d=ImageDraw.Draw(p)
    for x,y,s,z,c in L: d.text((x,y),s,font=Ftn(z),fill=c,anchor='mm')
    im[:]=np.asarray(p)[:,:,::-1]
# ---- radyo ön yüzü, 1400x840
r=duz('08_radyo.jpg',[(664,477),(1738,588),(1734,1267),(680,1105)],1400,840);KR=(40,36,30)
firca(r,794,316,1356,812)
yazi(r,[(964,346,'VOLUME',21,KR),(1233,346,'TUNING',21,KR),(964,612,'BAND',21,KR),(905,700,'AM',19,KR),(1024,700,'SW',19,KR),(1233,612,'TONE',21,KR),(843,655,'ON',18,KR),(872,560,'MIN',16,KR),(1056,560,'MAX',16,KR)])
for cx in(964,):
    for i in range(11): a=math.radians(225-27*i);cv2.line(r,(int(cx+92*math.cos(a)),int(462-92*math.sin(a))),(int(cx+104*math.cos(a)),int(462-104*math.sin(a))),KR[::-1],3,cv2.LINE_AA)
x0,y0,x1,y1=62,54,1342,246;yy,xx=np.mgrid[y0:y1,x0:x1].astype('f');g=np.float32((150,204,232))*(.80+.22*np.exp(-((xx-420)/260)**2-((yy-60)/60)**2)[...,None]+.20*np.exp(-((xx-900)/260)**2-((yy-60)/60)**2)[...,None]);e=np.minimum(np.minimum(xx-x0,x1-xx)/26,np.minimum(yy-y0,y1-yy)/18).clip(0,1)[...,None];r[y0:y1,x0:x1]=(g*(.45+.55*e)).clip(0,255)
p=Image.fromarray(r[:,:,::-1]);d=ImageDraw.Draw(p);SX=lambda t:250+790*t;AMx=lambda f:SX((f-540)/1060);SWx=lambda f:SX((f-5.8)/12.4)
d.line([235,118,1055,118],fill=KR,width=2);d.line([235,186,1055,186],fill=KR,width=2);d.text((148,100),'AM  kHz',font=Ftn(24),fill=KR,anchor='mm');d.text((148,168),'SW  MHz',font=Ftn(24),fill=KR,anchor='mm')
for f in range(550,1601,50): d.line([AMx(f),104 if f%100 else 98,AMx(f),118],fill=KR,width=2)
for f in range(600,1601,200): d.text((AMx(f),82),str(f),font=Ftn(24),fill=KR,anchor='mm')
for i in range(12,37): f=i/2;(d.line([SWx(f),172 if i%2 else 166,SWx(f),186],fill=KR,width=2),d.text((SWx(f),152),str(i//2),font=Ftn(22),fill=KR,anchor='mm') if i%4==0 else None)
IST=[l.strip().split('|') for l in open(R_+'Content/Data/Media/yayin.txt',encoding='utf-8') if l[0]=='@']
for id_,t,b,f,ad in IST:                                                     # kadranda şehir adları, dönemin radyolarındaki gibi
    if t=='R': x=(AMx if b=='0' else SWx)(float(f));y=(134,206)[int(b)];d.text((x,y),{'WASHINGTON':'WASHINGT.'}.get(ad,ad),font=Ftn(15),fill=(150,40,24),anchor='mm');d.polygon([(x-4,y-8-3),(x+4,y-11),(x,y-16)],fill=(150,40,24))
d.rectangle([1122,84,1322,206],fill=(250,226,176),outline=(120,84,50),width=3);d.arc([1144,118,1324,298],228,312,fill=KR,width=3);[d.line([1234+90*math.sin(math.radians(a)),208-90*math.cos(math.radians(a)),1234+100*math.sin(math.radians(a)),208-100*math.cos(math.radians(a))],fill=(180,40,24) if a>15 else KR,width=3) for a in range(-42,43,12)];d.text((1234,176),'S',font=Ftn(22),fill=KR,anchor='mm');r=np.asarray(p)[:,:,::-1].copy()
al=np.full((840,1400),105,'uint8');al[330:800,55:785]=235;al[y0:y1,x0:x1]=20;A[0:840,0:1400,:3]=r;A[0:840,0:1400,3]=al;Y['radyo']=(0,0,1400,840)
# ---- televizyon ön yüzü
t=duz('07_televizyon.jpg',[(692,507),(1716,575),(1706,1338),(706,1207)],1120,800)
def boya(im,x0_,y0_,x1_,y1_,c): im[y0_:y1_,x0_:x1_]=c
for (a,b,c,e) in((1015,72,1053,100),(1014,238,1052,262)): boya(t,a,b,c,e,(26,27,28))
s0=t[440:462,890:1060].copy();t[418:440,890:1060]=s0[::-1]*.5+t[440:462,890:1060]*.5
yazi(t,[(1036,84,'VHF',15,(210,206,196)),(1033,250,'UHF',15,(210,206,196)),(916,430,'POWER',13,(206,190,160)),(1024,430,'VOLUME',13,(206,190,160))])
al=np.full((800,1120),150,'uint8');al[62:740,54:856]=95;A[844:1644,0:1120,:3]=t;A[844:1644,0:1120,3]=al;Y['tv']=(0,844,1120,800)
w1=duz('08_radyo.jpg',[(930,372),(1880,452),(1640,548),(700,455)],640,300);w2=duz('07_televizyon.jpg',[(716,502),(905,459),(1240,478),(1075,526)],300,640);w2=cv2.rotate(w2,cv2.ROTATE_90_CLOCKWISE)
A[0:300,1404:2044,:3]=w1;A[0:300,1404:2044,3]=120;Y['ceviz']=(1404,0,640,300);A[304:604,1404:2044,:3]=w2[:300];A[304:604,1404:2044,3]=140;Y['cevizt']=(1404,304,640,300)
F2=lambda h,w:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=26,sigmaY=.7)*.55
koy('krom',(188,190,190),1404,608,300,150,62,0,.05,F2);koy('siyah',(28,28,29),1708,608,300,150,150);koy('kirm',(226,44,26),1404,762,120,60,30,0,0);A[762:822,1404:1524,3]=20;koy('beyazc',(230,224,206),1528,762,120,60,120)
yu=np.zeros((300,300,3),'f');q2=np.mgrid[:300,:300]-149.5;ra=np.hypot(*q2);an=np.arctan2(q2[0],q2[1]);yu[:]=(168+26*np.cos(2*an+.6)+9*np.sin(ra*2.1)+5*rg.normal(0,1,(300,300)))[...,None];yu[ra>146]=90;yu[8:52,145:155]=(30,30,30);A[830:1130,1404:1704,:3]=yu.clip(0,255);A[830:1130,1404:1704,3]=70;Y['yuzk']=(1404,830,300,300)
cv2.imwrite(K+'T_MD_Kasa.png',A);bol=lambda ad,a,b,k=2:(lambda x,y,w,h:((x+k+min(max(a,0),1)*(w-2*k))/S_,(y+k+min(max(b,0),1)*(h-2*k))/S_))(*Y[ad])
def on(ad,x,w,z0,h): q([(x,-w/2,z0),(x,w/2,z0),(x,w/2,z0+h),(x,-w/2,z0+h)],[bol(ad,*t_) for t_ in((0,1),(1,1),(1,0),(0,0))])
# ---- gövdeler
W,H,Dp=.28,.168,.15
for c,s in(((0,0,.006),(Dp+.004,W+.024,.012)),((0,0,H+.018),(Dp+.004,W+.024,.012)),((0,-W/2-.006,H/2+.012),(Dp+.004,.012,H)),((0,W/2+.006,H/2+.012),(Dp+.004,.012,H))): ku(c,s,'ceviz')
ku((-.004,0,H/2+.012),(Dp-.010,W,H),'siyah');on('radyo',Dp/2-.0005,W,.012,H)
def yer_(px,py): return((px/1400-.5)*W,.012+(840-py)/840*H)
def dugme(px,py,r0,l,yon=0): y,z=yer_(px,py);tor((Dp/2-.001,y,z),(1,0,0),[(0,r0*1.06),(.003,r0),(l,r0*.97)],'krom',28,False);disk(Dp/2-.001+l,y,z,r0*.97,yon)
def disk(x,y,z,r0,yon=0): n=28;P=[(x,y+r0*math.sin(2*math.pi*i/n),z+r0*math.cos(2*math.pi*i/n)) for i in range(n)];U_=[bol('yuzk',.5+.49*math.sin(2*math.pi*i/n-yon),.5-.49*math.cos(2*math.pi*i/n-yon)) for i in range(n)];q(P[::-1],U_[::-1])
dugme(964,708,.0095,.012,-.9);dugme(1233,708,.0095,.012,.3);y,z=yer_(843,708);tor((Dp/2-.001,y,z),(1,0,0),[(0,.005),(.004,.005)],'krom',12);boru([(Dp/2,y,z),(Dp/2+.012,y,z+.005)],.002,'krom',8)
tor((-.03,.118,H+.024),(0,0,1),[(0,.008),(.004,.007),(.012,.004)],'krom',14);boru([(-.03,.118,H+.034),(-.036,.02,H+.066)],.0034,'krom',8);boru([(-.036,.02,H+.066),(-.041,-.075,H+.097)],.0022,'krom',8);tor((-.041,-.075,H+.097),(-.05,-.95,.31),[(0,.0034),(.008,.0034)],'krom',10)
[tor((sx*.05,sy*.12,-.004),(0,0,1),[(0,.007),(.004,.007)],'siyah',10) for sx in(1,-1) for sy in(1,-1)];yaz('SM_MD_Radyo')
ku((0,0,0),(.0012,.0016,.036),'kirm');yaz('SM_MD_Ibre')
tor((0,0,0),(1,0,0),[(0,.0170),(.003,.0160),(.020,.0155)],'krom',32,False)
for i in range(32): a=2*math.pi*i/32;ku((.011,.0160*math.sin(a),.0160*math.cos(a)),(.017,.0009,.0012),'krom')
disk(.020,0,0,.0155);yaz('SM_MD_Dugme')
W,H,Dp=.56,.40,.36;x=Dp/2
for c,s in(((0,0,.012),(Dp,W,.024)),((0,0,H-.012),(Dp,W,.024)),((0,-W/2+.010,H/2),(Dp,.020,H-.048)),((0,W/2-.010,H/2),(Dp,.020,H-.048))): ku(c,s,'cevizt')
on('tv',x+.0005,W,0,H);ku((-x-.03,0,H/2),(.06,W*.72,H*.74),'siyah');[ku((sx*.12,0,-.010),(.03,W*.8,.02),'cevizt') for sx in(1,-1)]
for px,py,a in((976,157,-.7),(976,318,.8)): y,z=(px/1120-.5)*W,(800-py)/800*H;tor((x,y,z),(1,0,0),[(0,.024),(.008,.022),(.010,.018)],'siyah',28);ku((x+.014,y,z),(.010,.007,.040),'krom',np.array(((1,0,0),(0,math.cos(a),-math.sin(a)),(0,math.sin(a),math.cos(a)))))
for px in(916,1024): y,z=(px/1120-.5)*W,(800-468)/800*H;tor((x,y,z),(1,0,0),[(0,.010),(.016,.009)],'krom',18)
tor((-.02,.02,H),(0,0,1),[(0,.034),(.004,.032),(.014,.026),(.024,.012),(.026,.002)],'krom',24,False);[boru([(-.02,.02+s*.012,H+.018),(-.03,.02+s*.16,H+.20)],.0032,'krom',8) or boru([(-.03,.02+s*.16,H+.20),(-.036,.02+s*.25,H+.31)],.002,'krom',8) for s in(1,-1)];yaz('SM_MD_Tv')
MAL='MD_Ekran';S1=1.;bol=lambda ad,a,b,k=0:(a,b);w,h=.353,.296;n,m=18,14
def ek(u,v): a,b=2*u-1,2*v-1;ka=1-.045*b*b;kb=1-.050*a*a;return(.009*(1-(a*a+b*b)*.5),a*w/2*ka,-b*h/2*kb)
for i in range(n):
    for j in range(m): c=[(i/n,(j+1)/m),((i+1)/n,(j+1)/m),((i+1)/n,j/m),(i/n,j/m)];q([ek(*t_) for t_ in c],c)
yaz('SM_MD_Ekran')
# ---- televizyon resimleri: hepsi bizim; gerçek yayın görüntüsü değildir
def gri(f): a=cv2.imread(f,0);h_,w_=a.shape;s=min(w_/4,h_/3);return cv2.resize(a[int(h_/2-1.5*s):int(h_/2+1.5*s),int(w_/2-2*s):int(w_/2+2*s)],(512,384),interpolation=cv2.INTER_AREA)
im=Image.new('L',(512,384),96);d=ImageDraw.Draw(im);[d.line([0,yy_,512,yy_],fill=210,width=2) for yy_ in range(0,384,32)];[d.line([xx_,0,xx_,384],fill=210,width=2) for xx_ in range(0,512,32)];d.ellipse([76,12,436,372],fill=128,outline=235,width=4);[d.rectangle([96+i*40,150,136+i*40,232],fill=int(20+i*29)) for i in range(8)];[d.line([256+i,60,256+i*2.2,146],fill=20 if i%4 else 235,width=2) for i in range(-30,31,2)];d.rectangle([176,250,336,300],fill=20);d.text((256,275),'CAPE TV',font=Ftn(30),fill=235,anchor='mm');d.text((256,326),'RECONSTRUCTION',font=Ftn(17),fill=20,anchor='mm');T0=np.asarray(im)
P1=gri(R_+'website/assets/media/launch-pad-l.webp');ay=next(f for f in(R_+'Kaynak_Varliklar/Ay/T_A9_Ay_Albedo.png',AS+'none') if 1);T2=np.zeros((384,512),'uint8')
yy,xx=np.mgrid[:384,:512].astype('f');X=(xx-256)/150;Z=(yy-192)/150;rr=np.sqrt(np.maximum(0,1-X*X-Z*Z));ay=cv2.resize(cv2.imread(R_+'Kaynak_Varliklar/09_Yorunge/T_A9_Ay_Albedo.jpg',0),(2048,1024),interpolation=cv2.INTER_AREA);lo=np.arctan2(X,np.maximum(rr,1e-3));la=np.arcsin(np.clip(-Z,-1,1));no=cv2.remap(ay,((lo/(2*np.pi)+.5)*2047).astype('f'),((.5-la/np.pi)*1023).astype('f'),cv2.INTER_LINEAR).astype('f');no=(no-no.mean())*1.25+150;T2=np.where(X*X+Z*Z<1,no*(.30+.75*np.clip(rr*.55-X*.75,0,1)),6).clip(0,255).astype('uint8')
im=Image.fromarray(np.full((384,512),40,'uint8'));d=ImageDraw.Draw(im);d.text((256,170),'PLEASE STAND BY',font=Ftn(40),fill=226,anchor='mm');d.text((256,226),'WE ARE LOOKING FOR THE CABLE',font=Ftn(20),fill=180,anchor='mm');T3=np.asarray(im)
def et(a,s): i=Image.fromarray(a);d=ImageDraw.Draw(i);b=d.textbbox((0,0),s,font=Ftn(17));d.rectangle([22,340,36+b[2],366],fill=16);d.text((29,353),s,font=Ftn(17),fill=230,anchor='lm');return np.asarray(i)
cv2.imwrite(K+'T_MD_Kare.png',np.vstack([np.hstack([T0,et(P1,'CAPE HALCYON  /  RECONSTRUCTION')]),np.hstack([et(T2,'THE MOON  /  RECONSTRUCTION'),T3])]))
