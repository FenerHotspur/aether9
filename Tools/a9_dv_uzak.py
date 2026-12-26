# Su kulesi, trafo sahası, izleme çanağı (üç parça: taban, boyun, çanak; oyunda döner) -> Paket/Dis/SM_DV_{SuKulesi,Trafo,CanakTaban,CanakBoyun,Canak}.fbx + T_DV_Uzak.png.  python3 Tools/a9_dv_uzak.py
# Kendi merkezleri, metre. Boyun: +X bakış yönü, dönme ekseni z; Çanak: dönme ekseni y (menteşe merkezde), ağzı +X.
import bpy,bmesh,math,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(s_[s_.index("R='/home"):s_.index("O=2576/1600")]);exec(s_[s_.index("def ac("):s_.index("A=np.zeros")].replace(',o=O',',o=1.')) if 0 else None
def ac(im,ko,en,boy,o): return cv2.warpPerspective(im,cv2.getPerspectiveTransform(np.float32(ko)*o,np.float32([(0,0),(en,0),(en,boy),(0,boy)])),(en,boy),flags=cv2.INTER_AREA)
S12=cv2.imread(G_+'12_su_trafo.jpg');S11=cv2.imread(G_+'11_canak.jpg');a12=1.449;a11=2.304
A=np.zeros((2048,2048,4),'uint8');A[:]=(150,154,152,255);Y={}
exec(s_[s_.index("def koy("):s_.index("koy('tel_on'")])
# depo: silindir açılımı (x = r sin t); yazılar silinir, bizimkiler yazılır
cx,r=447.,177.;th=np.linspace(-1.30,1.30,1000);yy=np.linspace(168,312,360);T_,Yy=np.meshgrid(th,yy);X=cx+r*np.sin(T_);Yy=Yy+6*np.cos(T_)-3
t=cv2.remap(S12,(X*a12).astype('f'),(Yy*a12).astype('f'),cv2.INTER_CUBIC).astype('f');u=lambda x:int((math.asin(max(-1,min(1,(x-cx)/r)))+1.30)/2.6*1000);v=lambda y:int((y-168)/144*360)
def sil(x0,x1,y0,y1):
    a,b,c,d=max(u(x0),8),min(u(x1),992),max(v(y0),0),v(y1);k=np.linspace(0,1,b-a)[None,:,None];n=cv2.GaussianBlur(rg.normal(0,1,(d-c,b-a)).astype('f'),(0,0),1.2)[...,None]*5;t[c:d,a:b]=t[c:d,a-8:a].mean(1,keepdims=True)*(1-k)+t[c:d,b:b+8].mean(1,keepdims=True)*k+n
sil(452,540,172,272);sil(572,622,190,252)
im=Image.new('RGBA',(3000,1080),(0,0,0,0));d=ImageDraw.Draw(im);cX,cZ,R_=u(494)*3,v(214)*3,190;kx=1.0;E_=lambda k,c:d.ellipse([cX-R_*k*kx,cZ-R_*k,cX+R_*k*kx,cZ+R_*k],fill=c);E_(1,(34,52,78,255));E_(.93,(222,220,208,255));E_(.895,(34,52,78,255));L=lambda p,c:d.polygon([(cX+x/.165*R_,cZ-y/.165*R_) for x,y in p],fill=c)
KUS=[(-.125,.030),(-.060,.048),(-.030,.066),(.004,.064),(.026,.042),(.040,.010),(.070,-.060),(.086,-.098),(.060,-.080),(.030,-.052),(-.004,-.034),(-.030,-.010),(-.050,.026)];KAN=[(-.010,.030),(.060,.105),(.066,.050),(.050,.000),(.020,-.010)];L(KUS,(226,224,212,255));L(KAN,(196,116,40,255));d.text((cX,cZ+290),'CAPE HALCYON',font=F_(105),fill=(44,48,52,255),anchor='mm')
q_=np.asarray(im.resize((1000,360),Image.LANCZOS)).astype('f');k=q_[...,3:]/255*.90;t=t*(1-k)+q_[...,2::-1]*k;t=t[:,u(368):u(568)];t[:,:40]=t[:,-40:]*np.linspace(1,0,40)[None,:,None]*0+t[:,:40];koy('depo',t,0,0)
def halka(y0,y1,h): yy=np.linspace(y0,y1,h);T_,Yy=np.meshgrid(np.linspace(-1.2,1.2,1000),yy);w=np.interp(yy,(74,95,120,168,320,350,380,405),(30,95,145,177,176,150,100,30))[:,None];return cv2.remap(S12,((cx+w*np.sin(T_))*a12).astype('f'),(Yy*a12).astype('f'),cv2.INTER_CUBIC)
t=halka(80,166,200).astype('f');t[60:,:]=t[60:,:]*.0+cv2.GaussianBlur(t[48:60].mean(0,keepdims=True),(9,1),0)*(np.linspace(1.,.96,140)[:,None,None])+cv2.GaussianBlur(rg.normal(0,1,(140,1000)).astype('f'),(0,0),2)[...,None]*7;koy('kubbe',t,0,364);koy('alt',halka(330,402,160),0,568)
koy('bacak',ac(S12,[(431,420),(469,420),(471,840),(432,840)],110,900,a12),1010,0);n1=lambda k,g:cv2.GaussianBlur(rg.normal(0,1,(300,400)).astype('f'),(0,0),k)[...,None]*g;koy('cakil',np.float32((118,128,134))*(1+n1(1.1,.55)+n1(3,.5)+n1(18,1.6)),1130,0);n2=lambda k,g:cv2.GaussianBlur(rg.normal(0,1,(70,460)).astype('f'),(0,0),k)[...,None]*g;koy('beton',np.float32((142,150,154))*(1+n2(1.,.10)+n2(8,.7)),1130,304)
koy('traf',ac(S12,[(1002,650),(1186,640),(1186,820),(1004,812)],460,440,a12),1130,380);koy('petek',ac(S12,[(1115,680),(1186,674),(1186,800),(1117,798)],220,380,a12),1594,380);koy('gen',ac(S12,[(1496,655),(1622,640),(1622,806),(1496,824)],560,400,a12),0,732);koy('genyan',ac(S12,[(1374,652),(1494,656),(1494,824),(1374,800)],420,400,a12),564,732);koy('fici',ac(S12,[(1136,590),(1216,584),(1218,622),(1136,626)],300,140,a12),1594,0);koy('izo',ac(S12,[(987,478),(1000,478),(1000,512),(987,512)],60,160,a12),1594,144);koy('kutu',ac(S12,[(866,700),(900,704),(900,762),(866,756)],160,260,a12),1660,144)
# çanak yüzü: elips merkezi ve eksenleri resimden; ayaklar ve besleme kendi modelidir, yüzey temiz dilimden döner
c0=np.array((342,285.));t=np.zeros((300,1000,3),'f');E1=np.array((262,-150.));E1/=np.linalg.norm(E1)
P0,P1=np.array((158,352.)),np.array((372,366.));yz=ac(S11,[(170,330),(330,350),(300,420),(160,400)],400,300,a11);koy('yuzey',yz,988,732);koy('orgu',ac(S11,[(95,300),(150,268),(170,300),(110,340)],300,300,a11),1392,824)
koy('govde',ac(S11,[(305,590),(482,590),(476,638),(300,638)],560,170,a11),0,1140);koy('halkab',ac(S11,[(338,660),(520,660),(518,690),(334,690)],560,110,a11),564,1140);th=np.linspace(-1.35,1.35,1100);yy=np.linspace(706,930,500);T_,Yy=np.meshgrid(th,yy);t=cv2.remap(S11,((429+116*np.sin(T_))*a11).astype('f'),((Yy+9*np.cos(T_)-5)*a11).astype('f'),cv2.INTER_CUBIC).astype('f');l=cv2.GaussianBlur(t.mean((0,2))[None],(0,0),90)[0];t=t*np.clip(158/l,.7,2.2)[None,:,None];b_=60;k=np.linspace(0,1,b_)[None,:,None];t[:,-b_:]=t[:,-b_:]*(1-k)+t[:,:b_][:,::-1]*k;koy('taban',t,0,1316)
koy('boya',ac(S11,[(222,240),(236,240),(232,380),(216,380)],60,500,a11),1110,1316);koy('besleme',ac(S11,[(334,290),(366,280),(388,352),(346,356)],200,300,a11),1180,1316)
for i,(ad,c) in enumerate(dict(celik=(138,142,146),koyu=(40,42,44),kirmizi=(150,24,18),kahve=(86,40,32),beyaz=(204,206,204),krem=(202,198,178)).items()): koy(ad,np.full((90,90,3),c[::-1],'f')*(1+.05*cv2.GaussianBlur(rg.normal(0,1,(90,90)).astype('f'),(0,0),4)[...,None]*4),i*94,1830)
for x_,y_,g_,h_,L_ in((198,1646,90,42,('TRACKING','STATION 4')),(912,1646,90,42,('CABLE ROOM','NO ENTRY'))):       # resimdeki bozuk kapı yazılarının yerine okunur levha
    I=Image.new('RGB',(g_*4,h_*4),(206,204,194));d_=ImageDraw.Draw(I);d_.rectangle([4,4,g_*4-5,h_*4-5],outline=(150,36,28),width=6);[d_.text((g_*2,h_*4*(.30+.42*i)),t_,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',52),fill=((150,36,28),(40,44,50))[i],anchor='mm') for i,t_ in enumerate(L_)];A[y_:y_+h_,x_:x_+g_,:3]=np.asarray(I.resize((g_,h_),Image.LANCZOS))[:,:,::-1]
cv2.imwrite(K+'T_DV_Uzak.png',A)
exec(s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("'DV_Esya'","'DV_Uzak'"));exec(s_[s_.index("def zem("):s_.index("fbx('SM_DV_Sokak')")])
def bit(ad): fbx(ad);V.clear();F.clear();U.clear();M.clear()
def dl(c,P,ad,k=40,tur=1.):                                              # döner yüzey, u tam tur; P (r,z,v)
    for (r0,z0,v0),(r1,z1,v1) in zip(P,P[1:]):
        for j in range(k):
            f0,f1=2*math.pi*j/k,2*math.pi*(j+1)/k;w=lambda q:(q/k*tur)%1.;u0=w(j);u1=u0+tur/k;C=lambda f,r,z:(c[0]+math.cos(f)*r,c[1]+math.sin(f)*r,c[2]+z);q([C(f0,r0,z0),C(f1,r0,z0),C(f1,r1,z1),C(f0,r1,z1)],[bol(ad,u0,v0),bol(ad,u1,v0),bol(ad,u1,v1),bol(ad,u0,v1)])
# ---- su kulesi, 28 m
R0,Z0,ZS=5.6,17.2,4.8;dl((0,0,0),[(.0001,Z0-3.1,1),(1.8,Z0-2.95,.8),(3.6,Z0-2.2,.55),(5.0,Z0-1.0,.25),(R0,Z0,0)],'alt',tur=2);dl((0,0,0),[(R0,Z0,1),(R0,Z0+ZS,0)],'depo',tur=5);dl((0,0,0),[(R0,Z0+ZS,1),(5.0,Z0+ZS+1.2,.75),(3.6,Z0+ZS+2.2,.45),(1.8,Z0+ZS+2.8,.2),(.0001,Z0+ZS+2.95,0)],'kubbe',tur=2);bo((0,0,Z0+ZS+2.8),(0,0,Z0+ZS+3.3),.5,'krem',14)
dl((0,0,0),[(R0,Z0-.15,1),(R0+1.0,Z0-.15,.8),(R0+1.0,Z0+.05,.6),(R0,Z0+.05,.5)],'krem');n=32
for zz in(.6,1.1): boru([((R0+.95)*math.cos(t),(R0+.95)*math.sin(t),Z0+zz) for t in np.arange(n+1)*2*math.pi/n],.035,'krem',4)
[bo(((R0+.95)*math.cos(t),(R0+.95)*math.sin(t),Z0),((R0+.95)*math.cos(t),(R0+.95)*math.sin(t),Z0+1.1),.03,'krem',4) for t in np.arange(n)*2*math.pi/n]
bo((0,0,0),(0,0,Z0-2.9),.62,'bacak',16);BC=[lambda z,t=t:((7.0-1.7*z/Z0)*math.cos(t),(7.0-1.7*z/Z0)*math.sin(t),z) for t in(np.arange(6)+.5)*math.pi/3]
for i in range(6):
    a_,b_=BC[i],BC[(i+1)%6];bo(a_(.2),a_(Z0+1.),.30,'bacak',10);ku((*a_(0)[:2],.2),(1.5,1.5,.5),'beton')
    for z0,z1 in((.5,8.),(8.4,Z0-1.2)): bo(a_(z0),b_(z1),.05,'krem',4);bo(b_(z0),a_(z1),.05,'krem',4)
    bo(a_(8.2),b_(8.2),.13,'krem',4);bo(a_(13.),b_(13.),.05,'krem',4)
t=math.pi/6+.12;e=np.array((math.cos(t),math.sin(t),0));y_=np.array((-e[1],e[0],0));LB=lambda z:e*((7.35-1.7*z/Z0) if z<Z0 else R0+.35)
for o in(-.24,.24): boru([LB(z)+y_*o+(0,0,z) for z in(.3,Z0-.01,Z0+ZS+.4)],.03,'krem',4)
[bo(LB(z)-y_*.24+(0,0,z),LB(z)+y_*.24+(0,0,z),.018,'krem',3) for z in np.arange(.6,Z0+ZS+.3,.4)]
for z in np.arange(3,Z0+ZS,1.6): boru([LB(z)+(0,0,z)+y_*.36*math.cos(f)+e*.62*math.sin(f) for f in np.linspace(0,math.pi,8)],.02,'krem',3)
q([(-9,-9,.05),(9,-9,.05),(9,9,.05),(-9,9,.05)],[bol('cakil',*v) for v in((0,1),(1,1),(1,0),(0,0))],'DV_Uzak');[ku(c,s,'beton') for c,s in(((0,9,.15),(18.4,.4,.5)),((0,-9,.15),(18.4,.4,.5)),((9,0,.15),(.4,18.4,.5)),((-9,0,.15),(.4,18.4,.5)))];bit('SM_DV_SuKulesi')
# ---- trafo sahası 16 x 11 m
q([(-8,-5.5,.12),(8,-5.5,.12),(8,5.5,.12),(-8,5.5,.12)],[bol('cakil',*v) for v in((0,1),(1,1),(1,0),(0,0))],'DV_Uzak');[ku(c,s,'beton') for c,s in(((0,5.5,.15),(16.4,.4,.6)),((0,-5.5,.15),(16.4,.4,.6)),((8,0,.15),(.4,11.4,.6)),((-8,0,.15),(.4,11.4,.6)))]
def izo(p,L=.62,egim=(0,0,1)): p=np.array(p,float);e=np.array(egim,float);e/=np.linalg.norm(e);bo(p,p+e*L,.05,'kahve',8);[bo(p+e*(L*(i+.5)/6-.02),p+e*(L*(i+.5)/6+.03),.11,'kahve',10) for i in range(6)];return p+e*L
def kafes(a,b,w=.36):
    a,b=np.array(a,float),np.array(b,float);t=(b-a)/np.linalg.norm(b-a);u_=np.cross(t,(0,0,1) if abs(t[2])<.9 else (1,0,0));u_/=np.linalg.norm(u_);v_=np.cross(t,u_);K4=[(u_*i+v_*j)*w/2 for i,j in((-1,-1),(1,-1),(1,1),(-1,1))];[bo(a+k,b+k,.035,'celik',4) for k in K4];n=max(2,int(np.linalg.norm(b-a)/(w*1.5)))
    for i in range(n):
        p0,p1=a+(b-a)*i/n,a+(b-a)*(i+1)/n
        for j in range(4): x,y=(K4[j],K4[(j+1)%4]) if i%2 else (K4[(j+1)%4],K4[j]);bo(p0+x,p1+y,.018,'celik',3)
HX=(-7,-1.5,4);
for x in HX:
    for y in(-3.6,3.6): kafes((x,y,.2),(x,y,6.4));ku((x,y,.2),(.9,.9,.35),'beton')
    kafes((x,-3.6,6.2),(x,3.6,6.2))
for y in(-3.6,3.6): kafes((-7,y,6.2),(4,y,6.2))
for tx in(-4.2,1.4):
    ku((tx,0,1.55),(2.6,1.7,2.5),'traf',yz={0:'petek',1:'petek'});ku((tx,0,.25),(3.0,2.2,.25),'beton')
    for s in(-1,1): [ku((tx+o,s*1.25,1.5),(.9,.7,1.9),'petek') for o in(-.7,.7)]
    bo((tx-.2,-.9,3.75),(tx-.2,1.1,3.75),.36,'fici',16);[bo((tx-.2,y,2.8),(tx-.2,y,3.45),.05,'celik',5) for y in(-.6,.8)]
    for i,y in enumerate((-.6,0,.6)):
        p=izo((tx+.75,y,2.8),.95,(.35,y*.35,1));h=izo((tx+2.0 if tx<0 else tx+1.7,y*2.4,6.05),.7,(0,0,-1));m_=(p+h)/2-(0,0,.35);boru([p,m_,h],.014,'koyu',4);izo((tx+2.0 if tx<0 else tx+1.7,y*2.4,6.4),.6)
ku((6.4,-1.2,1.55),(2.0,4.2,2.1),'gen',yz={0:'gen',1:'gen',2:'genyan',3:'genyan',4:'celik'});ku((6.4,-1.2,.35),(2.1,4.4,.4),'koyu');bo((6.4,-2.4,2.95),(6.4,-.9,2.95),.24,'fici',14);boru([(6.4,-.9,2.95),(6.4,-.6,3.0),(6.4,-.5,3.5)],.09,'koyu',8);ku((-7.5,-3.0,1.3),(.5,.7,1.2),'kutu');ku((4.6,-4.2,1.3),(.7,.4,1.1),'kutu');bit('SM_DV_Trafo')
# ---- izleme çanağı, 14 m çap
dl((0,0,0),[(3.5,0,1),(3.5,.4,.95),(2.95,.4,.95),(2.95,6.0,.02),(3.1,6.0,.02),(3.1,6.25,0),(.0001,6.25,0)],'taban',tur=2);dl((0,0,0),[(2.45,6.25,1),(2.35,7.35,0),(.0001,7.35,0)],'halkab',tur=2)
e=np.array((-.8,.6,0));y_=np.array((-.6,-.8,0));[bo(e*3.25+y_*o+(0,0,.4),e*3.25+y_*o+(0,0,7.2),.03,'beyaz',4) for o in(-.23,.23)];[bo(e*3.25-y_*.23+(0,0,z),e*3.25+y_*.23+(0,0,z),.018,'beyaz',3) for z in np.arange(.6,7,.35)];[boru([e*3.25+(0,0,z)+y_*.36*math.cos(f)+e*.62*math.sin(f) for f in np.linspace(0,math.pi,8)],.02,'beyaz',3) for z in np.arange(2.8,7.2,1.1)];bit('SM_DV_CanakTaban')
ku((0,0,.72),(4.4,4.6,1.3),'govde');ku((0,0,1.4),(4.6,4.8,.1),'celik');MZ=5.0                                     # menteşe yüksekliği (boyun yerel)
for s in(-1,1):
    for x in(-1.7,1.7): bo((x,s*2.0,1.4),(x*.18,s*2.0,MZ),.24,'boya',4);bo((x*.9,s*2.0,1.7),(-x*.45,s*2.0,3.4),.09,'boya',4)
    bo((0,s*1.7,MZ),(0,s*2.45,MZ),.42,'celik',16);ku((0,s*3.0,MZ-.9),(1.8,1.2,.08),'celik');[bo((x,s*3.55,MZ-.9),(x,s*3.55,MZ+.1),.03,'beyaz',4) for x in(-.85,0,.85)];[bo((-.85,s*3.55,MZ+z),(.85,s*3.55,MZ+z),.03,'beyaz',4) for z in(-.4,.1)]
ku((.2,0,2.0),(2.2,2.2,1.1),'govde');bit('SM_DV_CanakBoyun')
RD,DP=7.0,2.3;OFF=1.9;pz=lambda r:OFF+DP*(r/RD)**2;k=36                   # ağız +x; paraboloid x=OFF+...
rr=[.0001,1.2,2.6,4.0,4.9]
def hp(r,f,o=0): return (pz(r)-o,r*math.cos(f),r*math.sin(f))
for r0,r1 in zip(rr,rr[1:]):
    for j in range(k):
        f0,f1=2*math.pi*j/k,2*math.pi*(j+1)/k;w=[bol('yuzey',(j%3)/3,1-r0/5),bol('yuzey',(j%3+1)/3,1-r0/5),bol('yuzey',(j%3+1)/3,1-r1/5),bol('yuzey',(j%3)/3,1-r1/5)];p=[hp(r0,f0),hp(r0,f1),hp(r1,f1),hp(r1,f0)];q(p[::-1],w[::-1]);p=[(x-.05,y,z) for x,y,z in p];q(p,[bol('celik',.5,.5)]*4)
for j in range(k):                                                       # dış halka: delikli sac, yarı saydam örgü
    f0,f1=2*math.pi*j/k,2*math.pi*(j+1)/k
    for r0,r1 in((4.9,6.0),(6.0,7.0)): q([hp(r0,f0),hp(r0,f1),hp(r1,f1),hp(r1,f0)],[(j*1.2,r0*1.),(j*1.2+1.2,r0),(j*1.2+1.2,r1),(j*1.2,r1)],'DV_Orgu')
    bo(hp(4.9,f0),hp(7.0,f0),.035,'beyaz',4);bo(hp(2.2,f0,.35),hp(7.0,f0,.12),.045,'beyaz',4) if j%2==0 else None
    j%2==0 and [bo(hp(r_,f0,.05),hp(r_+.8,f0,.75-.09*r_),.03,'beyaz',3) for r_ in(3.0,4.4,5.8)]
for r_ in(4.9,5.6,6.3,7.0): boru([hp(r_,2*math.pi*j/k) for j in range(k+1)],.045 if r_>6.9 else .025,'beyaz',4)
FX=OFF+5.3
for i in range(4): f=math.pi/4+i*math.pi/2;bo(hp(3.7,f),(FX,.35*math.cos(f),.35*math.sin(f)),.11,'boya',4)
bo((FX-.1,0,0),(FX+.9,0,0),.48,'beyaz',18);bo((FX-.45,0,0),(FX-.1,0,0),.95,'beyaz',20,.5);[bo((OFF+a,0,0),(OFF+b,0,0),r_,'besleme',18,r2) for a,b,r_,r2 in((.0,1.0,.52,.50),(1.0,1.8,.42,.40),(1.8,2.5,.32,.36))];bo((FX+.9,0,.1),(FX+1.15,0,.1),.09,'kirmizi',10)
for f in(math.pi/2,-math.pi/2): p=np.array(hp(7.0,f));bo(p,p+(0,0,.35 if f>0 else -.35),.04,'celik',5);bo(p+(0,0,.35 if f>0 else -.35),p+(0,0,.62 if f>0 else -.62),.10,'kirmizi',10)
ku((OFF-.75,0,0),(1.5,2.8,2.8),'govde');[bo((OFF-1.2,s*1.1,0),(0,s*1.65,0),.30,'boya',6) for s in(-1,1)];bo((0,-1.8,0),(0,1.8,0),.26,'celik',12)
for s in(-1,1):                                                          # diş çeyreği ve karşı ağırlık
    a=[(-.0+2.0*math.cos(t),s*.9,2.0*math.sin(t)) for t in np.linspace(math.pi*.62,math.pi*1.5,12)];boru(a,.13,'govde',4);[bo((0,s*.9,0),x,.08,'boya',4) for x in a[::4]]
ku((-1.5,0,-.6),(1.0,1.9,1.2),'govde');bit('SM_DV_Canak')
