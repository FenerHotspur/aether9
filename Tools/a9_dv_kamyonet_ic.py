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
ze=oku_('zemin')[20:235,30:225];renk=np.float32((78,92,90));bz=dose(ze,1024,512);bz=bz/bz.mean((0,1))*renk;bz=bz+(bz-cv2.GaussianBlur(bz,(0,0),30))*.15;by=dose(oku_('boya')[0:110,20:260],700,300);by=by/by.mean((0,1))*renk;by=by*.55+cv2.GaussianBlur(by,(0,0),24)*.45
ikoy('i_boya',by,1004,334,pg(by,128));hs=oku_('hasir')[60:230,20:360];hs=np.concatenate([hs,hs[:,::-1]],1);ikoy('i_hasir',hs*1.25,1004,638,215)
# zemin: preslenmiş oluklar, ayak yerinde kir ve sürtünme
zt=bz.copy();H_,W_=zt.shape[:2];yy,xx=np.mgrid[:H_,:W_].astype('f')
for c in range(10):
    x=60+c*100
    if 400<x<620: continue
    d=np.hypot(np.maximum(np.abs(yy-H_*.5)-150,0),xx-x);zt*=(1-.34*np.exp(-((d-20)/6)**2)*np.where(xx<x,1,-.6))[...,None];zt*=(1-.10*(d<18))[...,None]
kir=np.clip(g(H_,W_,26)*.5+.35-np.abs(yy/H_-.5)*.3,0,1)[...,None]*.55;zt=zt*(1-kir)+np.float32((46,58,72))*kir;ikoy('i_zemin',zt,0,874,pg(zt,150))
# göğüs: resmin kendisi (1,77 x 0,27 m), üstünde krem kadranlar. DIAL: ad, y, z, yarıçap; ibrelerin oyundaki yeri aynı sayılardandır (A9ExpeditionWalk.cpp Rides[3])
GZ0,GZ1=.796,1.066;gg=oku_('gogus');ikoy('i_gogus',gg*1.12,0,1390,pg(gg,120))
DIAL=(('hiz',.511,.9386,.074),('yakit',.658,.983,.044),('isi',.362,.983,.044),('yag',.650,.885,.044),('amper',.365,.886,.044))
kd=np.concatenate([cv2.resize(oku_('k_'+ad)[22:422,22:422],(330,330),interpolation=cv2.INTER_AREA) for ad,*_ in DIAL[:1]],1);ikoy('i_k_hiz',kd,1540,0,84)
for n_,(ad,*_) in enumerate(DIAL[1:]): ikoy('i_k_'+ad,cv2.resize(oku_('k_'+ad)[22:422,22:422],(210,210),interpolation=cv2.INTER_AREA),1620+212*(n_%2),1390+212*(n_//2),84)
# telsiz yüzü, göbek, düz renkler
rd_=oku_('telsiz');ikoy('i_radyo',rd_*1.1,0,1646,pg(rd_,110));gb=oku_('gobek');ikoy('i_gobek',gb*1.05,484,1646,80)
for i,(ad,c,al) in enumerate((('i_siyah',(24,25,26),78),('i_lastik',(30,32,34),205),('i_krom',(140,146,146),62),('i_celik',(96,102,104),96),('i_pedal',(80,86,88),88),('i_mat',(24,30,34),225),('i_kemik',(176,190,196),110),('i_yesil',(70,86,80),120),('i_kablo',(18,18,20),150))):
    t=np.float32(c)[None,None]*(1+.06*g(120,140,9)+.04*g(120,140,1.2))[...,None];k_=np.clip(g(120,140,3)-1.9,0,1)[...,None];t=t*(1-k_)+np.float32((40,58,84))*k_ if ad in('i_celik','i_krom','i_pedal','i_yesil') else t+18*k_;ikoy(ad,t,(i%5)*146+744,1646+124*(i//5),al)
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
    P=[(-.655,1.098),(-.800,1.102),(-.858,1.094),(-.884,1.070),(-.890,1.046),(-.886,.812),(-.868,.792),(-.800,.788),(-.655,.830)];m=len(P);V=[(x,y,z) for y in(.885,-.885) for x,z in P];o=nes('gogus',V,[(i,(i+1)%m,m+(i+1)%m,m+i) for i in range(m)]+[tuple(range(m)),tuple(range(m,2*m))],'i_gogus');pah(o,.008,3,.3)
    ip(o,lambda c,n:('i_gogus',.5-c.y/1.77,(GZ1-c.z)/(GZ1-GZ0)) if n.x<-.70 else ('i_boya',.5-c.y/1.8,(-.65-c.x)*2.5))
    for ad,y,z,r in DIAL:
        ip(don((-.888,y,z),'x',[(r*1.0,.004),(r*1.0,-.0022)],'i_k_'+ad,36),lambda c,n,y=y,z=z,r=r,ad=ad:('i_k_'+ad,.5-(c.y-y)/r*.485,.5-(c.z-z)/r*.485))
        ip(don((-.888,y,z),'x',[(r*1.00,.002),(r*1.03,.002),(r*1.04,-.007),(r*1.0,-.0125),(r*.93,-.0095),(r*.92,-.002)],'i_krom',36,True))
    # boru biçimli düğmeler resimde yassı kalmasın: aynı yerlerinden öne çıkarlar
    PX=lambda u,v:(.885-u/1600*1.77,GZ1-v/250*(GZ1-GZ0))
    for u,v in((573,79),(724,74),(728,170),(908,171)): y,z=PX(u,v);ip(don((-.888,y,z),'x',[(.012,.0),(.010,-.012),(.0165,-.014),(.0175,-.024),(.013,-.028),(.002,-.0265)],'i_siyah',18))
    for u,v,dy_,dz in((112,80,.0,-.030),(800,72,-.024,-.004),(886,73,-.020,-.014),(802,166,-.012,0)): y,z=PX(u,v);ip(don((-.888,y,z),'x',[(.011,0),(.011,-.005),(.006,-.008)],'i_krom',14));ip(yol([(-.892,y,z),(-.905,y+dy_*.5,z+dz*.5),(-.920,y+dy_,z+dz)],.0045,'i_krom',False))
    y,z=PX(113,168);ip(don((-.888,y,z),'x',[(.018,0),(.018,-.008),(.013,-.014),(.013,-.024),(.002,-.026)],'i_krom',18));y,z=PX(1343,62);ip(don((-.888,y,z),'x',[(.015,0),(.014,-.007),(.008,-.010)],'i_krom',16))
    ip(kutu((-.845,-.03,.742),(.18,.262,.086),'i_celik',.006),lambda c,n:('i_radyo',.5-(c.y+.03)/.262,.5-(c.z-.742)/.086) if n.x<-.8 else ('i_celik',.5,.5));[ip(kutu((-.86,-.03+s*.138,.785),(.05,.006,.10),'i_celik',.002)) for s in(1,-1)]
    ip(don((-.935,-.142,.763),'x',[(.018,0),(.018,-.014),(.015,-.020)],'i_krom',18));[ip(don((-.935,y,.716),'x',[(.010,0),(.010,-.010),(.008,-.015)],'i_krom',14)) for y in(.034,-.024,-.082)]
    # mikrofon: askıda; kıvrımlı kablo telsize iner
    ip(kutu((-.892,-.295,.975),(.010,.060,.060),'i_celik',.004));ip(pah(kutu((-.912,-.300,.915),(.036,.066,.112),'i_siyah',0),.012,3,.7));[ip(kutu((-.9315,-.300,.930+.008*i),(.003,.044,.0034),'i_celik',0)) for i in range(5)];ip(kutu((-.9315,-.300,.876),(.003,.026,.008),'i_kemik',0))
    CB=[];N_=30*8
    for i in range(N_+1):
        t=i/N_;y=-.300+.375*t-.05*math.sin(math.pi*t);z=.858-.150*t-.235*math.sin(math.pi*min(t*1.02,1))**1.0;x=-.915-.018*math.sin(math.pi*t);q=2*math.pi*i/8;r=.0115*min(1,8*t,8*(1-t));CB.append((x+r*math.cos(q),y,z+r*math.sin(q)))
    ip(yol(CB,.0034,'i_kablo',False,5))
    ip(yol([(-.99,.42,.935),(-.80,.42,.820),(-.66,.42,.735)],.034,'i_boya',False,18));ip(pah(kutu((-.880,.42,.868),(.10,.085,.075),'i_boya',0,CO(.52)),.012,3,.7))
    ip(yol([(-.905,.385,.880),(-.930,.31,.905),(-.945,.245,.925)],.0055,'i_krom',False));ip(yol([(-.944,.250,.924),(-.955,.205,.938)],.0105,'i_siyah',False,10));ip(kutu((-.84,.66,.772),(.10,.05,.018),'i_siyah',.006))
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
