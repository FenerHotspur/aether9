# Sahibin bilim paketi: sekiz laboratuvar biriminin dokuları (T_LB_*). Alfa: 255 metal, 128 kendi ışıyan (ekran, lamba, kültür tüpü), 0 boya. python3 Tools/a9_lab_doku.py
import os,json
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'a9_alet_doku.py'),encoding='utf-8').read().split('# --- osiloskop 42')[0])
P=D+'Kaynak_Varliklar/Paketler_2412/bilim/aether9_sci_%s.png';CIK=D+'Kaynak_Varliklar/Lab/Doku/';YER={}
def oku2(n):
    i=cv2.imread(P%n,-1);k=i[...,3]<200;q=i[...,:3].copy();q[k]=0;q=np.where(k[...,None],0,q)
    for _ in range(40): g=cv2.dilate(q,np.ones((3,3)));q=np.where(k[...,None]&(q.sum(2,keepdims=True)==0),g,q)
    return q
def ort(i,G):                                           # gerçek kurum adı ya da bozuk yazı: çevresiyle doldur
    for g in G: m=np.zeros(i.shape[:2],np.uint8);cv2.fillPoly(m,[np.array(g,np.int32)],255);i[:]=cv2.inpaint(i,m,4,cv2.INPAINT_TELEA)
    return i
rg=np.random.default_rng(4);nz=lambda h,w,s:(lambda a:a/a.std())(cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype(np.float32),(0,0),s))
def yama(c,w,h,cz=2.2):                                 # eskimiş boya: leke, çizik, kabuk
    a=np.full((h,w,3),c,np.float32)*(1+.05*nz(h,w,18)[...,None]+.03*nz(h,w,2)[...,None]);k=(nz(h,w,1.5)*.6+nz(h,w,9)*.6>cz)[...,None];a=np.where(k,np.array(c)*.45,a)
    for _ in range(14): x,y=rg.integers(0,w),rg.integers(0,h);cv2.line(a,(int(x),int(y)),(int(x+rg.integers(-30,30)),int(y+rg.integers(-12,12))),tuple(float(v)*1.18 for v in c),1,cv2.LINE_AA)
    return np.clip(a,0,255).astype(np.uint8)
def yap(ad,L,metal=(),isik=()):
    """L: ad -> (görüntü); raflara dizilir. metal/isik: bütün parça adları"""
    def sigar(q):
        x=y=h=0
        for a in sorted(q.values(),key=lambda a:-a.shape[0]):
            if x+a.shape[1]>1024: x=0;y+=h+4;h=0
            x+=a.shape[1]+4;h=max(h,a.shape[0])
        return y+h<=958
    o=1.;L0=L
    while not sigar(L): o*=.96;L={k:cv2.resize(a,None,fx=o,fy=o,interpolation=cv2.INTER_AREA) for k,a in L0.items()}
    T=np.zeros((1024,1024,4),np.uint8);T[...,:3]=R[0][0];x=y=h=0;YER[ad]={};print(ad,round(o,2))
    for k,a in sorted(L.items(),key=lambda q:-q[1].shape[0]):
        if x+a.shape[1]>1024: x=0;y+=h+4;h=0
        assert y+a.shape[0]<=960,(ad,k,y+a.shape[0]);H,W=a.shape[:2];T[y:y+H,x:x+W,:3]=a
        if k in metal: T[y:y+H,x:x+W,3]=255
        f=a.astype(np.float32);s=f.max(2);d=s-f.min(2)
        if k in isik: T[y:y+H,x:x+W,3]=np.where((s>70)&(d>45),128,T[y:y+H,x:x+W,3])
        YER[ad][k]=(x,y,W,H);x+=W+4;h=max(h,H)
    for n,(c,me) in enumerate(R): T[964:,n*128:n*128+128,:3]=yama(c,128,60,9);T[964:,n*128:n*128+128,3]=me
    cv2.imwrite(CIK+'T_LB_%s.png'%ad,T);cv2.imwrite('/tmp/lb_%s.jpg'%ad,T[...,:3])
KR=(196,206,212);CE=(150,152,150)
i=oku2('bio_lab')
yap('Bio',dict(ust=duz(i,[(750,146),(904,91),(904,190),(750,243)],300,190),cam=duz(i,[(754,247),(908,194),(956,270),(792,332)],310,180),eldiven=duz(i,[(793,335),(956,274),(956,372),(793,424)],310,190),pano=duz(i,[(437,332),(542,297),(542,384),(437,409)],240,190),egik=duz(i,[(428,430),(500,406),(510,452),(450,473)],200,120),
  ekran=duz(i,[(730,322),(773,338),(773,393),(730,374)],130,150),cekmece=duz(i,[(551,524),(621,503),(621,529),(551,549)],200,70),kultur=ayna(duz(i,[(588,322),(645,322),(645,412),(588,412)],180,220)),kultur2=duz(i,[(651,298),(707,298),(707,390),(651,390)],180,220),
  yesil=yama((92,118,112),300,160),krem=yama((188,200,204),300,300),petri=duz(i,[(662,430),(703,430),(703,452),(662,452)],80,44)),isik=('kultur','kultur2','ekran'))
i=ort(oku2('chemistry_lab'),[[(838,650),(896,628),(898,640),(840,664)]])
yap('Kimya',dict(sol=duz(i,[(367,386),(447,410),(447,574),(367,547)],180,330),sag=duz(i,[(659,482),(800,527),(800,698),(659,655)],300,330),arka=duz(i,[(782,174),(914,211),(914,396),(782,352)],300,400),yan=duz(i,[(817,530),(974,448),(976,634),(817,700)],300,330),yanust=duz(i,[(930,222),(979,196),(974,443),(930,455)],100,400),
  sash=duz(i,[(486,200),(670,254),(646,388),(470,331)],420,260),alt=duz(i,[(470,336),(645,392),(637,470),(454,402)],420,140),onluk=duz(i,[(454,409),(645,476),(645,506),(454,446)],420,64),diz=duz(i,[(518,470),(650,506),(650,602),(512,556)],300,170),pencere=duz(i,[(667,250),(757,222),(757,425),(651,468)],230,270),
  isitici=duz(i,[(755,437),(807,461),(804,494),(751,472)],160,110),metal=yama((140,142,142),200,200)),metal=('metal',),isik=())
i=ort(oku2('physics_lab'),[[(550,400),(582,410),(582,432),(548,418)]])
yap('Fizik',dict(on=duz(i,[(617,470),(899,370),(899,579),(609,694)],520,370),egim=duz(i,[(585,315),(862,207),(906,350),(617,467)],520,260),yan=duz(i,[(446,262),(607,325),(607,693),(446,614)],330,440),osil=duz(i,[(729,143),(861,91),(861,203),(729,250)],310,250),osyan=duz(i,[(612,92),(724,140),(724,250),(620,196)],200,190),
  bobin=duz(i,[(533,185),(562,185),(562,243),(533,243)],90,180),mavi=yama((128,116,104),240,200)),isik=('osil','egim'))
i=oku2('robotics_lab')
yap('Robot',dict(etek=duz(i,[(516,516),(1022,362),(1022,414),(516,564)],900,130),ekran=duz(i,[(774,149),(904,156),(904,274),(774,264)],300,270),kumanda=duz(i,[(853,287),(982,249),(1039,316),(915,350)],300,230),sase=duz(i,[(640,283),(685,300),(685,345),(640,326)],120,120),yag=yama((66,74,72),400,300),koyu=yama((58,70,66),200,200),teker=duz(i,[(695,357),(722,357),(722,398),(695,398)],80,110)),metal=('yag',),isik=('ekran',))
i=ort(oku2('sample_storage'),[[(918,519),(972,494),(975,513),(922,539)]])
yap('Depo',dict(on=duz(i,[(332,126),(862,252),(862,704),(340,556)],560,480),yan=duz(i,[(865,252),(1006,168),(1004,614),(865,698)],270,480),kapak=duz(i,[(536,232),(600,292),(600,667),(536,597)],160,480),ust=yama(KR,400,260),celik=yama((92,92,92),200,200)),metal=('celik',))
i=oku2('microgravity_bay')
yap('Mikro',dict(on=duz(i,[(618,213),(874,118),(873,594),(618,689)],460,860),yan=duz(i,[(470,141),(617,213),(617,689),(470,618)],330,640),ust=duz(i,[(470,132),(728,38),(874,112),(617,208)],200,300)),metal=('ust',),isik=())
i=oku2('greenhouse')
yap('Botanik',dict(yan=duz(i,[(654,540),(1004,402),(1004,528),(654,683)],720,240),uc=duz(i,[(332,428),(540,532),(540,684),(332,560)],380,240),gosterge=duz(i,[(396,320),(508,378),(508,500),(396,446)],240,270),krem=yama(KR,300,200),toprak=yama((38,52,70),200,140,.9),yaprak=np.zeros((140,200,3),np.uint8)))
T=cv2.imread(CIK+'T_LB_Botanik.png',-1);x,y,w,h=YER['Botanik']['yaprak']
for q,c in enumerate(((44,112,62),(40,128,92))): X=np.linspace(-1,1,100)[None,:];Y=np.linspace(0,1,140)[:,None];d=np.exp(-(X/.05)**2)+.5*np.exp(-((np.abs(X)*1.2+Y*6)%1-.5)**2/.006);T[y:y+h,x+q*100:x+q*100+100,:3]=np.clip(np.array(c,np.float32)*(.72+.35*(1-np.abs(X))+.28*d)[...,None],0,255)
cv2.imwrite(CIK+'T_LB_Botanik.png',T)
i=oku2('astronomy_obs')
yap('Teleskop',dict(boru=duz(i,[(690,165),(845,95),(870,170),(715,237)],420,210),govde=duz(i,[(440,262),(570,215),(600,280),(480,335)],300,180),konsol=duz(i,[(752,455),(867,410),(888,475),(772,522)],300,190),tus=duz(i,[(774,533),(888,484),(912,505),(800,556)],300,80),kaide=ayna(duz(i,[(655,565),(705,572),(705,652),(655,650)],200,220)),krem=yama(KR,300,200),celik=yama(CE,200,200)),metal=('celik',),isik=('konsol',))
json.dump(YER,open(CIK+'yer.json','w'),indent=0)
