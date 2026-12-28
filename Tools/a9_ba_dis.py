# BAY 3'ÜN DIŞI: oluklu sac hangar, betonarme turkuaz etek, sürgülü çelik kapı, tepe pencereleri; önünde teslim betonuna bağlanan beton -> Florida/Bay3/{SM_FL_BaEv,SM_FL_BaYol,SM_FL_BaKapi,SM_FL_BaCam}.fbx + T_FL_Ba.png, lamba.json, yer.json
#   python3 Tools/a9_ba_dis.py;  python3 Tools/a9_fl_isik.py Bay3 BaEv 2048  (BaYol 1024, BaKapi 512).  Eksen a9_ba_oda.py ile aynıdır.
# Yer: teslim betonunun kuzeyi (745, -837); ön yüz betona bakar. Zemin orada ölçülmüş 2,2-2,3 m, düz. Bina KURGUDUR; resimler AgirKurtarma/sahip/02 ve montaj_sahip/06. Kurum amblemi yok.
h_=open('/home/claude/aether9/Tools/a9_hg_dis.py',encoding='utf-8').read();h_=h_.replace('Florida/AgirGaraj/','Florida/Bay3/').replace('T_FL_Hg','T_FL_Ba');i=h_.index('YX,YY,YZ=');exec(h_[:i])
YX,YY,YZ=745.,-837.,2.34
exec(h_[h_.index('def kus('):h_.index("H0=6.2")]);
def olk(w,h,c,boy=1.6):      # dik oluklu sac: 20 cm adım; dipten yukarı toz, çivi başlarından pas akıntısı
    yy,xx=np.mgrid[0:h,0:w].astype('f');o=np.abs(((xx/w*boy/.20)%1)-.5)*2;t=duz(c,h,w)*(1-.13*(1-sm(.25,.55,o))+.03*gr(h,w,60)+.02*gr(h,w,3))[...,None];ak=np.clip(gr(h,w,3)-1.7,0,1)
    for k in range(1,5): ak=np.maximum(ak,np.roll(ak,2**k,0)*.82)
    ak=cv2.GaussianBlur(ak,(3,31),0);return t*(1-ak[...,None]*.5*np.float32((1.2,.9,.55)))*(1-.20*sm(.72,1.,yy/h)*(.7+.3*gr(h,w,30)))[...,None]
t=olk(640,1240,(158,164,158));koy('blok0',2,2,t,150);t=olk(640,1240,(158,164,158));koy('blok1',646,2,t,150)
exec(h_[h_.index('def k_(ad,i'):h_.index('def tab(d)')])
def tab(d): d.rectangle([10,10,1258,310],outline=(38,92,92),width=9);d.text((634,128),'BAY 3',font=fo(210),fill=(38,92,92),anchor='mm');d.text((634,262),'RECEIVING AND INSPECTION',font=fo(66),fill=(56,56,60),anchor='mm')
koy('tabela',2,1246,ciz(1268,320,(236,232,216),tab)*(1+.03*gr(320,1268,40)-.05*np.clip(gr(320,1268,9),0,2))[...,None],150)
koy('yazihane',1290,1030,ciz(508,120,(236,232,216),lambda d:(d.text((254,42),'RING ONCE',font=fo(60),fill=(150,42,34),anchor='mm'),d.text((254,92),'we heard the truck anyway',font=fo(34,FC),fill=(40,52,104),anchor='mm'))),150)
for n_,s in enumerate(('3','15')): koy('no'+s,1290+256*n_,1154,ciz(252,252,(206,168,52) if n_ else (236,232,216),lambda d,s=s:d.text((126,126),s,font=fo(200),fill=(40,40,42),anchor='mm')),150)
i=h_.index("t=cv2.resize(cv2.imread(KS+'06_beton");exec(h_[i:h_.index('X0,X1,Y0,Y1=')]);w_=252;koy('sari',1290,2+256*4 if 0 else 1786,duz((206,164,52),w_,w_)*(1+.05*gr(w_,w_,30)-.25*np.clip(gr(w_,w_,5)-1.2,0,1))[...,None],150);cv2.imwrite(K+'T_FL_Ba.png',A,[cv2.IMWRITE_PNG_COMPRESSION,4])
X0,X1,Y0,Y1=-12.25,12.25,-13.25,13.25;H=12.1;KW,KHB=8.4,8.2;KP=(-10.6,-9.6);CL=(9.9,11.5);YP=[(-13.+5.2*i+.5,-13.+5.2*i+4.7) for i in range(5)];TP=lambda x:13.85-abs(x)/12.25*1.7
AB=(3.80,6.15);YS_=[(s,a,b,*CL) for s in(-1,1) for a,b in YP]+[(1,*YP[k],*AB) for k in(0,2,4)]+[(-1,*YP[k],*AB) for k in(2,4)]      # camlar: (yan, y0, y1, z0, z1). Alt şerit çaprazsız gözlerde; gün ışığı yere huzme düşürür (montaj_sahip/03)
def dis(o,u,L,D_=(),ust=None):      # 1,2 m turkuaz betonarme etek, üstü sac; ust: alınlık yüksekliği
    o=np.array((*o,0.));u=np.array((*u,0.));XK=sorted({0.,L,*[v for d in D_ for v in d[:2]],*np.arange(1.6,L,1.6),*((L/2,) if ust else ())});ZK=sorted({0.,1.2,4.3,7.4,H,*[v for d in D_ for v in d[2:]]})
    for a,b in zip(XK,XK[1:]):
        for z0,z1 in zip(ZK,ZK[1:]):
            if any(d[0]<(a+b)/2<d[1] and d[2]<(z0+z1)/2<d[3] for d in D_): continue
            k=int((a+b)/2/1.6);P=[o+u*x+np.array((0,0,z)) for x,z in((a,z0),(b,z0),(b,z1),(a,z1))]
            if z1<=1.2: q(P,[bol('turkuaz',((x-k*1.6)/1.6)%1.0001,1-z/1.2) for x,z in((a,z0),(b,z0),(b,z1),(a,z1))])
            else: zt=1.2 if z0<4.3 else 4.3 if z0<7.4 else 7.4; zh=3.1 if zt<7 else 4.7;q(P,[bol('blok%d'%(k%2),min(1,(x-k*1.6)/1.6),1-(z-zt)/zh) for x,z in((a,z0),(b,z0),(b,z1),(a,z1))])
        if ust: k=int((a+b)/2/1.6);za,zb=ust(a),ust(b);P=[o+u*x+np.array((0,0,z)) for x,z in((a,H),(b,H),(b,zb),(a,za))];q(P,[bol('blok%d'%(k%2),min(1,(x-k*1.6)/1.6),.5-(z-H)/4.) for x,z in((a,H),(b,H),(b,zb),(a,za))])
W_=X1-X0;us=lambda x:TP(x-W_/2)-.02
dis((X0,Y0),(1,0),W_,[(-KW/2-X0,KW/2-X0,0.,KHB),(KP[0]-X0,KP[1]-X0,0.,2.12)],us);dis((X1,Y0),(0,1),Y1-Y0,[(a-Y0,b-Y0,c,d) for s,a,b,c,d in YS_ if s>0]);dis((X1,Y1),(-1,0),W_,(),us);dis((X0,Y1),(0,-1),Y1-Y0,[(Y1-b,Y1-a,c,d) for s,a,b,c,d in YS_ if s<0])
# çatı: iki eğim, ortada ışıklık boşluğu; saçak, mahya, oluk
SK=1.5
for s in(-1,1):
    for k in range(5):
        a,b=-13.45+5.38*k,-13.45+5.38*(k+1)
        for x0,x1 in((SK,7.),(7.,12.55)): P=[(s*x0,a,TP(x0)),(s*x1,a,TP(x1)),(s*x1,b,TP(x1)),(s*x0,b,TP(x0))];q(P[::-1] if s<0 else P,[bol('cati',*t) for t in((0,0),(0,1),(1,1),(1,0))][::(-1 if s<0 else 1)])
    ku((s*12.52,0,TP(12.5)-.06),(.16,Y1-Y0+.4,.16),'celik',olc=3.);[boru([(s*12.36,y,TP(12.5)-.1),(s*12.36,y,.30),(s*12.62,y,.08)],.06,'celik',8) for y in(-12.9,0.,12.9)];ku((s*SK,0,TP(SK)+.05),(.10,26.9,.12),'celik',olc=3.)
    for y in(Y0-.02,Y1+.02): p=[(s*0.,y,TP(0)),(s*12.5,y,TP(12.5))];boru(p,.07,'turkuaz',6)
for y in(-13.4,13.4): ku((0,y,TP(SK)+.02),(3.0,.10,.16),'celik',olc=3.)
for y in np.arange(-12.,12.1,2.4): boru([(-SK,y,TP(SK)+.03),(0,y,TP(0)+.03),(SK,y,TP(SK)+.03)],.03,'celik',5)
for y in(-7.8,0.,7.8): [tor((s*4.6,y,TP(4.6)-.05),(0,0,1),[(0,.28),(.45,.28),(.46,.42),(.70,.44),(.78,.20),(.79,0)],'celik',18) for s in(-1,1)]
# ön yüz: sürgü rayı, sac korkuluk, tabela, kapı numarası, kasa korumaları; kanatlar iç modelin parçasıdır (açılınca dışarıda durur)
ku((0,Y0-.16,KHB+.42),(KW*2+.4,.30,.12),'turkuaz',olc=2.);ku((0,Y0-.28,KHB+.28),(KW*2+.4,.05,.34),'turkuaz',olc=2.);[ku((s*(KW/2+.13),Y0-.04,KHB/2),(.24,.20,KHB),'sari',olc=2.) for s in(-1,1)];ku((0,Y0-.04,KHB+.10),(KW+.5,.20,.22),'sari',olc=2.)
[tor((s*(KW/2+.62),Y0-.75,0),(0,0,1),[(0,.13),(1.05,.13),(1.12,.08),(1.14,0)],'sari',16) for s in(-1,1)];ku((0,Y0-.10,10.45),(6.6,.06,1.66),'turkuaz',olc=2.);ku((0,Y0-.14,10.45),(6.4,.04,1.54),'dograma',yuz={'-y':'tabela'},pah=0.)
for x in KP: ku((x,Y0+.02,1.06),(.09,.24,2.16),'dograma',olc=1.)
ku((sum(KP)/2,Y0+.02,2.15),(1.12,.24,.09),'dograma',olc=1.);ku((sum(KP)/2,Y0-.55,2.62),(1.7,1.1,.07),'turkuaz',olc=2.);[boru([(x,Y0,3.2),(x,Y0-1.02,2.66)],.012,'celik',6) for x in(-10.8,-9.4)];ku((sum(KP)/2,Y0-1.12,2.86),(1.7,.03,.40),'dograma',yuz={'-y':'yazihane'},pah=0.)
def pnc(a,c,x,CL):
    s=1 if x>0 else -1;[ku((x,u,sum(CL)/2),(.09,.05,CL[1]-CL[0]+.05),'celik',olc=1.) for u in np.linspace(a,c,6)];[ku((x,(a+c)/2,z),(.09,c-a+.06,.05),'celik',olc=1.) for z in(CL[0],sum(CL)/2,CL[1])];ku((x+s*.06,(a+c)/2,CL[0]-.05),(.22,c-a+.2,.06),'celik',olc=1.)
for s_,a,b,c9,d9 in YS_: pnc(a,b,X1-.04 if s_>0 else X0+.04,(c9,d9))
LM=[]
for x in(-3.2,3.2): boru([(x,Y0-.1,9.35),(x,Y0-.80,9.60),(x,Y0-1.25,9.35)],.02,'koyu',6);tor((x,Y0-1.25,9.38),(0,.30,-1),[(0,.03),(.04,.10),(.16,.28),(.165,.275),(.10,.12,'ampul'),(.18,.08,'ampul'),(.19,0,'ampul')],'turkuaz',18);LM.append([x,Y0-1.3,9.1,2.2])
tor((sum(KP)/2,Y0-.18,2.52),(0,0,-1),[(0,.02),(.02,.05),(.07,.13),(.075,.13),(.06,.09,'ampul'),(.075,.05,'ampul'),(.09,0,'ampul')],'koyu',18);LM.append([sum(KP)/2,Y0-.25,2.36,.7])
ku((0,0,-.33),(W_+.10,Y1-Y0+.10,.60),'beton',olc=3.);ku((X1+.16,8.,1.5),(.30,1.1,1.5),'celik',olc=1.);boru([(X1+.10,8.,2.2),(X1+.10,8.,9.)],.05,'celik',8)
yaz('BaEv')
# ön beton: teslim betonunun kenarına (dünya y -822,5) kadar; kot ölçülmüş araziden. Yaw 0: yerel -y dünya +y
AR=(np.fromfile('/home/claude/aether9/Kaynak_Varliklar/Florida/arazi_3km_rampa.r16','<u2').reshape(3025,3025).astype('f')-32768)*15/12800;AR=cv2.blur(AR,(3,3))
def dun(x,y): return YX+x,YY-y
exec(h_[h_.index('def kot(x,y)'):h_.index('YS=-8.25')]);YS=Y0-.05;YE=-(-822.4-YY);NX,NY=10,2
zz=lambda x,y:-.035 if y>YS-.3 else min(-.02,kot(x,y)+.05)
kd=lambda u,v:(-9.2+18.4*u/NX+(-1.2+2.4*u/NX)*(v/NY),YS+(YE-YS)*v/NY)
for v in range(NY):
    for u in range(NX):
        P=[(*map(float,p),zz(*p)) for p in(kd(u,v+1),kd(u+1,v+1),kd(u+1,v),kd(u,v))];ad='avlu' if (u*3+v)%4==1 or u in(3,6) else 'temiz';q(P,[bol(ad,*t) for t in T4])
ku((sum(KP)/2,Y0-.9,-.06),(1.9,1.7,.10),'beton',olc=2.)
yaz('BaYol')
for x in(.05,.95): ku((x,0,1.05),(.10,.05,2.08),'turkuaz')
for z,hh in((.16,.28),(.98,.12),(2.03,.12)): ku((.50,0,z),(.82,.05,hh),'turkuaz')
ku((.50,0,.55),(.75,.022,.54),'turkuaz',pah=.006);ku((.50,0,1.52),(.75,.022,.92),'turkuaz',pah=.006);[tor((.91,s*.03,1.0),(0,s,0),[(0,.026),(.03,.012),(.05,.026),(.07,0)],'celik',12) for s in(-1,1)];yaz('BaKapi')
for s_,a,b,c9,d9 in YS_: x9=X1-.02 if s_>0 else X0+.02;a,b=(a,b) if s_>0 else (b,a);q([(x9,a,c9),(x9,b,c9),(x9,b,d9),(x9,a,d9)],[(0,1),(1,1),(1,0),(0,0)])
for s in(-1,1): P=[(0,-13.4,TP(0)),(s*SK,-13.4,TP(SK)),(s*SK,13.4,TP(SK)),(0,13.4,TP(0))];q(P if s>0 else P[::-1],[(0,1),(1,1),(1,0),(0,0)])
yaz('BaCam');json.dump(LM,open(K+'lamba.json','w'));json.dump({'BaEv':['BaYol'],'BaYol':['BaEv'],'BaKapi':[]},open(K+'komsu.json','w'))
json.dump({'Bay3':dict(klasor='Bay3',doku='T_FL_Ba',dis=['BaEv','BaYol','BaKapi'],ic='BA',sinif='A9Bay',kapi=dict(model='BaKapi',m=[KP[0],Y0+.10,0.],aci=-100.),x=YX,y=YY,z=YZ,yaw=0.,cam='BaCam',yansi=dict(kutu=[-12.,-13.,0.,12.,13.,12.],yer=[0.,-2.,2.2],kabart=.7,mat=.35,asin='va=.80*pow(saturate(va/.87),1.35);vk.rgb=pow(saturate(vk.rgb),1.12);',ek='float q9=dot(l,float3(.3,.59,.11));l*=.58*pow(max(q9,.02)/2.,.55);'))},open(K+'yer.json','w'),indent=1)
print('kot',[round(kot(x,y),2) for x,y in((-12,-13),(12,-13),(-12,13),(12,13),(0,0),(0,YE))],'on beton boyu',round(YS-YE,2))
