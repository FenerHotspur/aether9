# METEOROLOĞUN TAKIMI (Ağır Kurtarma 4b): açıölçer (pilot balon teodoliti), üç ayak, helyum tüpü ve regülatörü, balon, balon ağırlığı, kayıt masası.
# Dönemin yöntemi: 30 gramlık balon dakikada yaklaşık 180 m yükselir; açıölçer her aralıkta yön ve yükseliş açısını verir, iki okumadan o katmanın rüzgârı çıkar (pibal). Model kendi tasarımımızdır, marka yoktur.
# +X dürbünün baktığı yön, metre, z=0 yer.   python3 Tools/blender/a9_mt.py [cik] [bak]    -> AgirKurtarma/meteo/SM_MT_*.fbx, A9_MT.json
import os,sys;_d=os.path.dirname(os.path.abspath(__file__));_s=open(_d+'/a9_vh.py',encoding='utf-8').read();exec(_s[:_s.index('# ================================================= OMURGA')].replace('__file__',repr(_d+'/a9_vh.py')))
MER=(0,0,1.);PI_='MP_Pirinc';BK='MP_Bakalit';ME='CK_Mese';HB=1.34      # HB: ayağın başı
L=[]
for k in range(3):      # meşe üç ayak: çift çıta, pirinç uç, kelebek somun
    a=k*2*math.pi/3+math.pi;c,s=math.cos(a),math.sin(a);U=lambda t,yan=0.:((.07+.50*t)*c-yan*s,(.07+.50*t)*s+yan*c,HB-.06-(HB-.06)*t)
    for q in(-.026,.026): L.append(boru('ta',[U(0,q),U(.62,q)],.013,ME,8))
    L+=[boru('tb',[U(.50),U(.97)],.014,ME,8),boru('tc',[U(.965),U(1.)],[.015,.004],PI_,10),boru('td',[U(.56,-.045),U(.56,.045)],.010,PI_,8),boru('te',[U(.0,-.04),U(.0,.04)],.012,PI_,8)]
L+=[don('tf',[(HB-.075,0),(HB-.075,.085),(HB-.05,.095),(HB-.02,.095),(HB-.012,.075),(HB,.075),(HB,0)],PI_,32,'z')];birles('Ayak',L)
# yatay daire: bölmeli pirinç tabla, üç ayar vidası, su terazisi
L=[don('d0',[(HB,.03),(HB+.018,.03),(HB+.020,.088),(HB+.034,.090),(HB+.036,.030)],PI_,48,'z')]+[don('d1',[(HB,.010),(HB+.004,.013),(HB+.014,.013),(HB+.020,.006)],PO,12,'z',(.062*math.cos(a),.062*math.sin(a),0)) for a in np.arange(3)*2*math.pi/3]
L.append(bit('d2',[p for k in range(72) for p in [(r*math.cos(a+w),r*math.sin(a+w),HB+.0352) for a in(k*math.pi/36,) for r,w in((.074 if k%6 else .066,-.0035),(.087,-.003),(.087,.003),(.074 if k%6 else .066,.0035))]],[(4*k,4*k+1,4*k+2,4*k+3) for k in range(72)],KO,duz=True));birles('Tabla',L)
# üst gövde (yatay döner): çatal, dikey daire, kırık dürbün
L=[don('g0',[(HB+.036,0),(HB+.036,.050),(HB+.052,.046),(HB+.056,.022),(HB+.075,.022),(HB+.075,0)],KO,28,'z')]
for q in(-1,1): L.append(kutu('g1',(-.020,q*.062-.007,HB+.060),(.020,q*.062+.007,HB+.215),KO,.005))
L+=[kutu('g2',(-.024,-.069,HB+.060),(.024,.069,HB+.078),KO,.006),boru('g3',[(0,.069,HB+.195),(0,.110,HB+.195)],.010,PI_,12),don('g4',[(.108,0),(.108,.030),(.126,.030),(.128,.0)],BK,20,'y',(0,0,HB+.195)),boru('g5',[(-.045,-.03,HB+.082),(-.045,.03,HB+.082)],.008,'MP_Su',10),don('g6',[(-.076,0),(-.076,.008),(-.118,.008),(-.118,.022),(-.132,.022),(-.133,0)],BK,16,'y',(.02,0,HB+.068))];birles('Govde',L)
# dürbün (yükselir): mercek ucu +X, prizma, göz yana; dikey daire onunla döner
z=HB+.195;L=[don('p0',[(.150,0),(.146,.021),(.150,.026),(.140,.027),(.132,.023),(.040,.021),(.030,.026),(-.030,.026)],KO,28,'x',(0,0,z)),kutu('p1',(-.066,-.030,z-.028),(-.024,.030,z+.028),KO,.006),don('p2',[(.1485,0),(.1485,.020)],'MP_FarCam',24,'x',(0,0,z)),don('p3',[(-.030,.017),(-.075,.017),(-.078,.021),(-.092,.022),(-.094,.012),(-.090,0)],BK,24,'y',(-.045,0,z))]
L+=[don('p4',[(-.052,0),(-.052,.066),(-.047,.068),(-.045,.066),(-.045,0)],PI_,48,'y',(0,0,z)),boru('p5',[(.02,0,z+.030),(.10,0,z+.030)],.005,PI_,8),bit('p6',[p for k in range(36) for p in [(r*math.cos(k*math.pi/18+w),-.0524,z+r*math.sin(k*math.pi/18+w)) for r,w in((.054,-.004),(.065,-.004),(.065,.004),(.054,.004))]],[(4*k+3,4*k+2,4*k+1,4*k) for k in range(36)],KO,duz=True)];birles('Durbun',L)
# helyum tüpü: gri çelik, regülatör ve ibre, el çarkı, hortum ve ağızlık; altında tahta ayak
TX,TY=-1.15,.75;L=[don('h0',[(0,0),(.0,.100),(.02,.113),(1.24,.113),(1.32,.092),(1.38,.050),(1.40,.036),(1.46,.034),(1.46,0)],'VH_Koyu',36,'z',(TX,TY,.06)),don('h1',[(1.18,.1135),(1.18,.1145),(1.26,.111),(1.30,.100)],'VH_Turuncu',36,'z',(TX,TY,.06)),kutu('h2',(TX-.17,TY-.17,0),(TX+.17,TY+.17,.06),ME,.008),boru('h3',[(TX,TY,1.50),(TX,TY,1.60)],.020,PI_,12),boru('h4',[(TX,TY,1.55),(TX+.12,TY,1.55)],.014,PI_,10),don('h5',[(.10,0),(.10,.040),(.125,.042),(.127,0)],PI_,28,'x',(TX,TY,1.55))]
L+=[boru('h6',[(TX+.11,TY,1.52),(TX+.13,TY,1.38),(TX+.10,TY-.10,1.05),(TX+.22,TY-.20,.92),(TX+.42,TY-.22,1.00)],.009,'VH_Kirmizi',10),boru('h7',[(TX+.42,TY-.22,1.00),(TX+.47,TY-.22,1.05)],[.012,.020],PI_,12),don('h8',[(.1272,0),(.1272,.036)],'VH_Beyaz',28,'x',(TX,TY,1.55))];birles('Tup',L)
don('Cark',[(-.008,0),(-.008,.012),(-.004,.014),(-.004,.040),(-.010,.046),(.0,.052),(.010,.046),(.004,.040),(.004,.014),(.008,.012),(.008,0)],'VH_Kirmizi',28,'z')
bit('Ibre',[(0,-.003,-.008),(0,.003,-.008),(0,.0010,.030),(0,-.0010,.030)],[(0,1,2,3)],KO,duz=True)
# balon: kırmızı kauçuk, damla biçimi, boğazı ve ipi; 1 m çapında modellenir, oyunda gazıyla büyür
from scipy.interpolate import PchipInterpolator as _P      # siluet yuvarlak olsun: 13 ölçü noktasından 48 halka
_a=np.array([(-.62,.012),(-.60,.030),(-.56,.030),(-.52,.10),(-.44,.21),(-.32,.335),(-.16,.44),(.0,.485),(.16,.462),(.30,.385),(.41,.265),(.47,.13),(.485,0)]);_u=np.r_[0,np.cumsum(np.hypot(*np.diff(_a,axis=0).T))];_v=np.linspace(0,_u[-1],48)
don('Balon',[(float(x),float(max(y,0))) for x,y in zip(_P(_u,_a[:,0])(_v),_P(_u,_a[:,1])(_v))],'MT_Balon',64,'z')
# kayıt masası: katlanır, üstünde cetvel tahtası, kronometre ve kalem
MX,MY=-.95,-.75;L=[kutu('m0',(MX-.42,MY-.28,.72),(MX+.42,MY+.28,.745),ME,.006)]+[boru('m1',[(MX+q*.36,MY+t*.24,.72),(MX-q*.30,MY+t*.24,.01)],.014,PO,8) for q in(-1,1) for t in(-1,1)]+[kutu('m2',(MX-.22,MY-.20,.746),(MX+.22,MY+.17,.754),'VH_Beyaz',.002),don('m3',[(.746,0),(.746,.030),(.758,.030),(.760,.0)],PI_,24,'z',(MX+.32,MY+.12,0)),boru('m4',[(MX+.05,MY-.16,.760),(MX+.19,MY-.12,.760)],.004,'VH_Sari',7)];birles('Masa',L)
print('üçgen',{k:sum(len(p.vertices)-2 for p in o.data.polygons) for k,o in PAR.items()})
if 'cik' in sys.argv:
    from a9_cikis import cikar
    CK=_d+'/../../Kaynak_Varliklar/Florida/AgirKurtarma/meteo/';os.makedirs(CK,exist_ok=True);cikar(PAR,{'Ayak':(['Ayak'],(0,0,0),''),'Tabla':(['Tabla'],(0,0,0),''),'Govde':(['Govde'],(0,0,0),''),'Durbun':(['Durbun'],(0,0,z),''),'Tup':(['Tup'],(TX,TY,0),''),'Cark':(['Cark'],(0,0,0),''),'Ibre':(['Ibre'],(0,0,0),''),'Balon':(['Balon'],(0,0,0),''),'Masa':(['Masa'],(MX,MY,0),'')},[],'MT',CK,'A9_MT.json',{},('MP_FarCam',),14)
