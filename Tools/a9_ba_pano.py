# BAY 3'ÜN DUVAR ALETLERİ (sahip, 29 Aralık 2026 10:21 "Bu aletler nedir?", 10:27 altı resim: Bay3/sahip/0N_A9_*): basınç panosu, ölçüm dolabı, kâğıtlı kaydedici, üç teneke.
# a9_ba_oda.py iki kez çalıştırır (a9_ba_evi.py gibi): PANO_DOKU() sayfa yazılmadan önce, PANO_SEKIL() biçimlerde. Resmin kendi yüzü biçimin üstüne oturur; ibre, çark, kalem gerçek parçadır, resimdeki eşi silinir.
# Hesap (A9Bay): beş hat, üst çark doldurur, alt çark boşaltır; üst saat hattın başını, alt saat ucunu gösterir. Ölçüler: 19 inç dolap (EIA, 483 mm pano); pano 1,50 m KABUL.
PN_='/home/claude/aether9/Kaynak_Varliklar/Florida/Bay3/sahip/';PF_={}
P9S=1.5/783;P9Z=1.62;P9O=np.array((-11.36,.55,0.));P9R=np.array([[0,-1.,0],[1.,0,0],[0,0,1.]]);P9X=lambda px:(px-575.5)*P9S;P9H=lambda py:P9Z+(432.5-py)*P9S
P9B=((423,189),(729,189));P9K=[(x,y) for y in(400,580) for x in(281,428,576,724,871)];P9V=[(x,y) for y in(487,670) for x in(271,423,576,728,880)];P9VR='RBRBRBRRBR'      # iki büyük saat, on küçük saat, on çark (resmin pikseli)
RK=.483/459;RKY=(-2.35,-1.72,-1.09);RKB=.46;RKS={'rk1':(186,155,645,366),'rk2':(186,368,645,538),'rk3':(186,539,645,708),'rk4':(186,711,645,932),'rk5':(186,935,645,1099)}
KYS=.483/1002      # kaydedici: resmin 1002 pikseli 483 mm
def PANO_DOKU():
    for n9,f in((1,'01_A9_LAB_001_Test_Equipment_Rack_Front'),(2,'02_A9_LAB_002_Strip_Chart_Recorder_Closeup'),(3,'03_A9_LAB_003_Green_Pressure_Test_Panel_Front'),(4,'04_A9_LAB_004_Gauge_Valves_CopperTube_Set'),(6,'06_A9_IND_082_Metal_Shop_Cans_Set')): PF_[n9]=cv2.imread(PN_+f+'.jpg')
    kes9=lambda n,x0,y0,x1,y1,w=None,h=None:cv2.resize(PF_[n][y0:y1,x0:x1],(w or x1-x0,h or y1-y0),interpolation=cv2.INTER_AREA if (w or 0)<=x1-x0 else cv2.INTER_CUBIC).astype('f');L=[]
    # pano: çarkların ve ibrelerin yeri boyayla doldurulur
    a=PF_[3].copy();mk=np.zeros(a.shape[:2],'uint8')
    for x,y in P9V: cv2.circle(mk,(x,y),29,255,-1)
    for x,y in P9B: cv2.circle(mk,(x,y),88,255,-1)
    for x,y in P9K: cv2.circle(mk,(x,y),48,255,-1)
    en=dokuma(PF_[3][300:350,590:700].astype('f'),864,1152) if 0 else dokuma(cv2.resize(PF_[3][250:345,590:690],None,fx=1.,fy=1.).astype('f'),1152,864);mf=cv2.GaussianBlur(mk.astype('f')/255,(0,0),3)[...,None];ds=cv2.GaussianBlur(cv2.inpaint(a,mk,5,cv2.INPAINT_TELEA).astype('f'),(0,0),14);en*=ds/np.maximum(cv2.GaussianBlur(en,(0,0),14),8);a=a*(1-mf)+en*mf
    L.append(('pn_yuz',cv2.resize(a[72:793,184:967],(700,645),interpolation=cv2.INTER_AREA),112))
    def kadr(n,cx,cy,r,ust,ad,w9):      # saat yüzü: resmin kâğıdı ve çizgileri, ibresi silinmiş; sayılar oyunun ölçeği (270 derece)
        t=PF_[n][cy-r:cy+r,cx-r:cx+r].copy();m=np.zeros(t.shape[:2],'uint8');u=np.array((-math.sin(math.radians(45)),math.cos(math.radians(45))));c=np.array((r,r),float);cv2.line(m,tuple(np.int32(c+u*r*.98)),tuple(np.int32(c-u*r*.60)),255,max(5,int(r*.16)));cv2.line(m,tuple(np.int32(c-u*r*.25)),tuple(np.int32(c-u*r*.62)),255,int(r*.34));cv2.circle(m,(r,r),int(r*.16),255,-1)
        z=cv2.GaussianBlur(cv2.medianBlur(t,2*(r//3)+1),(0,0),r*.10);tz=np.where(m[...,None]>0,z,t);tz=cv2.resize(tz,(w9,w9),interpolation=cv2.INTER_CUBIC);R9=w9/2.;yy,xx=np.mgrid[0:w9,0:w9].astype('f')-R9;rr=np.hypot(xx,yy)/R9;zz=cv2.resize(z,(w9,w9),interpolation=cv2.INTER_CUBIC);k9=np.clip((1.02-rr)*14,0,1)[...,None];im=Image.fromarray((zz*k9+tz*(1-k9)).clip(0,255).astype('uint8')[...,::-1].copy());d=ImageDraw.Draw(im)
        for k in range(51): b=math.radians(-135+5.4*k);l9=.80 if k%5 else .74;d.line([R9+R9*.90*math.sin(b),R9-R9*.90*math.cos(b),R9+R9*l9*math.sin(b),R9-R9*l9*math.cos(b)],fill=(36,34,34),width=max(1,int(w9*(.006 if k%5 else .012))))
        for k in range(ust[1]+1): b=math.radians(-135+270.*k/ust[1]);d.text((R9+R9*.56*math.sin(b),R9-R9*.56*math.cos(b)),str(ust[0]*k),font=fo(int(w9*.082)),fill=(36,34,34),anchor='mm')
        d.text((R9,R9*1.62),'PSI',font=fo(int(w9*.075)),fill=(36,34,34),anchor='mm');return ad,np.asarray(im)[...,::-1].astype('f'),84
    L+=[kadr(4,267,337,140,(500,6),'pn_ks',250),kadr(4,267,337,140,(100,5),'pn_kh',250)]
    for ad,(x0,y0,x1,y1) in RKS.items():
        t=PF_[1].copy()
        if ad=='rk2':      # üç ibre silinir
            for cx in(284,417,551): m=np.zeros(t.shape[:2],'uint8');cv2.line(m,(cx-41,436),(cx-6,472),255,5);t=cv2.inpaint(t,m,4,cv2.INPAINT_TELEA)
        L.append((ad,t[y0:y1,x0:x1].astype('f'),118))
    L+=[('rk_ray',kes9(1,186,96,640,148),122),('rk_dik',kes9(1,144,180,180,1080,36,620),122),('hm_gri',dokuma(kes9(1,200,98,630,146),220,220),122)]
    # kaydedici: kalemler, arabaları ve izleri gerçek parça olur; resimde rayın o bölümü yandakiyle doldurulur
    t=PF_[2].astype('f').copy();tm=t[170:292,560:620].copy()
    for x0,x1 in((385,560),(620,770)): w9=x1-x0;t[170:292,x0:x1]=np.tile(np.concatenate([tm,tm[:,::-1]],1),(1,3,1))[:,:w9]
    kg=t[600:640,360:460].mean((0,1));t[292:648,336:816]=kg;L.append(('ky_yuz',cv2.resize(t[75:805,75:1077],(640,466),interpolation=cv2.INTER_AREA),114))
    L+=[('bakir',kes9(4,1199,300,1232,480,33,180),92),('pn_cel',dokuma(kes9(3,110,180,120,700,20,300),120,120) if 0 else kes9(3,122,150,146,740,24,300),128)]
    kh,kw=364,463;kp=np.float32(kg)*(1+.015*gr(kh,kw,30)+.01*gr(kh,kw,1.))[...,None];im=Image.fromarray(kp.clip(0,255).astype('uint8')[...,::-1].copy());dr=ImageDraw.Draw(im)      # kâğıt: 2 piksel = 1 mm; 1 mm çizgi, 5 mm kalın çizgi, kenarda 1 cm'de bir dişli deliği: 1 cm kayınca aynı görünür
    for i in range(20,kw-20,2): dr.line([i,0,i,kh],fill=(186,202,184) if (i-20)%10 else (120,160,130))
    for j in range(0,kh,2): dr.line([20,j,kw-20,j],fill=(200,210,196) if j%10 else (128,166,136))
    for j in range(5,kh,20): [dr.ellipse([x-3,j-3,x+3,j+3],fill=(40,38,36)) for x in(9,kw-10)]
    L.append(('ky_kag',np.asarray(im)[...,::-1].astype('f'),205));L+=[('iz_kir',duz((40,34,190),24,24),150),('iz_mav',duz((150,60,30),24,24),150),('iz_yes',duz((150,255,140),24,24),90)]
    # tenekeler
    eg=lambda P,w,h:cv2.warpPerspective(PF_[6],cv2.getPerspectiveTransform(np.float32(P),np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_AREA).astype('f')
    L+=[('tn_mon',eg([(200,226),(443,205),(449,604),(205,655)],230,390),110),('tn_myn',eg([(103,206),(196,226),(200,655),(116,615)],150,390),110),('tn_must',eg([(110,200),(300,178),(440,196),(215,222)],160,90),130),('tn_kir',kes9(6,516,352,830,645,300,280),104),('tn_kub',kes9(6,560,275,790,330,220,54),104),('tn_sar',kes9(6,915,270,1228,545,300,264),112),('tn_skp',eg([(930,215),(1070,192),(1220,205),(1080,238)],160,160),112)]
    A[2:1112,3074:4094]=0;KB[2:1112,3074:4094]=128;[Y.pop(k,None) for k in('ahsap',)]      # bu odada hiç kullanılmayan meşe döşeme ile iki eski kadranın yeri (UV'den ölçüldü)
    dl=(A[...,:3].max(2)>0);I9=cv2.integral(dl.astype('uint8'))
    def bos9(w,h):      # ilk boş dikdörtgen (alttan yukarı)
        S9=I9[h:,w:]-I9[:-h,w:]-I9[h:,:-w]+I9[:-h,:-w];ys,xs=np.nonzero(S9==0)
        if not len(ys): raise SystemExit('sayfa doldu %dx%d'%(w,h))
        i=np.argmax(ys*8+ (4096-xs)*.001);return int(xs[i]),int(ys[i])
    L.sort(key=lambda l:-l[1].shape[0]*l[1].shape[1])
    for ad,t,p in L: h,w=t.shape[:2];x,y=bos9(w+8,h+8);koy(ad,x+4,y+4,cv2.copyMakeBorder(t,0,0,0,0,cv2.BORDER_REPLICATE),p);dl[y:y+h+8,x:x+w+8]=1;I9=cv2.integral(dl.astype('uint8'))
    print('Pano: %d kare, dolu %.2f'%(len(L),dl.mean()))
def cark9(R9,ad,sap):      # döküm vana çarkı, resimdeki gibi sekiz çıkıntılı; ekseni -y, merkezi sıfırda
    P=[(R9*(1+.055*math.cos(8*a))*math.cos(a),0,R9*(1+.055*math.cos(8*a))*math.sin(a)) for a in np.linspace(0,2*math.pi,49)];boru(P,R9*.135,ad,7,False)
    for k in range(8): a=2*math.pi*k/8;boru([(R9*.22*math.cos(a),.0015,R9*.22*math.sin(a)),(R9*.98*math.cos(a),0,R9*.98*math.sin(a))],R9*.075,ad,5,False)
    tor((0,.006,0),(0,-1,0),[(0,0),(.0001,R9*.30),(.010,R9*.27),(.0101,0)],ad,14);tor((0,-.004,0),(0,-1,0),[(0,R9*.16),(.006,R9*.16),(.0061,0)],'celik',6)
def ibre9(L9,k9):      # yukarı bakar; arkasında kalkan biçimli denge
    w=L9*.030;q([(-w,k9,0),(w,k9,0),(w*.25,k9,L9),(-w*.25,k9,L9)],[bol('siyah',*t) for t in T4]);q([(-w*1.6,k9,-L9*.40),(w*1.6,k9,-L9*.40),(w,k9,0),(-w,k9,0)][::1],[bol('siyah',*t) for t in T4]);tor((0,k9+.001,0),(0,-1,0),[(0,L9*.085),(.0025,L9*.085),(.003,0)],'pirinc',14)
def basinc9():      # yerel: x sağ, -y izleyene, z yukarı; duvar y=0
    ku((0,-.052,P9Z),(1.5,.016,1.381),'zeytin',pah=.004,yuz={'-y':'pn_yuz'},olc=1.);yz=-.060
    for sx in(-1,1):
        ku((sx*.835,-.002,1.20),(.050,.10,2.40),'kursun',pah=.002,olc=1.);ku((sx*.805,-.050,1.20),(.012,.012,2.40),'kursun',pah=0.,olc=1.)
        for z in(P9H(98),P9H(766)): ku((sx*.785,-.036,z),(.12,.012,.085),'kursun',pah=.002,olc=1.);tor((sx*.812,-.042,z),(0,-1,0),[(0,.017),(.003,.017),(.0031,.012),(.012,.012),(.0121,.006),(.020,.006),(.0201,0)],'celik',6)
        for py in(95,434,770): tor((sx*.710,yz,P9H(py)),(0,-1,0),[(0,.018),(.003,.018),(.0031,.0125),(.013,.0125),(.0131,.006),(.021,.006),(.0211,0)],'celik',6)
    for (x,y),d9 in zip(P9B,('pn_ks','pn_kh')):
        o=(P9X(x),yz,P9H(y));tor(o,(0,-1,0),[(0,.174),(.006,.174),(.008,.170),(.010,.150),(.050,.149),(.056,.142),(.057,.134),(.048,.1325)],'pirinc',48);disk((o[0],yz-.046,o[2]),(0,-1,0),.1335,d9,48);[tor((o[0]+.160*math.sin(a),yz-.008,o[2]+.160*math.cos(a)),(0,-1,0),[(0,.007),(.003,.006),(.004,0)],'celik',8) for a in(0,2.09,4.19)]
        z=o[2]-.150;tor((o[0],yz-.030,z),(0,0,-1),[(0,.020),(.030,.020),(.0301,.015),(.040,.015),(.0401,.021),(.066,.021),(.0661,.015),(.074,.015),(.0741,.018),(.098,.018),(.0981,.011),(.115,.011),(.1151,0)],'pirinc',6)
    for x,y in P9K:
        o=(P9X(x),yz,P9H(y));tor(o,(0,-1,0),[(0,.0995),(.005,.0995),(.007,.096),(.0071,.084)],'siyah',36);tor((o[0],yz-.006,o[2]),(0,-1,0),[(0,.084),(.026,.083),(.031,.078),(.032,.071),(.026,.070)],'pirinc',36);disk((o[0],yz-.031,o[2]),(0,-1,0),.0705,'pn_kh',36);[tor((o[0]+.092*math.sin(a),yz-.006,o[2]+.092*math.cos(a)),(0,-1,0),[(0,.005),(.003,.004),(.0031,0)],'celik',7) for a in(0,2.09,4.19)]
        tor((o[0],yz-.020,o[2]-.083),(0,0,-1),[(0,.014),(.018,.014),(.0181,.010),(.034,.010),(.040,.014),(.066,.014),(.0661,.009),(.105,.009)],'pirinc',8)
    for x,y in P9V: tor((P9X(x),yz,P9H(y)),(0,-1,0),[(0,.022),(.010,.022),(.0101,.016),(.026,.015),(.0261,.018),(.036,.018),(.0361,.0065),(.066,.0065),(.0661,0)],'pirinc',8)
    X,Z=P9X,P9H;y9=yz-.026;yp=lambda *N:[(X(x),y9,Z(y)) for x,y in N]
    boru(yp((281,676),(281,742),(286,757),(300,765),(560,766)),.0085,'bakir',10);boru(yp((592,766),(925,766),(941,760),(948,744),(948,682)),.0085,'celik',10);boru(yp((428,680),(428,712),(434,725),(448,731),(704,731),(718,725),(724,712),(724,680)),.0085,'bakir',10);boru(yp((576,684),(576,750)),.0085,'celik',10);boru([(X(576),y9,Z(778)),(X(576),y9,.34),(X(576),y9+.02,.29),(X(576),-.03,.26)],.0085,'bakir',10);boru(yp((871,684),(871,728)),.0085,'bakir',10)
    for x,ya,yb in((351,668,752),(501,668,718),(650,668,718),(799,668,752)): boru(yp((x,ya),(x,yb)),.0085,'bakir',10)
    for x in(351,501,650,799,948): tor((X(x),yz,Z(666)),(0,-1,0),[(0,.020),(.004,.020),(.0041,.013),(.030,.013),(.036,.009),(.0361,0)],'pirinc',12);tor((X(x),y9,Z(672)),(0,0,-1),[(0,.0130),(.014,.0130),(.0141,.0155),(.030,.0155),(.0301,.011),(.038,.011)],'pirinc' if x<900 else 'celik',6)
    for x,y in((351,766),(501,731),(650,731),(799,766),(576,766)):      # te parçaları ve somunları
        [tor((X(x)+s*.012,y9,Z(y)),(s,0,0),[(0,.0125),(.012,.0125),(.0121,.0155),(.028,.0155),(.0281,.011),(.034,.011)],'pirinc',6) for s in(-1,1)];tor((X(x),y9,Z(y)-.014),(0,0,1),[(0,0),(.0001,.0135),(.028,.0135),(.0281,.0155),(.042,.0155),(.0421,.010)],'pirinc',8)
    for x in(432,456,700,720): tor((X(x)-.010,y9,Z(766)),(1,0,0),[(0,.011),(.0001,.0155),(.020,.0155),(.0201,.011)],'pirinc',6)
    for x in(400,752): ku((X(x),y9-.010,Z(766)),(.016,.004,.040),'celik',pah=.001);[(ku((X(x),yz-.004,Z(766)+s*.030),(.018,.006,.030),'celik',pah=.001),tor((X(x),yz-.007,Z(766)+s*.034),(0,-1,0),[(0,.006),(.004,.006),(.0041,0)],'celik',6)) for s in(-1,1)]
def dolap19(dz,kayit=False):      # 19 inçlik dolap; dz: pano sırası (alttan üste); yerel -y yüz
    W9,H9,D9=.577,1.125,.56;z0=RKB
    ku((0,0,.05),(W9-.04,D9-.06,.10),'siyah',pah=.004,olc=1.);ku((0,0,.275),(W9,D9,.35),'hm_gri',pah=.008,olc=.5);res('rk5',(0,-D9/2-.0008,.285),(1,0,0),(0,0,1),.483,.1726);ku((0,.02,z0+H9/2),(W9,D9-.04,H9),'hm_gri',pah=.010,olc=.5)
    for s in(-1,1): ku((s*(W9/2-.021),-D9/2+.012,z0+H9/2),(.042,.046,H9),'hm_gri',pah=.012,yuz={'-y':'rk_dik'},olc=.5)
    [ku((0,-D9/2+.014,z),(.490,.036,.055),'hm_gri',pah=.004,yuz={'-y':'rk_ray'},olc=.5) for z in(z0+.0275,z0+H9-.0275)];yf=-D9/2+.004;z=z0+.056
    for ad in dz:
        if ad=='kay': h9=730*KYS;KY9.append(z);ku((0,yf+.010,z+h9/2),(.483,.020,h9-.002),'hm_gri',pah=.002,yuz={'-y':'ky_yuz'},olc=.5);kayit9(z,yf);z+=h9;continue
        if ad=='kor': h9=H9-.056-(z-z0)-.001;ku((0,yf+.010,z+h9/2),(.483,.020,h9-.002),'hm_gri',pah=.002,olc=.5);z+=h9;continue
        x0,y0,x1,y1=RKS[ad];h9=(y1-y0)*RK;ku((0,yf+.010,z+h9/2),(.483,.020,h9-.002),'hm_gri',pah=.002,yuz={'-y':ad},olc=.5);X=lambda px:(px-415.5)*RK;Z=lambda py,z=z,y1=y1:z+(y1-py)*RK
        dg=lambda x,y,r,h_=.016:(tor((X(x),yf,Z(y)),(0,-1,0),[(0,r*1.12),(h_*.35,r*1.10),(h_*.36,r*.86),(h_,r*.80),(h_+.0005,0)],'siyah',18))
        vd=lambda x,y:(tor((X(x),yf,Z(y)),(0,-1,0),[(0,.0085),(.003,.0075),(.0045,0)],'krom',9))
        if ad=='rk1':
            ZS9.append(Z(255))
            tor((X(415),yf,Z(259)),(0,-1,0),[(0,.090),(.012,.090),(.016,.086),(.022,.080),(.022,.073),(.004,.069)],'siyah',40);[dg(*a) for a in((271,268,.017,.024),(560,268,.017,.024),(531,204,.011),(531,335,.010),(299,335,.010))];[tor((X(x),yf,Z(y)),(0,-1,0),[(0,.011),(.004,.011),(.0041,.008),(.012,.008),(.0121,.004,'siyah'),(.006,.0035,'siyah'),(.0061,0,'siyah')],'krom',14) for x,y in((242,335),(588,204),(588,335))];[vd(x,y) for x in(196,636) for y in(201,323)]
        elif ad=='rk2':
            for k,cx in enumerate((284,417,551)):
                xx,ww=X(cx),.118;[ku((xx+a,yf-.007,Z(b)),(c_,.016,d_),'siyah',pah=.003) for a,b,c_,d_ in((0,486,ww,.040),(0,402,ww,.010),(-ww/2+.005,437,.010,.072),(ww/2-.005,437,.010,.072))];tor((xx,yf-.015,Z(490)),(0,-1,0),[(0,.005),(.002,.0045),(.0021,0)],'celik',10)
                RKN.append((xx,yf-.003,Z(470)));
                if not kayit: yer(lambda:ibre9(.050,0.),*RKN.pop(),0.,don(-math.radians(47),1))
            [vd(x,y) for x in(196,636) for y in(412,495)]
        elif ad=='rk3': [dg(*a) for a in((288,588,.019,.022),(357,588,.019,.022),(474,588,.019,.022),(543,588,.019,.022),(474,662,.019,.022))];[ku((X(x),yf-.010,Z(662)),(.008,.018,.040),'siyah',don(.42,1),pah=.002) for x in(287,357,543)];[boru([(X(x),yf,Z(y)),(X(x),yf-.016,Z(y)+.007)],.0032,'krom',7) for x,y in((239,623),(416,626),(594,623))];[vd(x,y) for x in(196,636) for y in(583,665)]
        elif ad=='rk4': [ku((X(x),yf-.004,Z(y)),(w,.010,h),'hm_gri',pah=.003,olc=.5) for x,y,w,h in((415,732,.402,.020),(415,908,.402,.018),(237,820,.036,.190),(594,820,.036,.190))];[tor((X(x),yf-.009,Z(824)),(0,-1,0),[(0,.006),(.006,.010),(.012,.010),(.0121,0)],'celik',14) for x in(230,601)];[vd(x,y) for x in(196,636) for y in(755,888)]
        else: [ku((X(x),yf-.003,Z(y)),(.104,.012,.010),'hm_gri',don(.35,0),pah=.003,olc=.5) for x in(287,416,545) for y in(968,988,1008,1027,1047,1067)];[vd(x,y) for x in(196,636) for y in(977,1058)]
        z+=h9
KY9=[];RKN=[];ZS9=[]
def kayit9(z,yf):      # kaydedicinin krom kapağı ve düğmeleri
    X=lambda px:(px-576)*KYS;Z=lambda py:z+(805-py)*KYS;[ku((X(x),yf-.006,Z(y)),(w*KYS,.014,h*KYS),'krom',pah=.002) for x,y,w,h in((576,154,688,22),(576,674,688,20),(242,414,20,500),(910,414,20,500))]
    for x in(300,860): boru([(X(300),yf-.002,Z(234)),(X(860),yf-.002,Z(234))],.0030,'celik',8) if x==300 else boru([(X(300),yf-.002,Z(268)),(X(860),yf-.002,Z(268))],.0030,'celik',8)
    [tor((X(x),yf,Z(y)),(0,-1,0),[(0,.014),(.004,.014),(.0041,.0115),(.016,.0110),(.0165,0)],'siyah',20) for x,y in((180,662),(970,662),(350,748),(800,748))];[(tor((X(x),yf,Z(748)),(0,-1,0),[(0,.0085),(.003,.0085),(.0031,.004)],'krom',6),boru([(X(x),yf,Z(748)),(X(x),yf-.014,Z(748)-.007)],.0026,'krom',7)) for x in(264,888)]
def sandal9(ax,ay):      # mavi ve kırmızı teneke: hidrolik arabanın yağı; sarı ayak pedallı kutu yağlı bezin yeri (yağlı bez kendi kendine ısınır, kapaklı kutuda durur)
    def mavi():
        ku((0,0,.19),(.24,.16,.37),'mavi',pah=.012,yuz={'-y':'tn_mon','+y':'tn_mon','-x':'tn_myn','+x':'tn_myn','+z':'tn_must'},olc=.4);[boru([(-.118,-.078,z),(.118,-.078,z),(.118,.078,z),(-.118,.078,z),(-.118,-.078,z)],.0045,'kursun',5,False) for z in(.006,.374)];boru([(-.075,0,.372),(-.066,0,.402),(-.045,0,.412),(.015,0,.412),(.036,0,.402),(.045,0,.372)],.006,'celik',7);tor((.085,0,.372),(0,0,1),[(0,.024),(.006,.024),(.0061,.019),(.034,.019)],'pirinc',14);tor((.085,0,.396),(.5,0,.8),[(0,.019),(.034,.017),(.0341,.023),(.056,.023),(.0561,0)],'pirinc',14)
    def kirmizi():
        izt((0,0,.0),(0,0,1),[(0,.120),(.006,.124),(.016,.120),(.066,.120),(.071,.123),(.076,.120),(.206,.120),(.211,.123),(.216,.120),(.252,.120),(.258,.124)],'tn_kir',yuk=(0,-1,0),m=30,dik=True);tor((0,0,.258),(0,0,1),[(0,.124),(.020,.114),(.040,.088),(.052,.050),(.056,0)],'kirmizi',30);tor((-.055,0,.280),(0,0,1),[(0,.030),(.036,.030),(.040,.034),(.050,.034),(.0505,0)],'kirmizi',18);[ku((x,0,.345),(.006,.026,.110),'kirmizi',pah=.001) for x in(-.005,.075)];boru([(-.005,0,.392),(.075,0,.392)],.011,'kirmizi',10);boru([(-.080,0,.340),(-.040,0,.346),(.020,0,.330),(.095,0,.318)],.0045,'kirmizi',6);boru([(.0+.0045*math.cos(a)+.004*a,.0045*math.sin(a),.336-.0008*a) for a in np.linspace(0,8*math.pi,50)],.0011,'celik',4)
    def sari():
        izt((0,0,.055),(0,0,1),[(0,.0),(.0001,.150),(.045,.152),(.050,.156),(.055,.152),(.200,.153),(.205,.157),(.210,.153),(.265,.154)],'tn_sar',yuk=(0,-1,0),m=34,dik=True);tor((0,0,.057),(0,0,1),[(0,0,'kursun'),(.0001,.146,'kursun'),(.262,.150)],'kursun',30);[ku((.150*math.cos(a),.150*math.sin(a),.040),(.030,.030,.080),'sari',don(a),pah=.002) for a in(.8,2.35,3.93,5.5)];tor((0,0,.125),(0,0,1),[(0,.157),(.003,.160),(.028,.160),(.031,.157)],'sari',30);ku((0,-.185,.040),(.070,.070,.006),'sari',don(-.35,0),pah=.001);boru([(0,-.160,.050),(0,-.120,.044)],.006,'sari',6);[ku((.03*k-.04,.02*((k*7)%5)-.05,.262+.006*(k%3)),(.10,.075,.022),('kirmizi','kagit','mavi')[k%3],don(k*1.3)@don(.3,0),pah=.008) for k in range(4)]
    yer(mavi,ax,ay,0.,.35);yer(kirmizi,ax+.36,ay-.05,0.,-.2)
    sx,sy=SK9;yer(sari,sx,sy,0.,math.pi/2);par('BezKapak','Kapak',(sx-.150,sy,.322),(0,-1,0),78,lambda:yer(lambda:(tor((0,0,.318),(0,0,1),[(-.030,.157),(-.029,.161),(-.002,.161),(.010,.155),(.016,.120),(.018,0)],'tn_skp',34),ku((0,.150,.326),(.080,.022,.008),'sari',pah=.002)),sx,sy,0.,math.pi/2))
SK9=(-10.95,-4.05)
def PANO_SEKIL():
    yer(basinc9,*P9O,math.pi/2);W=lambda x,y,z:P9O+P9R@np.array((x,y,z));n9=(-1.,0,0)      # eksen duvara bakar: artı açı saat yönü
    for i,(x,y) in enumerate(P9B): p=W(P9X(x),-.110,P9H(y));par('PnB%d'%i,'Ibre',p,n9,0,lambda p=p:yer(lambda:ibre9(.112,0.),*p,math.pi/2))
    for i,(x,y) in enumerate(P9K): p=W(P9X(x),-.0935,P9H(y));par('PnK%d'%i,'Ibre',p,n9,0,lambda p=p:yer(lambda:ibre9(.060,0.),*p,math.pi/2))
    for i,(x,y) in enumerate(P9V): p=W(P9X(x),-.122,P9H(y));par('PnV%d'%i,'Pvana',p,n9,0,lambda p=p,i=i:yer(lambda:cark9(.0455,'kirmizi' if P9VR[i]=='R' else 'siyah',0),*p,math.pi/2))
    yer(lambda:dolap19(('rk5','rk4','rk3','rk2','rk1')),-11.30,RKY[0],0.,math.pi/2);yer(lambda:dolap19(('rk5','rk3','kay','rk2','kor'),True),-11.30,RKY[1],0.,math.pi/2);yer(lambda:dolap19(('rk5','rk3','rk3','rk2','rk1','kor')),-11.30,RKY[2],0.,math.pi/2)
    o=np.array((-11.30,RKY[1],0.));Q=lambda x,y,z:o+P9R@np.array((x,y,z))
    for i,(x,y,z) in enumerate(RKN): p=Q(x,y-.002,z);par('RkN%d'%i,'Ibre',p,n9,0,lambda p=p:yer(lambda:ibre9(.050,0.),*p,math.pi/2))
    z=KY9[0];yf=-.56/2+.004;KX=lambda px:(px-576)*KYS;KZ=lambda py:z+(805-py)*KYS
    H9=356*KYS+.010;p=Q(KX(576),yf-.0035,KZ(470)+0.);par('KyKagit','Kayit',p,n9,0,lambda:yer(lambda:res('ky_kag',(0,0,0),(1,0,0),(0,0,1),480*KYS,H9),*p,math.pi/2))      # 1 cm fazla: oyun kâğıdı 1 cm kaydırıp başa alır, fazlası iki çubuğun ardında kalır
    yer(lambda:[ku((KX(576),yf-.0065,KZ(y)),(500*KYS,.004,.0115),'celik',pah=.001,olc=.5) for y in(281,659)],-11.30,RKY[1],0.,math.pi/2)
    for k,c in enumerate(('iz_kir','iz_mav')): p9=Q(KX(576),yf-.0042-.0012*k,KZ(440));par('KyIz%d'%k,'Rakam',p9,n9,0,lambda p9=p9,c=c:yer(lambda:res(c,(0,0,0),(1,0,0),(0,0,1),.01,.01),*p9,math.pi/2))
    rn=np.random.RandomState(4)
    for k,yy in enumerate((RKY[0],RKY[2])):      # osiloskobun çizgisi: basınç algılayıcısının gürültüsü; oyun yüksekliğini akışa göre değiştirir
        zz=[z for z in ZS9][k];p9=np.array((-11.30,yy,0.))+P9R@np.array((0,yf-.0075,zz));X9=np.linspace(-.058,.058,59);Z9=.012*rn.normal(0,1,59)*(1-(X9/.062)**2);par('RkIz%d'%k,'Kayit',p9,n9,0,lambda p9=p9,Z9=Z9:yer(lambda:[q([(X9[i],0,Z9[i]-.0007),(X9[i+1],0,Z9[i+1]-.0007),(X9[i+1],0,Z9[i+1]+.0007),(X9[i],0,Z9[i]+.0007)],[bol('iz_yes',*t) for t in T4]) for i in range(58)],*p9,math.pi/2))
    for i,(px,c) in enumerate(((360,'kirmizi'),(590,'mavi'))):      # sıfır yeri; oyun x boyunca kaydırır (200 piksel = 500 psi)
        p=Q(KX(px),yf-.004,KZ(440));par('KyKalem%d'%i,'Kayit',p,n9,0,lambda p=p,c=c:yer(lambda:(ku((0,-.004,(440-250)*KYS),(.026,.010,.032),'gri',pah=.002),ku((0,-.011,(440-300)*KYS),(.0055,.0016,.088),'celik',pah=0.),tor((0,-.010,(440-240)*KYS),(0,-1,0),[(0,.004),(.003,.004),(.0031,0)],'pirinc',10),tor((0,-.009,(440-396)*KYS),(0,.10,-1),[(0,.0036),(.012,.0036),(.017,.0020),(.0205,.0006)],c,10)),*p,math.pi/2))
    p=Q((415.5-415.5)*RK,0,0);sandal9(-6.0,2.55)
