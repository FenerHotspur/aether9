# AĞIR KURTARMA GARAJININ DIŞI (sahibin resmi Tamirhane/01): basamaklı alınlık, turkuaz alt kuşak, iki yüksek kepenk, solda alçak yazıhane; önünde yola inen yağlı beton -> Florida/AgirGaraj/{SM_FL_HgEv,SM_FL_HgYol,SM_FL_HgKapi,SM_FL_HgCam}.fbx + T_FL_Hg.png, lamba.json, yer.json
#   python3 Tools/a9_hg_dis.py;  python3 Tools/a9_fl_isik.py AgirGaraj HgEv 2048  (HgYol 1024, HgKapi 512).  Eksen a9_hg_oda.py ile aynıdır. Yer: batı yolu, KURGU.
s_=open('/home/claude/aether9/Tools/a9_so_oda.py',encoding='utf-8').read();i=s_.index('RM={k:cv2');j=s_.index("FB='/root");k=s_.index('# ---- duvar: 40 x 20')
exec(s_[:i].replace('Florida/SirenOda/','Florida/AgirGaraj/').replace('Florida/Siren/sahip/','Florida/Tamirhane/sahip/').replace('N=4096;','N=2048;'));RM={};exec(s_[j:k]);import json
d_=open('/home/claude/aether9/Tools/a9_so_dis.py',encoding='utf-8').read();exec(d_[d_.index('def bl('):d_.index("koy('blok0'")])
YX,YY,YZ=-898.2,-1030.,2.93      # binanın yeri (m) ve zemin kotu
def kus(t,H):      # alt 1,2 m turkuaz boya, kenarı elle çekilmiş; boyası yer yer kalkmış
    h,w=t.shape[:2];zz=(1-np.arange(h)/h)*H;e=1.2+.010*np.interp(np.arange(w),np.arange(0,w+40,40),rg.normal(0,1,len(np.arange(0,w+40,40))));m=(zz[:,None]<e[None,:]).astype('f')[...,None];kl=(gr(h,w,9)+.5*gr(h,w,2.4)>2.3)[...,None];return np.where(kl,t*.86,t*(1-m)+m*t*np.float32((.80,.80,.56))*np.float32((.95,.98,.80)))
H0=6.2;koy('blok0',2,2,kus(bl(1240,640,(214,216,206),1.),H0),200);koy('blok1',646,2,kus(bl(1240,640,(214,216,206),1.),H0),200)
def k_(ad,i,c,p,n1=.03): w_=252;x,y=1290+256*(i%2),2+256*(i//2);koy(ad,x,y,duz(c,w_,w_)*(1+n1*gr(w_,w_,30)+.02*gr(w_,w_,1.4))[...,None],p)
for i,(ad,c,p) in enumerate((('beton',(162,158,146),220),('cati',(150,148,140),225),('turkuaz',(96,164,160),150),('celik',(168,170,168),110),('koyu',(36,36,36),160),('ampul',(255,232,180),12),('kirmizi',(170,40,32),130),('dograma',(206,204,190),130))): k_(ad,i,c,p,.05)
def tab(d):
    d.rectangle([10,10,1258,310],outline=(150,42,34),width=9);d.text((634,104),'HEAVY RECOVERY',font=fo(150),fill=(150,42,34),anchor='mm');d.text((634,206),'TRUCKS    ROCKETS    ONE COW',font=fo(62),fill=(40,96,96),anchor='mm');d.text((634,268),'DAY AND NIGHT.  RING TWICE.',font=fo(44),fill=(56,56,60),anchor='mm')
koy('tabela',2,1246,ciz(1268,320,(236,232,216),tab)*(1+.03*gr(320,1268,40)-.05*np.clip(gr(320,1268,9),0,2))[...,None],150)
koy('yazihane',1290,1030,ciz(508,120,(236,232,216),lambda d:(d.text((254,42),'OFFICE',font=fo(60),fill=(150,42,34),anchor='mm'),d.text((254,92),'Walt is in, or he is not',font=fo(34,FC),fill=(40,52,104),anchor='mm'))),150)
for n_,s in enumerate(('7','4')): koy('no'+s,1290+256*n_,1154,ciz(252,252,(236,232,216),lambda d,s=s:(d.ellipse([12,12,240,240],outline=(150,42,34),width=10),d.text((126,126),s,font=fo(190),fill=(150,42,34),anchor='mm'))),150)
t=cv2.resize(cv2.imread(KS+'06_beton_yagli.jpg').astype('f'),(470,470),interpolation=cv2.INTER_AREA);t=isiksiz(t,110);koy('avlu',2,1570,t*np.float32((.98,1.,1.02))*1.04,225)
t=duz((176,170,154),470,470)*(1+.04*gr(470,470,60)+.03*gr(470,470,2)+.03*gr(470,470,12))[...,None];t[:4]*=.6;t[:,:4]*=.6;koy('temiz',476,1570,t,225)
yy,xx=np.mgrid[0:200,0:508];rb=np.minimum(yy%40,39-yy%40)/20.;koy('panel',950,1570,duz((206,208,200),200,508)*(1+.03*gr(200,508,40)-.12*(rb<.12))[...,None],130)
cv2.imwrite(K+'T_FL_Hg.png',A,[cv2.IMWRITE_PNG_COMPRESSION,4]);j=s_.index('# ================ biçimler');k=s_.index('# ---- kabuk');exec(s_[j:k]);exec(d_[d_.index('def yaz(ad)'):d_.index('X0,X1,Y0,Y1,H=')])
X0,X1,Y0,Y1=-8.2,8.2,-8.2,8.2;HO=3.45
def dis(o,u,L,H,D_=()):
    o=np.array((*o,0.));u=np.array((*u,0.));XK=sorted({0.,L,*[v for d in D_ for v in d[:2]],*np.arange(1.6,L,1.6)});ZK=sorted({0.,H,*[v for d in D_ for v in d[2:] if v<H]})
    for a,b in zip(XK,XK[1:]):
        for z0,z1 in zip(ZK,ZK[1:]):
            if any(d[0]<(a+b)/2<d[1] and d[2]<(z0+z1)/2<d[3] for d in D_): continue
            k=int((a+b)/2/1.6);f=lambda x,z:bol('blok%d'%(k%2),min(1,(x-k*1.6)/1.6),(H0-z)/H0);q([o+u*x+np.array((0,0,z)) for x,z in((a,z0),(b,z0),(b,z1),(a,z1))],[f(x,z) for x,z in((a,z0),(b,z0),(b,z1),(a,z1))])
GD=((-2.9,1.5),(3.1,7.5));DZ=4.4;KA=(-5.0,-4.05);PV=(-7.55,-5.35);PS=(-6.9,-4.6);WZ0,WZ1,KH=.95,2.35,2.12;XO=-3.8
# ön yüz: alçak yazıhane ve yüksek garaj; yanlar ve arka
dis((X0,Y0),(1,0),XO-X0,HO,[(PV[0]-X0,PV[1]-X0,WZ0,WZ1),(KA[0]-X0,KA[1]-X0,0.,KH)]);dis((XO,Y0),(1,0),X1-XO,H0,[(a-XO,b-XO,0.,DZ) for a,b in GD])
dis((X1,Y0),(0,1),Y1-Y0,5.7,[(-5.6-Y0,-3.0-Y0,2.5,4.1),(1.4-Y0,4.0-Y0,2.5,4.1)]);dis((X1,Y1),(-1,0),X1-XO,5.7,[(X1-6.8,X1-4.2,2.5,4.1),(X1-.2,X1+2.4,2.5,4.1)]);dis((XO,Y1),(-1,0),XO-X0,HO);dis((X0,Y1),(0,-1),Y1-Y0,HO,[(Y1-PS[1],Y1-PS[0],WZ0,WZ1)])
dis((XO,Y1),(0,-1),Y1-Y0,5.7,[(-1.,Y1-Y0+1.,-1.,HO)]);      # garajın yazıhane çatısından yüksek kalan yan duvarı
# basamaklı alınlık: ortada 6,9; iki kademe; üstünde turkuaz beton başlık
XM=(XO+X1)/2
for a,b,z in((XO,X1,6.2),(XO+1.6,X1-1.6,6.55),(XM-2.9,XM+2.9,6.95)): ku(((a+b)/2,Y0+.12,(5.6+z)/2),(b-a,.24,z-5.6),'dograma',olc=2.);[ku(((c+d)/2,Y0+.12,z+.04),(d-c+.04,.32,.09),'turkuaz',olc=2.) for c,d in((a,b),)]
for x in(XO+.01,(1.5+3.1)/2,X1-.16): ku((x,Y0-.05,2.9),(.34,.16,5.8),'turkuaz',olc=2.)
ku((XM,Y0-.06,4.74),(X1-XO,.14,.22),'turkuaz',olc=2.);ku((XM,Y0-.10,5.72),(6.6,.06,1.62),'turkuaz',olc=2.);ku((XM,Y0-.14,5.72),(6.4,.04,1.50),'dograma',yuz={'-y':'tabela'},pah=0.)
for (a,b),s in zip(GD,('no7','no4')): res(s,((a+b)/2-3.0*0,Y0-.135,4.74+.0),(1,0,0),(0,0,1),.20,.20);[ku((x,Y0-.02,DZ/2),(.12,.16,DZ),'koyu',olc=2.) for x in(a-.05,b+.05)];[(tor((x,Y0-.42,0),(0,0,1),[(0,.10),(.86,.10),(.92,.06),(.94,0)],'turkuaz',14)) for x in(a-.22,b+.22)]
# çatılar, saçaklar, temel
ku((XM,.12,5.72),(X1-XO+.1,Y1-Y0-.2,.14),'cati',olc=3.);ku(((X0+XO)/2,0.,HO+.05),(XO-X0+.35,Y1-Y0+.5,.14),'cati',olc=3.);ku(((X0+XO)/2,Y0-.26,HO+.05),(XO-X0+.35,.05,.20),'turkuaz',olc=2.)
for y in(Y0+.02,): ku(((X0+XO)/2,Y0-.55,2.62),(XO-X0-.2,1.1,.07),'turkuaz',olc=2.);[boru([(x,Y0,3.2),(x,Y0-1.02,2.66)],.012,'celik',6) for x in(-7.9,-4.0)]
ku((0,0,-.33),(X1-X0+.10,Y1-Y0+.10,.60),'beton',olc=3.)
# pencereler
def pnc(a,c,z0,z1,yan,o,nx,nz,ad,s=1):
    f=(lambda u,w:(o+w,u)) if yan else (lambda u,w:(u,o+w));bx=lambda u,z,du,dz,dw=.10:ku((*f(u,0),z),((dw,du,dz) if yan else (du,dw,dz)),ad,olc=1.)
    [bx(u,(z0+z1)/2,.055,z1-z0+.06) for u in np.linspace(a,c,nx+1)];[bx((a+c)/2,z,c-a+.06,.05) for z in np.linspace(z0,z1,nz+1)];ku((*f((a+c)/2,s*.05),z0-.05),((.26,c-a+.2,.07) if yan else (c-a+.2,.26,.07)),'beton',olc=1.)
pnc(*PV,WZ0,WZ1,False,Y0+.05,2,2,'dograma',-1);pnc(*PS,WZ0,WZ1,True,X0+.05,2,2,'dograma',-1)
for a,b in((-5.6,-3.0),(1.4,4.0)): pnc(a,b,2.5,4.1,True,X1-.05,4,3,'celik')
for a,b in((-2.4,.2),(4.2,6.8)): pnc(a,b,2.5,4.1,False,Y1-.05,4,3,'celik')
for x in KA: ku((x,Y0+.02,KH/2),(.09,.22,KH+.04),'dograma',olc=1.)
ku((sum(KA)/2,Y0+.02,KH+.03),(1.10,.22,.09),'dograma',olc=1.);res('yazihane',(sum(KA)/2-.10,Y0-1.11,2.62),(1,0,0),(0,0,1),1.5,.354) if 0 else None;ku((-5.9,Y0-1.12,2.86),(2.0,.03,.46),'dograma',yuz={'-y':'yazihane'},pah=0.)
# lambalar: iki göz üstünde kaz boyunlu, yazıhanede bir; elektrik saati, egzoz bacaları, yağmur borusu, hava hortumu
LM=[]
for x in(-.7,5.3): boru([(x,Y0-.1,5.05),(x,Y0-.60,5.28),(x,Y0-.95,5.05)],.016,'koyu',6);tor((x,Y0-.95,5.08),(0,.30,-1),[(0,.03),(.03,.08),(.12,.21),(.125,.205),(.08,.09,'ampul'),(.14,.06,'ampul'),(.15,0,'ampul')],'turkuaz',18);LM.append([x,Y0-1.0,4.86,1.6])
tor((-4.52,Y0-.18,2.52),(0,0,-1),[(0,.02),(.02,.05),(.07,.13),(.075,.13),(.06,.09,'ampul'),(.075,.05,'ampul'),(.09,0,'ampul')],'koyu',18);LM.append([-4.52,Y0-.25,2.36,.7])
ku((X1+.09,6.6,1.5),(.16,.34,.46),'celik');boru([(X1+.06,6.6,1.7),(X1+.06,6.6,5.6)],.02,'celik',7);[tor((x,y,5.75),(0,0,1),[(0,.12),(.9,.12),(.92,.20),(1.02,.20),(1.04,0)],'celik',14) for x,y in((-.7,1.),(5.3,1.),(2.2,5.))];boru([(X1+.07,Y1-.3,5.6),(X1+.07,Y1-.3,.15),(X1+.28,Y1-.3,.02)],.05,'celik',8)
yaz('HgEv')
# avlu: kapılardan yola inen beton; kot ölçülmüş araziden (bina yaw -90: yerel -y dünya +x, yerel x dünya -y... aşağıda dun ile)
AR=(np.fromfile('/home/claude/aether9/Kaynak_Varliklar/Florida/arazi_3km_rampa.r16','<u2').reshape(3025,3025).astype('f')-32768)*15/12800;AR=cv2.blur(AR,(3,3))
def dun(x,y): X,Y_=x,-y;return YX+Y_,YY-X      # yaw -90
def kot(x,y): a,b=dun(x,y);c,d=a+1150,b+1700;i,j=int(d),int(c);f,g=c-j,d-i;return float((AR[i,j]*(1-f)+AR[i,j+1]*f)*(1-g)+(AR[i+1,j]*(1-f)+AR[i+1,j+1]*f)*g)-YZ
YS=-8.25;YE=-(-866.5-YX)      # yolun kenarı
def zz(x,y):
    t=float(np.clip((YS-y)/(YS-YE),0,1));yv=kot(x,y)+.05;return min(-.035,max(yv,-.035-(.035+max(-.9,min(0,kot(x,YE)+.04))*-1-.035)*t if 0 else yv)) if t>.12 else -.035+(min(-.035,yv)+.035)*t/.12
XA=lambda t,s:s*8.6+(s*2.2+0)*sm(.62,1.,t)
NY,NX=12,8;kd=lambda u,v:(lambda t,y:((XA(t,-1)+(XA(t,1)-XA(t,-1))*u/NX),y))(v/NY,YS+(YE-YS)*v/NY)
for v in range(NY):
    for u in range(NX):
        P=[kd(u,v+1),kd(u+1,v+1),kd(u+1,v),kd(u,v)];P=[(float(x),float(y),zz(float(x),float(y))) for x,y in P];ad='avlu' if (u in(2,3,5,6) and v<7) or (u*7+v*3)%5==0 else 'temiz';r_=(u*3+v)%4;T=[T4[(i+r_)%4] for i in range(4)] if ad=='avlu' else T4;q(P,[bol(ad,*t) for t in T])
for s in(0,NX):
    for v in range(NY):
        a,b=kd(s,v),kd(s,v+1);dx=.8*(1 if s else -1);A_,B_=(float(a[0]),float(a[1])),(float(b[0]),float(b[1]));q([(*A_,zz(*A_)),(*B_,zz(*B_)),(B_[0]+dx,B_[1],zz(*B_)-.45),(A_[0]+dx,A_[1],zz(*A_)-.45)][::(-1 if s==0 else 1)],[bol('beton',*t) for t in T4][::(-1 if s==0 else 1)])
# avluda duranlar: yağ varilleri, eski kamyon lastiği saksı, iki parça ray, posta kutusu
for x,y in((-7.9,-9.4),(-7.25,-9.2)): z=zz(x,y);tor((x,y,z),(0,0,1),[(0,.0),(.001,.285),(.29,.285),(.30,.295),(.31,.285),(.58,.285),(.59,.295),(.60,.285),(.87,.285),(.88,.292),(.885,.27),(.87,.268),(.8701,0)],'kirmizi' if x<-7.5 else 'turkuaz',20)
tor((8.05,-9.6,zz(8.05,-9.6)),(0,0,1),[(0,.30),(.0,.46),(.06,.52),(.22,.52),(.27,.46),(.27,.30),(.20,.27),(.2001,0,'cati')],'koyu',24)
POSTA_=(9.6,-28.6);print('posta zemini',zz(*POSTA_) if abs(POSTA_[0])<8.6 else kot(*POSTA_))      # Walt'ın posta kutusu artık çalışan kutudur (AA9Mailbox, A9Garage.cpp): çekici bankete kayınca buna takılıp kalıyordu (tam2, 29 Aralık)
yaz('HgYol')
# yazıhanenin sokak kapısı: menteşe x -5,0
for x in(.05,.90): ku((x,0,1.05),(.10,.05,2.08),'turkuaz')
for z,h_ in((.16,.28),(.98,.12),(2.03,.12)): ku((.475,0,z),(.77,.05,h_),'turkuaz')
ku((.475,0,.55),(.70,.022,.54),'turkuaz',pah=.006);[tor((.86,s*.03,1.0),(0,s,0),[(0,.026),(.03,.012),(.05,.026),(.07,0)],'celik',12) for s in(-1,1)];yaz('HgKapi')
for P in([(PV[0],Y0+.02,WZ0),(PV[1],Y0+.02,WZ0),(PV[1],Y0+.02,WZ1),(PV[0],Y0+.02,WZ1)],[(X0+.02,PS[1],WZ0),(X0+.02,PS[0],WZ0),(X0+.02,PS[0],WZ1),(X0+.02,PS[1],WZ1)],*[[(X1-.02,a,2.5),(X1-.02,b,2.5),(X1-.02,b,4.1),(X1-.02,a,4.1)] for a,b in((-5.6,-3.0),(1.4,4.0))],*[[(b,Y1-.02,2.5),(a,Y1-.02,2.5),(a,Y1-.02,4.1),(b,Y1-.02,4.1)] for a,b in((-2.4,.2),(4.2,6.8))]): q(P,[(0,1),(1,1),(1,0),(0,0)])
yaz('HgCam');json.dump(LM,open(K+'lamba.json','w'));json.dump({'HgEv':['HgYol'],'HgYol':['HgEv'],'HgKapi':[]},open(K+'komsu.json','w'))
json.dump({'AgirGaraj':dict(klasor='AgirGaraj',doku='T_FL_Hg',dis=['HgEv','HgYol','HgKapi'],ic='HG',sinif='A9Garage',kapi=dict(model='HgKapi',m=[KA[0],Y0+.10,0.],aci=-100.),x=YX,y=YY,z=YZ,yaw=-90.,cam='HgCam',yansi=dict(kutu=[-3.6,-8.,0.,8.,8.,5.4],yer=[2.,-2.,1.6],kabart=.7,mat=.35,asin='vk.rgb*=pow(lerp(p.x>-3.65?.22:.62,1.,i0),.25);'))},open(K+'yer.json','w'),indent=1)
print('avlu kotlari',[round(zz(0,y),2) for y in(-8.3,-12,-18,-24,-30,YE)])
