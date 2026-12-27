# MAY'ın açılan parçaları: iki kapı, kaputun iki yan kapağı ve altındaki motor. a9_may.py içinden çalışır (aynı eksen, aynı doku). Çizgiler yan görünüş resminden okundu.
# Parçalar aracın ekseninde kalır (boya haritası yerel konumu okur); oyun onları menteşe çizgisi çevresinde döndürür (A9ExpeditionMayDoors.cpp).
KP=yuv([(-.568,1.030),(-1.478,1.030),(-1.478,2.470),(-1.405,2.535),(-.850,2.530),(-.775,2.500),(-.568,1.975)],.045,4)      # kapı: ön dikme camla yatar
HP=yuv([(.525,1.795),(.525,1.700),(.440,1.462),(-.280,1.455),(-.332,1.560),(-.332,1.795)],.05,4)                             # kaput yan kapağı: üstten menteşeli
def sik(P,d=.09): return [tuple(np.array(a)+(np.array(b)-np.array(a))*t) for a,b in zip(P,P[1:]+P[:1]) for t in np.linspace(0,1,max(1,int(np.linalg.norm(np.array(b)-np.array(a))/d))+1)[:-1]]
KP=sik(KP);HP=sik(HP,.12)
GRUP={};MOT=[]
def buyut(P,d): c=np.mean(np.array(P),0);return [tuple(np.array(p)+(np.array(p)-c)/np.linalg.norm(np.array(p)-c)*d) for p in P]
def kopya(o): k=o.copy();k.data=o.data.copy();sc.collection.objects.link(k);k['renk']=o['renk'];PAR.append(k);return k
wy=lambda z:.96 if z<1.86 else float(wo_(z))
kap_=[o for o in PAR if o['renk']=='boya' and o.name[:1]=='g' and max(v.co.x for v in o.data.vertices)<.68 and min(v.co.x for v in o.data.vertices)<-.55 and max(abs(v.co.y) for v in o.data.vertices)>.9][0]
b=bmesh.new();b.from_mesh(kap_.data);bmesh.ops.delete(b,geom=[f for f in b.faces if (abs(f.normal.z)>.9 and f.calc_center_median().z<1.40) or (f.normal.x<-.9 and f.calc_center_median().x<-.5)],context='FACES');b.to_mesh(kap_.data);b.free()      # kaputun altı açıktır
m=kap_.modifiers.new('s','SOLIDIFY');m.thickness=.010;m.offset=-1;uyg(kap_)
KABS=[KAB]
for s in(1,-1):
    a_,b_=sorted((s*.72,s*1.12));k=kopya(KAB);oy(k,prizma(KP,'y',a_,b_),'INTERSECT');oy(KAB,prizma(buyut(KP,.006),'y',a_,b_));KABS.append(k);GRUP[k.name]=('Kapi',s)
    a_,b_=sorted((s*.70,s*1.12));k=kopya(kap_);oy(k,prizma(HP,'y',a_,b_),'INTERSECT');oy(kap_,prizma(buyut(HP,.005),'y',a_,b_));GRUP[k.name]=('Kaput',s)
    # kapının kalınlığı ve kasanın fitili
    n=len(KP);V=[(x,s*(wy(z)-.030),z) for x,z in KP]+[(x,s*min(.904,wy(z)-.052),z) for x,z in KP];GRUP[nes('kenar',V,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],'boya').name]=('Kapi',s)
    yol([(x,s*(wy(z)-.040),z) for x,z in buyut(KP,.012)],.008,'siyah')
    for z in(1.42,1.90): GRUP[kutu((-1.468,s*.930,z),(.030,.024,.060),'krom',.004).name]=('Kapi',s)
for o in PAR:
    if o.name in GRUP or o in KABS or o in DR or o in VT: continue
    V=np.array([v.co[:] for v in o.data.vertices]);lo,hi=V.min(0),V.max(0);c=(lo+hi)/2;s=1 if c[1]>0 else -1
    if min(abs(lo[1]),abs(hi[1]))>.76 and abs(c[1])>.84 and lo[1]*hi[1]>0 and lo[0]>-1.50 and hi[0]<-.555 and lo[2]>1.0 and hi[2]<2.56 and not(o['renk']=='boya' and c[0]>-.60) and o.name[:3] not in('dir',): GRUP[o.name]=('Kapi',s)
    elif o['renk']=='gri' and .84<abs(c[1])<1. and 1.44<c[2]<1.78 and -.34<c[0]<.54: GRUP[o.name]=('Kaput',s)
# ---- motor: sıralı altı silindirli dizelin ön yarısı; arkası kabin tünelinin altındadır
n0=len(PAR)
kutu((-.392,0,1.40),(.012,1.80,.72),'boya',0);kutu((-.392,0,1.84),(.012,1.05,.20),'boya',0)                                                                                    # ateş duvarı
kutu((-.045,0,1.43),(.64,.40,.24),'gri',.020);kutu((-.045,0,1.585),(.62,.32,.09),'gri',.014);kutu((-.045,.0,1.672),(.60,.215,.085),'sari',.034)      # blok, kafa, külbütör kapağı
for x in(-.27,-.05,.17): don((x,0,0),'z',[(.017,1.708),(.017,1.722),(.010,1.734),(.001,1.735)],'krom',12)
don((.10,0,0),'z',[(.034,1.705),(.034,1.735),(.042,1.738),(.042,1.756),(.012,1.766)],'siyah',18)                                  # yağ kapağı
for x in(-.30,-.16,-.02,.12,.24):                                                                                                 # egzoz: sol yanda paslı döküm
    if x<.20: don((x,.155,1.560),'y',[(.030,0),(.030,.055),(.036,.060),(.036,.080)],'pas',14)
yol([(-.36,.255,1.550),(-.20,.262,1.552),(.0,.262,1.552),(.12,.255,1.550)],.036,'pas',False,12);yol([(-.20,.262,1.552),(-.21,.275,1.47),(-.22,.29,1.36)],.032,'pas',False,12)
don((-.13,.500,0),'z',[(.105,1.470),(.118,1.480),(.118,1.660),(.126,1.664),(.126,1.690),(.110,1.720),(.030,1.735)],'siyah',28);yol([(-.13,.40,1.61),(-.13,.33,1.66),(-.13,.20,1.70),(-.13,.12,1.655)],.036,'hortum',False,12)      # hava süzgeci
for z in(1.50,1.64): yol([(-.13+.121*math.cos(t_),.500+.121*math.sin(t_),z) for t_ in np.linspace(0,2*math.pi,24,endpoint=False)],.005,'krom')
kutu((-.12,-.265,1.455),(.30,.11,.13),'sac',.014)                                                                                 # enjeksiyon pompası ve altı boru
for q in range(6): x0=-.235+.046*q;x1=-.33+.100*q;yol([(x0,-.262,1.52),(x0,-.262,1.575),((x0+x1)/2,-.235,1.640),(x1,-.175,1.625),(x1,-.150,1.605)],.0048,'krom',False,6);don((x0,-.262,0),'z',[(.011,1.518),(.011,1.534)],'pirinc',8)
for x in(.10,.20): don((x,-.300,0),'z',[(.044,1.40),(.046,1.41),(.046,1.53),(.040,1.545),(.050,1.548),(.050,1.572),(.014,1.590)],'kirmizi',20)      # yakıt süzgeçleri
yol([(.10,-.300,1.585),(.15,-.300,1.625),(.20,-.300,1.585)],.007,'pirinc',False)
don((.300,0,1.500),'x',[(.070,-.04),(.090,-.02),(.090,.0),(.076,.010),(.090,.020),(.090,.036),(.030,.040)],'sac',28)              # su pompası kasnağı, pervane
for q in range(6):
    t_=q*math.pi/3;R_=np.array([[1,0,0],[0,math.cos(t_),-math.sin(t_)],[0,math.sin(t_),math.cos(t_)]]);T_=np.array([[math.cos(.5),-math.sin(.5),0],[math.sin(.5),math.cos(.5),0],[0,0,1]])
    kutu(tuple(np.array((.362,0,1.500))+R_@np.array((0,0,.150))),(.006,.085,.200),'siyah',.002,R_@T_)
don((.150,.310,1.500),'x',[(.030,-.10),(.066,-.09),(.070,-.02),(.070,.05),(.050,.060),(.050,.085),(.020,.088)],'gri',22)          # şarj dinamosu
yol([(.312,.082*math.cos(t_)*1.0 if t_<math.pi else .310+.045*math.cos(t_),1.500+(.090*math.sin(t_) if t_<math.pi else .050*math.sin(t_))) for t_ in np.linspace(.0,2*math.pi,28,endpoint=False)],.007,'hortum') if 0 else [yol([(.250,.02,1.500+k_*.088),(.250,.300,1.500+k_*.052)],.0065,'hortum',False) for k_ in(1,-1)]
kutu((.455,0,1.50),(.075,.86,.50),'siyah',.006);kutu((.455,0,1.765),(.10,.84,.075),'pirinc',.022);don((.455,.10,0),'z',[(.038,1.795),(.038,1.815),(.046,1.818),(.046,1.832),(.010,1.840)],'krom',20)      # radyatör
for q in range(24): kutu((.415,0,1.30+.018*q),(.004,.80,.003),'sac',0)
yol([(.42,-.20,1.762),(.33,-.20,1.745),(.24,-.13,1.700),(.20,-.08,1.640)],.031,'hortum',False,12)
for P in((.37,-.20,1.755),(.225,-.115,1.685)): don(P,'x',[(.0345,-.008),(.0345,.008)],'krom',14)
# akü, kablolar, ön cam suyu yok: 1966
kutu((.20,-.700,1.565),(.26,.18,.19),'siyah',.010);kutu((.20,-.700,1.665),(.262,.050,.010),'sac',.003)
for x,ad,P in((.12,'kirmizi',[(.12,-.655,1.690),(.05,-.60,1.72),(-.15,-.56,1.66),(-.36,-.55,1.62)]),(.28,'siyah',[(.28,-.655,1.690),(.24,-.54,1.70),(.18,-.40,1.52),(.14,-.24,1.44)])): don((x,-.655,0),'z',[(.011,1.655),(.010,1.685),(.016,1.686),(.016,1.700),(.002,1.702)],'sac',12);yol(P,.0085,ad,False,8)
yol([(-.385,.62,1.70),(-.10,.66,1.74),(.30,.64,1.70),(.50,.55,1.62)],.009,'siyah',False);kutu((-.360,-.18,1.80),(.045,.16,.10),'siyah',.006);yol([(-.34,-.12,1.76),(-.25,-.16,1.71),(-.16,-.20,1.60)],.006,'kirmizi',False)
MOT=PAR[n0:]
print('acilan',{k:sum(1 for v in GRUP.values() if v==k) for k in set(GRUP.values())},'motor',len(MOT))
def acilir_yaz():
    for ad in('Kapi','Kaput'):
        for s in(1,-1): birlik([o for o in PAR if GRUP.get(o.name)==(ad,s)],'SM_DV_May%s_%s'%(ad,'L' if s>0 else 'R'))
