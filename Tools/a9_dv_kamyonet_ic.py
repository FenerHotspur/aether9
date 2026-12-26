# Kamyonetin içi: a9_dv_kamyonet.py çalıştırır (gövde kurulduktan sonra, UV'den önce). Sahibin 26 Aralık 11:09 resimleri: kabin, zemin-vites-pedal, koltuk, direksiyon.
# Deri, boya, pas ve göbek resimden alınmış yüzeylerdir (a9_km_parca.py). Kadran yazıları resimde bozuktu, yeniden çizildi; ibreler oyunda gerçek değeri gösterir. -> T_DV_KamyonetIc.png, SM_DV_{Kabin4,Direksiyon4,Vites4}.fbx
KP=K+'kamyonet/';oku_=lambda n:cv2.imread(KP+n+'.png').astype('f');IA=np.zeros((2048,2048,4),'uint8');IA[:]=(80,94,90,150);IY={}
def ikoy(ad,t,x,y,a): h,w=t.shape[:2];IA[y:y+h,x:x+w,:3]=np.clip(t,0,255);IA[y:y+h,x:x+w,3]=np.clip(a if np.isscalar(a) else a,0,255);IY[ad]=(x,y,w,h)
def pg(t,k): m=t.mean(2);return np.clip(k-(m-m.mean())*.9,62,235)               # parlak yer resimde de parlaktır
sr=oku_('sirt');ot=oku_('oturak');o2=np.concatenate([sr[250:440],sr[250:440][::-1]],0)      # oturak: sırtlığın aynı derisi, düz dikişli (resimdeki oturak bakıştan bükük geliyordu)
ikoy('i_sirt',sr*1.10,0,0,pg(sr,118));ikoy('i_oturak',cv2.resize(o2,(1000,300))*1.02,0,464,pg(cv2.resize(o2,(1000,300)),112));on=oku_('on')[8:];ikoy('i_on',on*1.5,0,768,pg(on,110))
de=oku_('deri')[60:390,16:240];de=np.concatenate([de,de[:,::-1]],1);ikoy('i_deri',de*.86,1004,0,pg(de,112))
def dose(p,W,H,y=.35):                                                          # küçük resim yamasından dikişsiz büyük yüzey: rastgele yer, yumuşak kenar; ışık düzleştirilir
    p=p/(cv2.GaussianBlur(p,(0,0),40)+1)*p.mean((0,1));h,w=p.shape[:2];T=np.zeros((H,W,3),'f');S=np.zeros((H,W,1),'f');yy=np.minimum(np.arange(h),np.arange(h)[::-1])/(h*y);xx=np.minimum(np.arange(w),np.arange(w)[::-1])/(w*y);m=(np.clip(yy,0,1)[:,None]*np.clip(xx,0,1)[None]+1e-4)[...,None]
    for _ in range(int(9*W*H/(w*h))+6):
        x,yq=int(rg.integers(-w//2,W-w//2)),int(rg.integers(-h//2,H-h//2));q=p[::int(rg.choice([1,-1])),::int(rg.choice([1,-1]))];x0,y0=max(x,0),max(yq,0);x1,y1=min(x+w,W),min(yq+h,H);c=(slice(y0-yq,y1-yq),slice(x0-x,x1-x));T[y0:y1,x0:x1]+=q[c]*m[c]**2;S[y0:y1,x0:x1]+=m[c]**2
    return T/S
ze=oku_('zemin')[20:235,30:225];renk=np.float32((74,90,84));bz=dose(ze,1024,512);bz=bz/bz.mean((0,1))*renk;bz=bz+(bz-cv2.GaussianBlur(bz,(0,0),30))*.7;by=dose(oku_('boya')[0:110,20:260],700,300);by=by/by.mean((0,1))*renk;by=by+(by-cv2.GaussianBlur(by,(0,0),24))*.9
ikoy('i_boya',by,1004,334,pg(by,128));hs=oku_('hasir')[60:230,20:360];hs=np.concatenate([hs,hs[:,::-1]],1);ikoy('i_hasir',hs*1.25,1004,638,215)
# zemin: preslenmiş oluklar, ayak yerinde kir ve sürtünme
zt=bz.copy();H_,W_=zt.shape[:2];yy,xx=np.mgrid[:H_,:W_].astype('f')
for c in range(10):
    x=60+c*100
    if 400<x<620: continue
    d=np.hypot(np.maximum(np.abs(yy-H_*.5)-150,0),xx-x);zt*=(1-.34*np.exp(-((d-20)/6)**2)*np.where(xx<x,1,-.6))[...,None];zt*=(1-.10*(d<18))[...,None]
kir=np.clip(g(H_,W_,26)*.5+.35-np.abs(yy/H_-.5)*.3,0,1)[...,None]*.55;zt=zt*(1-kir)+np.float32((46,58,72))*kir;ikoy('i_zemin',zt,0,874,pg(zt,150))
# göğüs: 1,77 m x 0,232 m
GW,GH=1600,210;gg=cv2.resize(np.concatenate([by,by[:,::-1]],1),(GW,GH)).copy();ga=np.full((GH,GW),120.,'f');GX=lambda y:(.885-y)/1.77*GW;GZ=lambda z:(1.062-z)/.232*GH
DIAL=(('MPH',.40,.948,.066),('FUEL',.690,1.003,.036),('TEMP',.200,1.003,.036),('OIL',.690,.893,.036),('AMPS',.200,.893,.036))
im=Image.fromarray(np.uint8(np.clip(gg,0,255)));Q=3;im=im.resize((GW*Q,GH*Q),Image.LANCZOS);d=ImageDraw.Draw(im);KY=(34,42,40);AC=(116,134,128)
def cer(y0,y1,z0,z1,r=9):
    b=[GX(y0)*Q,GZ(z1)*Q,GX(y1)*Q,GZ(z0)*Q];d.rounded_rectangle([b[0]+4,b[1]+4,b[2]+4,b[3]+4],r*Q,outline=AC,width=4);d.rounded_rectangle(b,r*Q,outline=KY,width=6)
def vida(y,z): x,q=GX(y)*Q,GZ(z)*Q;d.ellipse([x-15,q-15,x+15,q+15],fill=(120,128,126),outline=(30,34,34),width=3);d.line([x-9,q-6,x+9,q+6],fill=(24,26,26),width=4)
def etk_(s,y,z,w=.074): x,q=GX(y)*Q,GZ(z)*Q;e=w/1.77*GW*Q/2;d.rectangle([x-e,q-19,x+e,q+19],fill=(26,28,28),outline=(90,98,94),width=2);d.text((x,q),s,font=F_(34),fill=(206,214,208),anchor='mm')
cer(.815,.075,.848,1.048);[vida(y,z) for y in(.795,.095) for z in(.862,1.034)];cer(-.33,-.82,.856,1.046,14);[vida(y,z) for y in(-.02,-.29) for z in(.862,1.034)]
for s,y,z in(('CHOKE',.782,1.012),('LIGHTS',.782,.948),('WIPERS',.782,.884) ,('HEATER',-.06,1.022),('FAN',-.16,1.022),('BEACON',-.26,1.022)): etk_(s,y,z)
x,q=GX(-.155)*Q,GZ(.905)*Q;d.rectangle([x-270,q-44,x+270,q+44],fill=(26,28,28),outline=(110,118,112),width=3);d.text((x,q-16),'SPACEFLIGHT OPERATIONS',font=F_(38),fill=(206,214,208),anchor='mm');d.text((x,q+22),'VEHICLE 08.  RETURN KEYS TO ROSA.',font=F_(28),fill=(206,214,208),anchor='mm')
def kad(ad,y,z,r):
    cx,cy,R_=GX(y)*Q,GZ(z)*Q,r/1.77*GW*Q;ky=(GH/.232)/(GW/1.77);buy=ad=='MPH';N_=9 if buy else 5;A0,A1=(-135,135) if buy else (-60,60);T0=[str(10*i) for i in range(9)] if buy else {'FUEL':['E','','½','','F'],'TEMP':['C','','','','H'],'OIL':['0','','30','','60'],'AMPS':['-','','0','','+']}[ad]
    P=lambda a,k:(cx+R_*k*math.sin(math.radians(a)),cy-R_*k*ky*math.cos(math.radians(a)));d.ellipse([cx-R_,cy-R_*ky,cx+R_,cy+R_*ky],fill=(20,22,22))
    for i in range((N_-1)*(5 if buy else 2)+1): a=A0+(A1-A0)*i/((N_-1)*(5 if buy else 2));b=i%(5 if buy else 2)==0;d.line([P(a,.95),P(a,.80 if b else .88)],fill=(206,222,226),width=6 if b else 3)
    for i,t in enumerate(T0): d.text(P(A0+(A1-A0)*i/(N_-1),.62 if buy else .60),t,font=F_(46 if buy else 34),fill=(206,222,226),anchor='mm')
    d.text((cx,cy+R_*ky*(.40 if buy else .42)),ad,font=F_(34 if buy else 28),fill=(180,196,200),anchor='mm')
    if buy: d.rectangle([cx-62,cy+R_*ky*.56,cx+62,cy+R_*ky*.56+38],fill=(10,10,10),outline=(120,124,120),width=2);d.text((cx,cy+R_*ky*.56+19),'48 217',font=F_(34),fill=(214,220,216),anchor='mm')
[kad(*t) for t in DIAL]
gg=np.asarray(im.resize((GW,GH),Image.LANCZOS)).astype('f');gg=gg*(1+.05*g(GH,GW,1.1))[...,None]
for _ in range(26):                                                            # kenarda dökülmüş boya
    x,y=int(rg.integers(0,GW)),int(rg.choice([rg.integers(0,16),rg.integers(GH-16,GH)]));cv2.ellipse(gg,(x,y),(int(rg.integers(3,14)),int(rg.integers(2,6))),float(rg.uniform(-20,20)),0,360,(44,62,92),-1,cv2.LINE_AA)
ikoy('i_gogus',gg,0,1390,ga)
# telsiz yüzü, göbek, düz renkler
im=Image.new('RGB',(960,300),(96,104,104));d=ImageDraw.Draw(im);d.rectangle([4,4,955,295],outline=(40,44,44),width=6);d.rounded_rectangle([250,40,710,170],10,fill=(60,140,236),outline=(30,34,34),width=6);[d.line([270+42*i,120 if i%5 else 96,270+42*i,150],fill=(20,34,70),width=4) for i in range(11)]
for i,s in enumerate(('55','70','90','120','160')): d.text((290+96*i,74),s,font=F_(40),fill=(16,30,64),anchor='mm')
d.line([520,46,520,164],fill=(20,20,150),width=6);d.text((480,206),'CAPE HALCYON  BASE RADIO',font=F_(36),fill=(24,28,28),anchor='mm');ikoy('i_radyo',np.asarray(im.resize((480,150),Image.LANCZOS)).astype('f'),0,1604,90)
gb=oku_('gobek');ikoy('i_gobek',gb*1.05,484,1604,80)
for i,(ad,c,al) in enumerate((('i_siyah',(24,25,26),78),('i_lastik',(30,32,34),205),('i_krom',(140,146,146),62),('i_celik',(96,102,104),96),('i_pedal',(80,86,88),88),('i_mat',(24,30,34),225),('i_kemik',(176,190,196),110),('i_yesil',(70,86,80),120),('i_kablo',(18,18,20),150))):
    t=np.float32(c)[None,None]*(1+.06*g(120,140,9)+.04*g(120,140,1.2))[...,None];k_=np.clip(g(120,140,3)-1.9,0,1)[...,None];t=t*(1-k_)+np.float32((40,58,84))*k_ if ad in('i_celik','i_krom','i_pedal','i_yesil') else t+18*k_;ikoy(ad,t,(i%8)*146+744 if i<8 else 744,1604 if i<8 else 1728,al)
assert (max(v[0]+v[2] for v in IY.values())<=2048 and max(v[1]+v[3] for v in IY.values())<=2048),IY
cv2.imwrite(K+'T_DV_KamyonetIc.png',IA);ibol=lambda ad,a_,b_:(lambda x,y,w,h:((x+2+min(max(a_,0),1)*(w-4))/2048,1-(y+2+min(max(b_,0),1)*(h-4))/2048))(*IY[ad]);IC=bpy.data.materials.new('DV_KamyonetIc');HR={}
def ip(o,h=None,etk=''):
    o['ic']=etk or 'sabit'
    if h: HR[o.name]=h
    return o
CO,SO=lambda d:np.array([[math.cos(d),0,math.sin(d)],[0,1,0],[-math.sin(d),0,math.cos(d)]]),None
# ---- içi boşalt: kabin sac kalınlığında kalır, gövdenin kapı bölümü oyulur
def oyuk():
    k=kule([(.98,.045,.07),(1.40,.045,.07),(1.700,.050,.08),(1.735,.10,.10)],'boya');oy(kb,k);oy(go,kutu((-1.195,0,.90),(1.06,1.790,.90),'boya',0))
# ---- parçalar
def taban():
    ip(kutu((-1.24,0,.475),(1.00,1.80,.03),'i_zemin',0),lambda c,n:('i_zemin',.5-c.y/1.8,(-.62-c.x)/1.15));ip(nes('ayak',[(-.76,.90,.488),(-.76,-.90,.488),(-.655,-.90,.70),(-.655,.90,.70),(-.655,-.90,1.05),(-.655,.90,1.05)],[(0,1,2,3),(3,2,4,5)],'i_zemin'),lambda c,n:('i_zemin',.5-c.y/1.8,(1.05-c.z)*.45))
    ip(pah(kutu((-1.00,0,.545),(.72,.44,.15),'i_zemin',0),.055,4,.7),lambda c,n:('i_boya',.5-c.y/.9,(-.6-c.x)/.9));[ip(kutu((-1.03,s*.52,.494),(.46,.56,.010),'i_hasir',.003),lambda c,n:('i_hasir',.5+(c.x+1.03)/.46,.5-(abs(c.y)-.52)/.56)) for s in(1,-1)]
    ip(nes('arka',[(-1.735,.88,.48),(-1.735,-.88,.48),(-1.735,-.88,1.12),(-1.735,.88,1.12)],[(0,1,2,3)],'i_boya'));[ip(kutu((-1.19,s*.885,.80),(1.05,.012,.62),'i_boya',0),lambda c,n:('i_boya',(-.66-c.x)/1.06,(1.11-c.z)/.62)) for s in(1,-1)]
def gogus():
    P=[(-.655,1.092),(-.800,1.094),(-.862,1.084),(-.889,1.056),(-.886,.850),(-.868,.830),(-.800,.826),(-.655,.850)];m=len(P);V=[(x,y,z) for y in(.885,-.885) for x,z in P];o=nes('gogus',V,[(i,(i+1)%m,m+(i+1)%m,m+i) for i in range(m)]+[tuple(range(m)),tuple(range(m,2*m))],'i_gogus');pah(o,.010,3,.3)
    ip(o,lambda c,n:('i_gogus',.5-c.y/1.77,(1.062-c.z)/.232) if n.x<-.75 else ('i_boya',.5-c.y/1.8,(-.65-c.x)*2.5))
    for ad,y,z,r in DIAL: ip(don((-.888,y,z),'x',[(r*1.00,.002),(r*1.10,.002),(r*1.12,-.007),(r*1.06,-.012),(r*.99,-.008)],'i_krom',32,True))
    for y,z in((.782,.985),(.782,.921),(.782,.858+.006),(-.06,.994),(-.16,.994)): ip(don((-.888,y,z-.004),'x',[(.013,.0),(.013,-.006),(.009,-.010),(.011,-.026),(.008,-.030)],'i_siyah',14))
    ip(don((-.888,-.26,.990),'x',[(.012,0),(.012,-.006),(.004,-.008),(.0035,-.030),(.006,-.034),(.004,-.038)],'i_krom',12));ip(don((-.889,-.575,1.028),'x',[(.013,0),(.013,-.006),(.009,-.010)],'i_krom',14));[ip(don((-.888,y,1.036),'x',[(.007,0),(.007,-.004),(.003,-.007)],'i_krom',10)) for y in(.545,.255)]
    ip(kutu((-.845,-.02,.783),(.17,.250,.078),'i_celik',.006),lambda c,n:('i_radyo',.5-(c.y+.02)/.250,.5-(c.z-.783)/.078) if n.x<-.8 else ('i_celik',.5,.5));[ip(don((-.930,y,.768),'x',[(.013,0),(.013,-.010),(.010,-.016)],'i_krom',14)) for y in(.080,-.120)]
    ip(kutu((-.905,-.300,.930),(.032,.062,.100),'i_siyah',.010));[ip(kutu((-.922,-.300,.945+.009*i),(.003,.042,.0035),'i_celik',0)) for i in range(4)];ip(kutu((-.888,-.300,.975),(.012,.05,.04),'i_celik',.003))
    ip(yol([(-.905+.013*math.cos(t),-.300+.10*max((t-60)/28,0)**1.5+.013*math.sin(t),.880-.17*math.sin(min(t/88,1)*math.pi*.72)-.0) for t in np.arange(0,88,.7)],.0040,'i_kablo',False,5))
    ip(yol([(-.99,.42,.935),(-.80,.42,.835),(-.66,.42,.762)],.032,'i_yesil',False,16));ip(yol([(-.945,.455,.920),(-.955,.56,.955)],.0050,'i_krom',False));ip(don((-.955,.560,.955),'y',[(.006,-.004),(.010,.012),(.010,.036),(.007,.042)],'i_siyah',12));ip(kutu((-.84,.66,.808),(.10,.05,.018),'i_siyah',.006))
def pedal():
    for y,w,h in((.66,.075,.062),(.47,.075,.062)): ip(yol([(-.665,y,.80),(-.72,y,.74),(-.755,y,.66),(-.800,y,.615)],.008,'i_celik',False));ip(kutu((-.806,y,.612),(.016,w,h),'i_pedal',.007,CO(.55)));[ip(kutu((-.806-.0085*math.cos(.55),y+w*(i-2)/6,.612+.0085*math.sin(.55)),(.003,.005,h*.7),'i_lastik',0,CO(.55))) for i in range(5)]
    ip(kutu((-.775,.295,.585),(.012,.052,.150),'i_lastik',.005,CO(.62)))
def korukler(): [ip(don((-1.10,0,.612+z),'z',[(r-.014,0),(r,.006),(r-.012,.015)],'i_lastik',20)) for z,r in((.004,.082),(.018,.070),(.032,.058),(.046,.046),(.060,.034))];ip(don((-1.10,0,.610),'z',[(.098,0),(.098,.006),(.092,.008)],'i_celik',24))
def koltuk():
    c=pah(kutu((-1.475,0,.735),(.53,1.70,.18),'i_oturak',0),.055,5,.7);ip(c,lambda c,n:('i_oturak',.5+c.y/1.72,(-1.21-c.x)*-1/.53*-1) if n.z>.72 else ('i_on',.5+c.y/1.72,(.825-c.z)/.18) if n.x>.45 else ('i_deri',abs(c.x+1.475)*1.8,(.825-c.z)/.2))
    R_=CO(-.20);b=kutu((-1.675,0,1.03),(.125,1.70,.52),'i_sirt',0,R_);pah(b,.050,5,.7);ip(b,lambda c,n:('i_sirt',.5+c.y/1.70,(1.290-c.z)/.52) if n.x>.35 else ('i_deri',(c.y%1.)*.9,(1.29-c.z)/.52))
    ip(kutu((-1.475,0,.625),(.50,1.62,.055),'i_yesil',.010));[ip(kutu((-1.475,s*.60,.55),(.40,.05,.12),'i_yesil',.006)) for s in(1,-1)]
    for y in(.12,-.30): ip(kutu((-1.45,y,.834),(.050,.034,.016),'i_celik',.004,CO(.1)));ip(yol([(-1.60,y,.842),(-1.52,y+.01,.835),(-1.455,y,.834)],.010,'i_mat',False,4))
def kapi():
    for s in(1,-1):
        Y=s*.878
        for x0,x1,z0,z1 in((-.74,-1.62,.80,1.02),(-.74,-1.62,.53,.76)): ip(yol([(x,Y,z) for x,z in yuv([(x0,z0),(x0,z1),(x1,z1),(x1,z0)],.05)],.0055,'i_yesil',True,6))
        [ip(don((x,Y,1.055),'y',[(.008,-.002),(.008,.003),(.004,.005)] if s<0 else [(.008,.002),(.008,-.003),(.004,-.005)],'i_krom',10)) for x in(-.78,-1.05,-1.32,-1.60)]
        i_=-s;don_=lambda x,z,P,ad,n=16:ip(don((x,Y,z),'y',[(r,i_*t) for r,t in P],ad,n))
        don_(-.90,.945,((.026,0),(.026,.008),(.018,.020),(.010,.030)),'i_krom',20);ip(yol([(-.90,Y+i_*.026,.945),(-.955,Y+i_*.036,.915),(-1.00,Y+i_*.038,.895)],.0065,'i_krom',False));don_(-1.00,.895,((.007,.030),(.013,.036),(.013,.066),(.009,.072)),'i_siyah')          # cam kolu
        don_(-1.12,.960,((.024,0),(.024,.010),(.014,.022)),'i_krom',20);ip(yol([(-1.12,Y+i_*.022,.960),(-1.17,Y+i_*.032,.963),(-1.235,Y+i_*.028,.958)],.0070,'i_krom',False))                                                                       # kapı kolu
        ip(pah(kutu((-1.44,Y+i_*.026,.895),(.24,.050,.050),'i_yesil',0),.020,4,.7))
        ip(yol([(x,s*(kab(z)[2]-.047),z) for x,z in yuv(YC,.07)],.012,'i_mat'))
    ip(yol([(kab(z)[0]-.049-(max(abs(y)-(kab(z)[2]-.12),0)**2)*4.,y,z) for y,z in yuv(OC,.09)],.014,'i_mat'));ip(yol([(kab(z)[1]+.047,y,z) for y,z in yuv(AC,.07)],.012,'i_mat'))
    for s in(1,-1): ip(kutu((-1.055,s*.40,1.672),(.165,.54,.016),'i_boya',.006,CO(.16)));ip(yol([(-.985,s*.12,1.672),(-.985,s*.70,1.672)],.005,'i_celik',False))
    ip(yol([(-.975,0,1.70),(-.995,0,1.635)],.006,'i_celik',False));ip(kutu((-1.000,0,1.605),(.028,.215,.062),'i_mat',.012));ip(kutu((-1.0145,0,1.605),(.002,.196,.048),'i_krom',0));ip(don((-1.32,0,1.728),'z',[(.055,0),(.052,-.014),(.040,-.022),(.01,-.026)],'i_kemik',20))
def direksiyon(k=(0,0,0),etk='tekli'):                                          # sıfırda; tekerlek y-z düzleminde, sürücü -X'te
    L=[];a=lambda o,h=None:L.append(ip(o,h,etk));a(yol([(0,.205*math.sin(t),.205*math.cos(t)) for t in np.linspace(0,2*math.pi,49)[:-1]],.0135,'i_siyah',True,10))
    [a(don((.0,.205*math.sin(t)*.955,.205*math.cos(t)*.955),'x',[(.0055,-.010),(.0055,.010)],'i_siyah',6)) for t in np.linspace(0,2*math.pi,41)[:-1]]
    for t in(math.radians(-62),math.radians(62),math.pi):
        u=np.array((0,math.sin(t),math.cos(t)));v=np.array((0,math.cos(t),-math.sin(t)));P=lambda r,w,x:tuple(np.array((x,0,0))+u*r+v*w)
        for s in(1,-1): V=[P(r,s*w,x) for x in(-.004,.004) for r,w in((.045,.008),(.045,.026),(.178,.017),(.178,.006))];a(nes('kol',V,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'i_celik'))
        for r0,r1 in((.040,.062),(.160,.196)): V=[P(r,w,x) for x in((-.006,.006) if r0>.1 else (-.0045,.0045)) for r,w in((r0,-.026 if r0<.1 else -.018),(r0,.026 if r0<.1 else .018),(r1,.022),(r1,-.022))];a(nes('uc',V,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'i_siyah' if r0>.1 else 'i_celik'))
    a(don((0,0,0),'x',[(.036,.050),(.052,.030),(.052,-.012),(.046,-.024),(.040,-.026)],'i_siyah',28));a(don((0,0,0),'x',[(.040,-.024),(.040,-.030),(.034,-.033),(.004,-.036)],'i_gobek',28),lambda c,n:('i_gobek',.5-c.y/.094,.5-c.z/.094))
    return L
def vites(etk='tekli'):
    L=[ip(yol([(0,0,.12),(-.006,0,.20),(-.030,0,.30),(-.066,0,.40)],.0085,'i_celik',False,10),None,etk),ip(don((-.070,0,.405),'z',[(.010,-.012),(.016,.0),(.027,.018),(.029,.032),(.024,.046),(.012,.053),(.002,.054)],'i_siyah',22),None,etk)];return L
