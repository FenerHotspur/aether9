# EVI ALIA'NIN ALETLERİ (sahip, 29 Aralık 2026 00:54 "çok jenerikler", 01:11 dokuz resim: Bay3/sahip/01-09): ölçü aleti, uçlar, bağlantı kutusu, darbe kaydedici, iki araba, çelik masa, damga ve etiketler, defter, arama takımı.
# a9_ba_oda.py iki kez çalıştırır: EVI_DOKU() doku sayfası yazılmadan önce, EVI_SEKIL_* biçimler sırasında. Kural: resmin kendi yüzü biçimin üstüne oturur, çıkıntılar gerçek geometridir. Ölçüler türünün olağan boyu (KABUL); fiş aralığı 13 cm oyundan gelir.
EK_='/home/claude/aether9/Kaynak_Varliklar/Florida/Bay3/sahip/';EF_={}
def EVI_DOKU():
    for f in('01_olcu_aleti','02_uclar','03_dugmeler','04_baglanti_kutusu','05_darbe_kaydedici','06_araba','07_masa','08_damga_etiket_defter','09_arama_takimi'): EF_[f[:2]]=cv2.imread(EK_+f+'.jpg').astype('f')
    k_=EF_['01'].shape[1]/2576.
    def al9(n,x0,y0,x1,y1,w=None,h=None): t=EF_[n][int(y0*k_):int(y1*k_),int(x0*k_):int(x1*k_)];w=w or t.shape[1];h=h or t.shape[0];return cv2.resize(t,(w,h),interpolation=cv2.INTER_AREA if w<t.shape[1] else cv2.INTER_CUBIC)
    def egr(n,P,w,h): return cv2.warpPerspective(EF_[n],cv2.getPerspectiveTransform(np.float32(P)*k_,np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_AREA)
    L=[]
    # ölçü aletinin yüzü: resmin kadranı boşaltılır, oyunun gerçek ölçeği (R / (R+10), 0 sağda) çizilir; merkez camın alt kenarı
    m=al9('01',112,418,624,1212,512,794);c=m[70:284,68:448].copy();z=cv2.medianBlur(c.clip(0,255).astype('uint8'),61);z=cv2.medianBlur(z,61).astype('f');kn=np.zeros(c.shape[:2],'f');kn[8:-8,8:-8]=1;kn=cv2.GaussianBlur(kn,(0,0),4)[...,None]
    im=Image.fromarray((z*kn+c*(1-kn)).clip(0,255).astype('uint8')[...,::-1].copy());d=ImageDraw.Draw(im);X0,Y0,R0=190,214,176
    pt=lambda a,r:(X0+r*math.sin(a),Y0-r*math.cos(a));d.line([pt(math.radians(-60+k*2),R0) for k in range(61)],fill=(34,32,32),width=2);d.line([pt(math.radians(-60+k*2),118) for k in range(61)],fill=(150,152,150),width=9)
    for R in(0,.5,1,1.5,2,3,4,5,6,8,10,12,15,20,25,30,40,50,75,100,200,500,1e9): a=math.radians(60-120*R/(R+10.));u=R in(0,2,5,10,20,50,200,1e9);d.line([pt(a,R0),pt(a,R0-(15 if u else 9))],fill=(34,32,32),width=2)
    for R,t in((0,'0'),(2,'2'),(5,'5'),(10,'10'),(20,'20'),(50,'50'),(1e9,'OPEN')): a=math.radians(60-120*R/(R+10.));d.text(pt(a,R0-29),t,font=fo(19),fill=(150,42,34) if R>1e6 else (34,32,32),anchor='mm')
    d.text((X0,150),'OHMS',font=fo(24),fill=(34,32,32),anchor='mm');m[70:284,68:448]=np.asarray(im)[...,::-1].astype('f');L.append(('m_on',m,96))
    L+=[('m_ark',al9('01',1155,420,1660,1212,220,344),104),('m_dug',al9('01',288,895,449,1056,128,128),92),('deri9',al9('01',870,250,938,560,64,300),190)]
    # kaydedici
    L+=[('kk_ic',al9('05',302,985,988,1355,686,370),120),('kk_on',al9('05',1590,546,2284,674,694,128),110),('kk_mandal',al9('05',1698,545,1768,658,70,113),92),('kk_disli',al9('05',356,1050,446,1290,90,240),88)]
    pk=al9('05',520,1240,915,1300,395,60).mean((0,1));g=np.float32(pk)*(1+.02*gr(300,1024,40)+.012*gr(300,1024,1.2))[...,None];im=Image.fromarray(g.clip(0,255).astype('uint8')[...,::-1].copy());d=ImageDraw.Draw(im)
    for c0 in(238,512,786):      # üç yazıcının kâğıdı: ortada sıfır, iki yanda 1, 2, 3 m/sn; oyunun izi 28 mm = 3 m/sn
        for s9 in range(-3,4): x=c0+s9*38;d.line([x,0,x,300],fill=(196,150,120) if s9 else (150,90,70),width=2 if s9 else 3);d.text((x,284),str(abs(s9)),font=fo(20),fill=(120,70,56),anchor='mm')
    [d.line([0,y,1024,y],fill=(222,200,172),width=1) for y in range(0,300,25)];d.text((375,284),'M/SEC',font=fo(17),fill=(120,70,56),anchor='mm');d.text((649,284),'M/SEC',font=fo(17),fill=(120,70,56),anchor='mm');L.append(('kk_kag',np.asarray(im)[...,::-1].astype('f'),205))
    L.append(('kk_cek',dokuma(al9('05',1660,120,2200,310,540,190),300,300),112))
    # bağlantı kutusu: orta fişin kablosu resimden silinir (sol yarının aynası), üç yuvada da iğneler görünür
    b=al9('04',198,122,1092,634,894,512);ay=b[:,:447][:,::-1].copy();b[:165,447:640]=ay[:165,:193];yv=b[140:378,85:310].copy();mk=np.zeros((238,225),'f');cv2.circle(mk,(112,116),104,1,-1);mk=cv2.GaussianBlur(mk,(0,0),2)[...,None]
    for x in(338,593): b[140:378,x:x+225]=yv*mk+b[140:378,x:x+225]*(1-mk)
    L+=[('bk_ust',b,120),('bk_yan',al9('04',1522,414,2344,642,600,166),126),('bk_tapa',al9('04',1856,152,2006,350,150,198),88),('bk_oren',al9('04',700,150,770,250,70,100),210),('bk_yes',dokuma(al9('04',250,190,480,260,230,70),200,200),126)]
    # arabalar
    L+=[('ar_cer',al9('06',135,518,675,544,540,40),140),('ar_bac',al9('06',684,520,703,1060,24,344),140),('ar_cek',al9('06',424,549,671,633,247,84),134),('ar_mat',egr('06',[(172,936),(640,933),(664,1038),(150,1040)],420,300),200)]
    # masa
    L+=[('ms_ust',egr('07',[(1032,132),(2003,255),(1768,452),(680,276)],700,358),104),('ms_gri',egr('07',[(1765,492),(1962,372),(1938,812),(1752,1000)],224,344),124),('ms_cek',egr('07',[(730,378),(1024,427),(1026,556),(736,513)],300,150),122),('ms_orta',egr('07',[(1074,398),(1682,502),(1682,572),(1076,472)],520,80),122),('cetvel',egr('07',[(722,1232),(1150,1080),(1172,1112),(742,1290)],420,64),120)]
    ys=al9('07',430,560,530,640,100,80).mean((0,1));pl=np.clip(gr(200,200,3)-2.3,0,1)[...,None];L.append(('yesil9',np.float32(ys)*(1+.04*gr(200,200,20))[...,None]*(1-pl)+duz((104,84,64),200,200)*pl,92));kp=al9('07',520,1040,640,1160,120,120);L.append(('kupa9',cv2.resize(cv2.GaussianBlur(kp,(0,0),3),(120,120)),92))
    # defter: açık defterin fotoğrafı, üstünde aynı el yazısı (yazının yeri değişmez: Evi'nin sayısı oraya düşer)
    x9,y9,w9,h9=Y['defter'];es=A[y9:y9+h9,x9:x9+w9,:3].astype('f');zm=np.percentile(es.reshape(-1,3),80,0);df=al9('08',1312,762,2142,1346,w9,h9);mu=np.clip(es/zm,0,1);mu=np.where(mu.min(2,keepdims=True)>.90,1.,mu);koy('defter',x9,y9,df*mu,205)
    def etk(t,b9,r,z9):
        im=Image.fromarray(t.clip(0,255).astype('uint8')[...,::-1].copy());d=ImageDraw.Draw(im);d.text((146,158),b9,font=fo(46),fill=r,anchor='mm');[d.line([44,206+38*k,248,206+38*k],fill=tuple(int(v*.8) for v in r),width=2) for k in range(4)];d.text((146,356),z9,font=fo(25),fill=r,anchor='mm');d.text((146,392),'SIGN HERE',font=fo(21),fill=r,anchor='mm');return np.asarray(im)[...,::-1].astype('f')
    L+=[('ek_kir',etk(al9('08',1748,200,2038,656,292,456),'HOLD',(70,12,12),'LOOK AGAIN'),215),('ek_bey',etk(al9('08',2104,212,2394,664,292,456),'ACCEPTED',(30,74,74),'IT CAN GO UP'),215)]
    L+=[('dm_blk',al9('08',226,421,598,519,372,98),150),('dm_sap',al9('08',338,128,486,420,148,292),104),('kt_mur',al9('08',1197,380,1643,664,446,284),150),('kt_kap',al9('08',1197,99,1643,372,446,273),110)]
    L+=[('st_alt',al9('09',452,732,2128,1304,860,294),170),('st_ust',al9('09',446,164,2142,684,620,190),215),('st_gri',al9('09',760,100,1780,150,400,40),130)]
    for ad,x0,y0,x1,y1 in(('d_buy',97,226,284,413),('d_kuc',542,243,690,395),('d_kir',542,650,700,810),('d_sar',2150,650,2312,810),('d_yes',532,1067,692,1230),('d_son',1737,650,1900,810),('d_salt',1362,232,1496,382)): L.append((ad,al9('03',x0,y0,x1,y1,96,96),88))
    L+=[('uc_kir',al9('02',655,238,1257,426,300,94),104),('uc_siy',al9('02',655,644,1257,832,300,94),104),('plaka9',al9('03',1980,1048,2342,1249,180,100),86),('ip9',al9('08',420,720,560,740,60,30)*.62,220)]
    L=[(ad,cv2.resize(t,(430,667),interpolation=cv2.INTER_AREA) if ad=='m_on' else t,p) for ad,t,p in L];L.sort(key=lambda l:-l[1].shape[0]);BN=[(2052,1028,1016,714),(2,3160,4092,934)]      # boş dikdörtgenler; en az artık bırakana konur, kalan ikiye bölünür
    L.sort(key=lambda l:-max(l[1].shape[:2]))
    for ad,t,p in L:
        h,w=t.shape[:2];w9,h9=w+4,h+4;K9=[(min(W-w9,H-h9),i) for i,(X,Y9,W,H) in enumerate(BN) if W>=w9 and H>=h9];assert K9,('sayfa doldu',ad);i9=min(K9)[1];x,y,W,H=BN.pop(i9);assert A[y:y+h,x:x+w,:3].max()==0,('dolu yer',ad,x,y);koy(ad,x,y,t,p)
        BN+=[(x+w9,y,W-w9,h9),(x,y+h9,W,H-h9)] if (W-w9)*h9<(H-h9)*w9 or W-w9<H-h9 else [(x+w9,y,W-w9,H),(x,y+h9,w9,H-h9)]
    y=sat=0
    print('Evi: %d kare, son satir %d'%(len(L),y+sat))
def izt(o,n,L_,ad,yuk=(0,0,1),m=20,u0=0.,u1=1.,dik=False,kapak=None):      # fotoğraftan torna: L_ (yükseklik, yarıçap); resim izleyenden iki yana yansıtılır, boyu profil boyunca (dik: resmin y'si)
    n=np.array(n,float);n/=np.linalg.norm(n);b=np.array(yuk,float);b-=n*(b@n);b/=np.linalg.norm(b);a=np.cross(b,n);o=np.array(o,float);H0,H1=L_[0][0],L_[-1][0];rm=max(r for _,r in L_)
    def U(h,r,f): s=u0+(u1-u0)*(h-H0)/(H1-H0);v=.5+.47*math.sin(f)*r/rm;return bol(ad,v,1-s) if dik else bol(ad,s,v)
    for (h0,r0),(h1,r1) in zip(L_,L_[1:]):
        for j in range(m):
            f0,f1=2*math.pi*j/m,2*math.pi*(j+1)/m;P=lambda h,r,f:o+n*h+r*(b*math.cos(f)+a*math.sin(f))
            if r0<1e-5: q([P(h0,0,0),P(h1,r1,f1),P(h1,r1,f0)][::-1],[U(h0,r1*.3,0),U(h1,r1,f1),U(h1,r1,f0)][::-1])
            elif r1<1e-5: q([P(h0,r0,f0),P(h0,r0,f1),P(h1,0,0)][::-1],[U(h0,r0,f0),U(h0,r0,f1),U(h1,r0*.3,0)][::-1])
            else: q([P(h0,r0,f0),P(h0,r0,f1),P(h1,r1,f1),P(h1,r1,f0)][::-1],[U(h0,r0,f0),U(h0,r0,f1),U(h1,r1,f1),U(h1,r1,f0)][::-1])
def serit(P,w,ad,yan,kal=.0022):      # düz kayış
    P=[np.array(p,float) for p in P];yan=np.array(yan,float);S=[0.]
    for a,b in zip(P,P[1:]): S.append(S[-1]+np.linalg.norm(b-a))
    for i in range(len(P)-1):
        t=P[i+1]-P[i];nn=np.cross(t,yan);nn/=np.linalg.norm(nn);v0,v1=S[i]/S[-1],S[i+1]/S[-1]
        for s9 in(1,-1): A9=[P[i]-yan*w/2,P[i]+yan*w/2,P[i+1]+yan*w/2,P[i+1]-yan*w/2];A9=[p+nn*kal*s9/2 for p in A9];uv=[bol(ad,0,v0),bol(ad,1,v0),bol(ad,1,v1),bol(ad,0,v1)];q(A9 if s9<0 else A9[::-1],uv if s9<0 else uv[::-1])
OW,OH,OD=.19,.2946,.10
def olcer9():      # yerel: x sağ, -y yüz, z yukarı; alt orta sıfırda
    X=lambda px:(px-112)/512.*OW-OW/2;Z=lambda py:OH-(py-418)/794.*OH
    ku((0,OD/2,OH/2),(OW,OD,OH),'m_ark',pah=.007,yuz={'-y':'m_on','+y':'m_ark'},olc=.3);x0,x1,z0,z1=X(172),X(566),Z(708),Z(481)
    for a,b,c_,d_ in((x0-.004,x1+.004,z1,z1+.006),(x0-.004,x1+.004,z0-.005,z0),(x0-.006,x0,z0-.005,z1+.006),(x1,x1+.006,z0-.005,z1+.006)): ku(((a+b)/2,-.003,(c_+d_)/2),(b-a,.008,d_-c_),'m_ark',pah=.0015,olc=.3)
    kx,kz=X(369),Z(975);tor((kx,0,kz),(0,-1,0),[(0,.0285),(.003,.0285),(.0045,.024),(.010,.022)],'siyah',28);disk((kx,-.0101,kz),(0,-1,0),.022,'m_dug',28);ku((kx,-.016,kz),(.013,.013,.058),'m_ark',don(.38,1),pah=.004,olc=.3);ku((kx+.0088,-.0228,kz+.0215),(.0014,.0006,.013),'krem',don(.38,1),pah=0.)
    for px in(193,309,426,543): tor((X(px),0,Z(1140)),(0,-1,0),[(0,.0112),(.004,.0112),(.0045,.0088),(.015,.0088),(.0155,.0060),(.006,.0045,'siyah'),(.0061,0,'siyah')],'pirinc',16)
    tor((X(367),0,Z(787)),(0,-1,0),[(0,.0085),(.002,.0080),(.0028,0)],'pirinc',14);ku((X(367),-.0030,Z(787)),(.0016,.0008,.013),'siyah',pah=0.)
    for s9 in(-1,1): tor((s9*OW/2,OD/2,Z(540)),(s9,0,0),[(0,.0095),(.004,.0085),(.006,0)],'pirinc',14)
    A9=[(-OW/2-.003,OD/2,Z(585)),(-OW/2-.004,OD/2,Z(420)),(-OW/2+.004,OD/2,Z(355))]+[(.079*-math.cos(a),OD/2,OH+.012+.058*math.sin(a)) for a in np.linspace(.35,math.pi-.35,11)]+[(OW/2-.004,OD/2,Z(355)),(OW/2+.004,OD/2,Z(420)),(OW/2+.003,OD/2,Z(585))];serit(A9,.024,'deri9',(0,1,0),.0036)
    for s9 in(-1,1): ku((s9*(OW/2-.002),OD/2,Z(372)),(.010,.032,.020),'pirinc',don(s9*.4,1),pah=.002)
KW9,KD9,KH9=.40,.2157,.098
def kay9():      # darbe kaydedicinin açık gövdesi; yerel: ön alt orta sıfırda, y izleyenden uzağa
    for (x,y,w,d) in((0,.005,KW9,.010),(0,KD9-.005,KW9,.010),(-KW9/2+.005,KD9/2,.010,KD9),(KW9/2-.005,KD9/2,.010,KD9)): ku((x,y,KH9/2),(w,d,KH9),'kk_cek',pah=.003,yuz={'-y':'kk_on'} if y<.01 else None,olc=.3)
    ku((0,KD9/2,.014),(KW9-.01,KD9-.01,.028),'kk_cek',pah=0.,olc=.3);res('kk_ic',(0,KD9/2,.0285),(1,0,0),(0,1,0),KW9-.018,KD9-.018)
    IX=lambda px:((px-302)/686.-.5)*(KW9-.018);IY=lambda py:.009+(1-(py-985)/370.)*(KD9-.018)
    for py in(1178,1269): y=IY(py);tor((IX(500),y,.054),(1,0,0),[(0,0),(.0001,.0275),(.004,.0275)],'siyah',26);tor((IX(500)+.004,y,.054),(1,0,0),[(0,.0245),(IX(922)-IX(500)-.008,.0245)],'krem',30);tor((IX(922)-.004,y,.054),(1,0,0),[(0,.0275),(.004,.0275),(.0041,0)],'siyah',26)
    ya,yb=IY(1269),IY(1178);res('kk_kag',((IX(500)+IX(922))/2,(ya+yb)/2,.0790),(1,0,0),(0,1,0),IX(922)-IX(500)-.010,yb-ya)
    for px in(365,443): ku((IX(px),IY(1168),.062),(.0022,.108,.056),'kk_disli',pah=0.,yuz={'+x':'kk_disli','-x':'kk_disli'})
    for py,z,r9 in((1100,.066,.016),(1150,.055,.022),(1215,.060,.020),(1255,.052,.014)): tor((IX(388),IY(py),z),(1,0,0),[(0,0),(.0001,r9),(.004,r9),(.0041,.004),(.020,.004),(.0201,r9*.6),(.024,r9*.6),(.0241,0)],'pirinc',22)
    for py,z in((1068,.082),(1275,.082),(1068,.044),(1275,.044)): boru([(IX(365),IY(py),z),(IX(443),IY(py),z)],.0026,'celik',8)
    boru([(-KW9/2-.050,IY(1160),.068),(IX(365),IY(1160),.068)],.0042,'pirinc',10)
    for s9 in(-1,1): tor((-KW9/2-.050,IY(1160)+s9*.015,.068-.002),(0,0,1),[(0,.007),(0.0001,.014),(.004,.014),(.0041,.007)],'pirinc',18);ku((-KW9/2-.050,IY(1160),.068),(.010,.022,.004),'pirinc',pah=.001)
    for k9,px in enumerate((599,711,823)):
        x=IX(px);tor((x,IY(1078),.030),(0,0,1),[(0,.0125),(.018,.0125),(.0181,0)],'celik',18);boru([(x+.007*math.cos(a),IY(1078)+.007*math.sin(a),.048+.026*a/31.4) for a in np.linspace(0,31.4,60)],.0011,'celik',5);ku((x,IY(1062),.0835),(.011,.026,.011),'pirinc',pah=.0015);tor((x,IY(1040),.089),(0,0,1),[(0,.0032),(.002,.0030),(.0021,0)],'celik',10);ku((x+.013,IY(1055),.0835),(.016,.005,.005),'celik',pah=.001)
        if k9!=1: kol9(x,IY(1062),IY(1258))
    for s9 in(-1,1): res('kk_mandal',(s9*.108,-.0006,.067),(1,0,0),(0,0,1),.040,.065);ku((s9*.108,-.006,.078),(.026,.012,.018),'celik',pah=.003);ku((s9*.108,-.009,.052),(.020,.006,.034),'celik',don(.12,0),pah=.002)
    boru([(.122,-.012,.066),(.130,-.014,.050),(.127,-.010,.036)],.0006,'celik',5);tor((.127,-.008,.030),(0,-1,0),[(0,0),(.0001,.0085),(.004,.0085),(.0041,0)],'kursun',14)
def kol9(x,y0,y1): L9=y0-y1;q([(x-.0030,y0,.0865),(x-.0009,y1+.012,.0825),(x+.0009,y1+.012,.0825),(x+.0030,y0,.0865)],[bol('celik',*t) for t in T4]);q([(x-.0030,y0,.0855),(x+.0030,y0,.0855),(x+.0009,y1+.012,.0815),(x-.0009,y1+.012,.0815)],[bol('celik',*t) for t in T4]);boru([(x,y1+.013,.0822),(x,y1+.003,.0808),(x,y1,.0792)],.0005,'siyah',4)
def kay9kapak():      # yerel: kapalı duruş; menteşe arkada
    z=KH9+.001;ku((0,KD9/2,z+.040),(KW9+.004,KD9+.004,.008),'kk_cek',pah=.003,olc=.3)
    for (x,y,w,d) in((0,.004,KW9+.004,.010),(0,KD9-.004,KW9+.004,.010),(-KW9/2+.004,KD9/2,.010,KD9),(KW9/2-.004,KD9/2,.010,KD9)): ku((x,y,z+.020),(w,d,.040),'kk_cek',pah=.003,olc=.3)
    ku((0,KD9/2,z+.0355),(KW9-.02,KD9-.02,.001),'kk_cek',pah=0.,olc=.3);boru([(-.072,KD9/2,z+.044),(-.066,KD9/2,z+.070),(-.050,KD9/2,z+.080),(.050,KD9/2,z+.080),(.066,KD9/2,z+.070),(.072,KD9/2,z+.044)],.0075,'kk_cek',10);[ku((s9*.074,KD9/2,z+.046),(.034,.022,.005),'kk_cek',pah=.002,olc=.3) for s9 in(-1,1)]
    [ku((s9*.108,-.004,z+.014),(.030,.006,.026),'celik',pah=.002) for s9 in(-1,1)];[boru([(s9*.12-.02,KD9+.004,z+.002),(s9*.12+.02,KD9+.004,z+.002)],.005,'celik',8) for s9 in(-1,1)]
BW9,BH9,BD9=.46,.2634,.112
def kutu9():      # bağlantı kutusu; yerel: x sağ, -y kapak yüzü, z yukarı; alt orta sıfırda
    X=lambda px:(px-645)/894.*BW9;Z=lambda py:(634-py)/512.*BH9
    ku((0,.007,BH9/2),(BW9,.014,BH9),'bk_yes',pah=.004,yuz={'-y':'bk_ust'},olc=.3);ku((0,.020,BH9/2),(BW9+.004,.012,BH9+.004),'bk_yes',pah=.004,olc=.3);ku((0,.026+(BD9-.026)/2,BH9/2),(BW9-.026,BD9-.026,BH9-.026),'bk_yes',pah=.006,yuz={'+x':'bk_yan','-x':'bk_yan'},olc=.3)
    B9=[(227,153),(504,152),(785,152),(1063,153),(222,378),(1067,378),(227,604),(506,606),(785,606),(1063,604)]
    for px,py in B9: tor((X(px),0,Z(py)),(0,-1,0),[(0,.0100),(.0015,.0100),(.0016,.0085),(.0075,.0085),(.0085,.0065),(.0086,0)],'celik',6 if px%2 else 14);ku((X(px),-.0086,Z(py)),(.0016,.0012,.014),'siyah',don(px*.7,1),pah=0.)
    for (a,b) in((0,1),(2,3),(3,5),(4,6),(6,7),(8,9)): p,r=[(X(B9[i][0]),-.0055,Z(B9[i][1])) for i in(a,b)];n9=9;boru([tuple(np.array(p)+(np.array(r)-np.array(p))*t+np.array((0,-.0012*math.sin(t*25),.0045*(1 if a<3 else -1)*(1-2*t)))) for t in np.linspace(0,1,n9)],.0008,'krom',5)
    for px in(395,647,903): tor((X(px),0,Z(378)),(0,-1,0),[(0,.0545),(.0035,.0545),(.0036,.0480),(.0170,.0480),(.0172,.0415),(.0010,.0412)],'celik',30);tor((X(px),0,Z(378)),(0,-1,0),[(.006,.0488),(.0062,.0480)],'celik',30)
    for s9 in(-1,1): [ku((s9*(BW9/2+.012),BD9-.008,z),(.044,.012,.040),'bk_yes',pah=.005,olc=.3) for z in(.06,.20)]
def fis9(c,un,dk):      # tek fiş: tırtıklı gövde resimden, örgülü kablo ve ipi; c gövdenin tabanı
    izt(c,un,[(0,0),(.0001,.0470),(.022,.0475),(.024,.0420),(.036,.0420),(.0365,.0455),(.056,.0455),(.058,.0380),(.064,.0300)],'bk_tapa',yuk=dk,m=28,dik=True)
    P=[c+un*.060,c+un*.095,c+un*.120+dk*.020,c+un*.128+dk*.060,c+un*.110+dk*.115,c+un*.060+dk*.165,c-un*.020+dk*.200];Q9=[]
    for i in range(len(P)-1):
        p0,p1,p2,p3=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,len(P)-1)]
        for t in np.linspace(0,1,5)[:-1 if i<len(P)-2 else None]: Q9.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    boru(Q9,.0215,'bk_oren',14)
    for i in range(2,len(Q9)-1,3): t=Q9[i+1]-Q9[i-1];t/=np.linalg.norm(t);tor(Q9[i],t,[(-.0022,.0218),(-.0015,.0238),(.0015,.0238),(.0022,.0218)],'ip9',16)
def araba9(L9,W9,H9,kol=True,cek=True):      # iki raflı çelik araba (resim 06); yerel: orta altta, uzun kenar y
    for sx in(-1,1):
        for sy in(-1,1):
            ku((sx*(W9/2-.002),sy*(L9/2-.020),.13+(H9-.13)/2+.012),(.004,.040,H9-.13+.024),'ar_bac',pah=0.,yuz={'+x':'ar_bac','-x':'ar_bac'});ku((sx*(W9/2-.020),sy*(L9/2-.002),.13+(H9-.13)/2+.012),(.040,.004,H9-.13+.024),'ar_bac',pah=0.,yuz={'+y':'ar_bac','-y':'ar_bac'})
            x,y=sx*(W9/2-.035),sy*(L9/2-.045);[ku((x+t*.022,y,.090),(.003,.036,.075),'celik',pah=0.) for t in(-1,1)];ku((x,y,.128),(.050,.050,.006),'celik',pah=.001);tor((x-.014,y,.060),(1,0,0),[(0,.018),(.0001,.052),(.003,.060),(.025,.060),(.028,.052),(.0281,.018)],'lastik',26);tor((x-.026,y,.060),(1,0,0),[(0,0),(.0001,.008),(.052,.008),(.0521,0)],'celik',10)
    for z in(.150,H9-.020):
        for sx in(-1,1): n9=max(1,round(L9/.7));[ku((sx*(W9/2-.003),-L9/2+(k+.5)*L9/n9,z+.010),(.004,L9/n9,.045),'ar_cer',pah=0.,yuz={'+x':'ar_cer','-x':'ar_cer'}) for k in range(n9)]
        for sy in(-1,1): ku((0,sy*(L9/2-.003),z+.010),(W9,.004,.045),'ar_cer',pah=0.,yuz={'+y':'ar_cer','-y':'ar_cer'})
        ku((0,0,z-.004),(W9-.008,L9-.008,.012),'ar_cer',pah=0.);n9=max(1,round(L9/.8));[res('ar_mat',(0,-L9/2+(k+.5)*L9/n9,z+.0025),(0,1,0),(-1,0,0),L9/n9-.006,W9-.016) for k in range(n9)]
    if cek: ku((W9/2-.21,L9/2-.27,H9-.085),(.40,.40,.095),'ar_cer',pah=.002,yuz={'+x':'ar_cek'},olc=.5);tor((W9/2-.012,L9/2-.27,H9-.078),(1,0,0),[(.002,.034),(.008,.032),(.015,.022),(.018,0)],'celik',18)
    if kol: boru([(-W9/2+.02,L9/2-.01,H9),(-W9/2+.02,L9/2+.03,H9+.09),(-W9/2+.05,L9/2+.055,H9+.13),(W9/2-.05,L9/2+.055,H9+.13),(W9/2-.02,L9/2+.03,H9+.09),(W9/2-.02,L9/2-.01,H9)],.0145,'ar_cer',12)
def takim9():      # açık arama takımı (resim 09); yerel: tabanın ortası, uzun kenar x, kapak +y'ye yatık
    W9,D9=.72,.245;ku((0,0,.018),(W9,D9,.036),'st_gri',pah=.006,olc=.5);[ku((x,y,.044),(w,d,.020),'st_gri',pah=.003,olc=.5) for x,y,w,d in((0,-D9/2+.004,W9,.008),(0,D9/2-.004,W9,.008),(-W9/2+.004,0,.008,D9),(W9/2-.004,0,.008,D9))];res('st_alt',(0,0,.0368),(1,0,0),(0,1,0),W9-.014,D9-.014)
    X=lambda px:((px-452)/1676.-.5)*(W9-.014);YY9=lambda py:(.5-(py-732)/572.)*(D9-.014)
    tor((X(598),YY9(847),.040),(0,0,1),[(0,.0335),(.004,.0335),(.0041,.031),(.0042,0,'krom')],'celik',30);boru([(X(760),YY9(829),.044),(X(1310),YY9(829),.044)],.0062,'celik',12);tor((X(1031),YY9(929),.050),(1,0,0),[(0,0),(.0001,.0175),(.016,.0185),(.034,.0145),(.105,.0145),(.110,.0165),(.132,.0165),(.1321,0)],'krom',20)
    boru([(X(600),YY9(1174),.050),(X(1150),YY9(1174),.050)],.0125,'celik',14);tor((X(1156),YY9(1174),.050),(1,0,0),[(0,0),(.0001,.0165),(.106,.0165),(.1061,0)],'kursun',18);tor((X(1000),YY9(1174),.050),(0,0,1),[(0,.036),(.012,.036),(.014,.033)],'celik',30);disk((X(1000),YY9(1174),.0642),(0,0,1),.033,'kadran',30,(0,1,0));tor((X(565),YY9(1174),.040),(0,0,1),[(0,.021),(.020,.021),(.0201,.011),(.026,.010),(.0261,0)],'celik',22)
    tor((X(1537),YY9(1130),.038),(0,0,1),[(0,0),(.0001,.028),(.010,.028),(.011,0)],'cam9' if 'cam9' in Y else 'krom',4) if 0 else None
    n=len(V);e9=1.15;[ku((x,y,z),(w,d,h),'st_gri',pah=.003,olc=.5) for x,y,z,w,d,h in((0,D9/2,.004,W9,D9,.008),)];res('st_ust',(0,D9/2,-.0005),(1,0,0),(0,-1,0),W9-.03,D9-.03);[ku((x,y,-.014),(w,d,.030),'st_gri',pah=.003,olc=.5) for x,y,w,d in((0,.004,W9,.008),(0,D9-.004,W9,.008),(-W9/2+.004,D9/2,.008,D9),(W9/2-.004,D9/2,.008,D9))]
    M9=don(e9,0);V[n:]=[tuple(M9@np.array(p)+np.array((0,D9/2+.002,.056))) for p in V[n:]]
def etiket9(ad,c,a=0.,z=0.):      # köşesi kesik karton etiket, pirinç halkası, bükülmüş teli; c: merkez, yazısı +y'den okunur
    w,h=.082,.128;K9=[(-.5,-.5),(.5,-.5),(.5,.36),(.36,.5),(-.36,.5),(-.5,.36)];M9=don(a);P=[M9@np.array((-u*w,-v*h,z))+np.array(c) for u,v in K9];q(P,[bol(ad,.5+u*.98,.5-v*.98) for u,v in K9])
def etiketler9(ad,c): [etiket9(ad,c,a,.0008*k) for k,a in enumerate((.10,-.07,.03))]
def masa9(MX,MY,MH):      # çelik müdür masası (resim 07): çekmeceler oturanın yanında (+y)
    ku((MX,MY,MH-.028),(1.70,.80,.054),'ms_gri',pah=.012,olc=1.);res('ms_ust',(MX,MY,MH+.0006),(-1,0,0),(0,-1,0),1.672,.772);[boru([(MX+a*.84,MY+b*.39,MH-.004),(MX+c_*.84,MY+d_*.39,MH-.004)],.0065,'celik',8) for a,b,c_,d_ in((-1,-1,1,-1),(1,-1,1,1),(1,1,-1,1),(-1,1,-1,-1))]
    x=MX+.60;ku((x,MY,.40),(.44,.72,.64),'ms_gri',pah=.008,olc=1.);[(ku((x,MY+.366,z),(.40,.018,.186),'ms_gri',pah=.004,yuz={'+y':'ms_cek'},olc=1.),boru([(x-.055,MY+.375,z+.022),(x-.052,MY+.398,z+.022),(x+.052,MY+.398,z+.022),(x+.055,MY+.375,z+.022)],.0055,'celik',8)) for z in(.195,.39,.585)]
    ku((MX-.13,MY+.33,MH-.105),(.98,.04,.10),'ms_gri',pah=.004,yuz={'+y':'ms_orta'},olc=1.);ku((MX,MY-.34,.45),(1.56,.02,.54),'ms_gri',pah=.003,olc=1.);ku((MX-.80,MY,.42),(.03,.72,.68),'ms_gri',pah=.004,olc=1.)
    [tor((MX+a*.80,MY+b*.33,0),(0,0,1),[(0,.022),(.015,.022),(.016,.026),(.10,.034)],'ms_gri',12) for a in(-1,1) for b in(-1,1)]
def lamba9(x,y,z,hx,hy):      # yeşil boyunlu masa lambası
    tor((x,y,z),(0,0,1),[(0,.092),(.010,.094),(.020,.086),(.030,.055),(.040,.020),(.055,.016),(.0551,0)],'yesil9',28);d=np.array((hx,hy,0.));P=[np.array((x,y,z+.05)),np.array((x,y,z+.16))-d*.02,np.array((x,y,z+.30))+d*.02,np.array((x,y,z+.40))+d*.09,np.array((x,y,z+.42))+d*.17];boru([tuple(p) for p in P],.0085,'pirinc',10)
    o=np.array((x,y,z+.425))+d*.17;n=d*.35-np.array((0,0,1.));tor(o,n,[(-.02,.012),(0,.030),(.020,.058),(.050,.080),(.082,.088),(.0821,.084),(.050,.074,'beyaz'),(.022,.030,'beyaz'),(.0221,.028,'isik'),(.060,.024,'isik'),(.068,0,'isik')],'yesil9',28)
def masaustu9(MX,MY,MH):
    kx,ky=MX-.36,MY-.22;izt((kx,ky,MH+.001),(0,0,1),[(0,0),(.0001,.036),(.006,.041),(.088,.043),(.094,.044)],'kupa9',yuk=(0,1,0),m=26,dik=True);tor((kx,ky,MH+.001),(0,0,1),[(.094,.044),(.0942,.039),(.030,.037),(.0301,0,'kahve9' if 'kahve9' in Y else 'supurge')],'kupa9',26);boru([(kx-.042,ky,MH+.078),(kx-.070,ky,MH+.076),(kx-.078,ky,MH+.050),(kx-.066,ky,MH+.026),(kx-.042,ky,MH+.024)],.0065,'kupa9',10)
    ku((MX-.34,MY+.22,MH+.006),(.30,.046,.010),'krem',don(.18),pah=.001);o=np.array((MX-.34,MY+.22,MH+.0114));D=don(.18);res('cetvel',o,D@np.array((-1.,0,0)),D@np.array((0,-1.,0)),.30,.044);ku(tuple(o+D@np.array((.03,0,.002))),(.030,.052,.004),'celik',D,pah=.001)
    for k,a in enumerate((.35,.52)): p=np.array((MX-.03+.05*k,MY+.27,MH+.0045));d=np.array((math.cos(a),math.sin(a)*.4,0));d/=np.linalg.norm(d);tor(p,d,[(-.085,0),(-.0849,.0035),(-.074,.0036,'kirmizi'),(-.0739,.0038,'pirinc'),(-.062,.0038,'pirinc'),(-.0619,.0036),(.070,.0036),(.086,.0010,'kutu'),(.091,0,'siyah')],'sari',6)
    ku((MX+.10,MY-.27,MH+.007),(.060,.026,.013),'mercan',don(.4),pah=.004)
    tor((MX-1.10,MY+.10,0),(0,0,1),[(0,0),(.001,.125),(.02,.128),(.30,.158),(.305,.162),(.312,.160),(.3121,.150),(.02,.120),(.0201,0)],'zeytin',30)
def zil9(MX,MY,MH): o=(MX+.24,MY-.27,MH);tor(o,(0,0,1),[(0,.043),(.004,.044),(.010,.040),(.014,.034),(.0141,.031,'siyah'),(.018,.031,'siyah'),(.0181,.037),(.030,.035),(.042,.026),(.049,.012),(.050,.004),(.058,.004),(.0581,.009),(.061,.009),(.0615,0)],'pirinc',28)
