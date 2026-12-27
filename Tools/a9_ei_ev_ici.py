# THOMAS'IN EVİ, alt kat içi: oturma odası, mutfak, çalışma odası (sahibin ev paketi, resim 03 ve 11) -> Paket/EvIci/T_EI_Esya.png + /tmp/t/ei.blend
#   python3 Tools/a9_ei_ev_ici.py;  python3 Tools/a9_oda_pisir.py ei pisir      Eksen dıştaki evinki (a9_ev_ev.py): +X arkaya, +Y sola, ön duvar x=0; burada z=0 döşemedir. Pencereler gerçekten açıktır: tarla oyunun kendi tarlasıdır.
# Resimden bilerek farklı: mutfaktaki plastik kahve makinesi ve ekmek fırını yoktur (1970'ler sonrası), yerine ocak üstü cezve ve ekmek kutusu; çerçevedeki kalkış fotoğrafı yerine bizim çizimimiz.
h0=open('/home/claude/aether9/Tools/a9_lb_lobi.py',encoding='utf-8').read();exec(h0[:h0.index("cizim('saat'")].replace("Paket/Lobi/","Paket/EvIci/"));os.makedirs(K,exist_ok=True)
yk=open('/home/claude/aether9/Tools/a9_yk_oda.py',encoding='utf-8').read();exec(yk[yk.index("EL=lambda z"):yk.index("def kagitz(")]);exec(yk[yk.index("def foto(n):"):yk.index("for n in range(3): cizim('foto%d'%n")])
W1=im_=lambda n:cv2.imread('/home/claude/aether9/Kaynak_Varliklar/Paketler_2612/ev/asil/'+n+'.jpg');P11=W1('paket/11_farmhouse_study');P3=W1('03_oturma_mutfak')
Y2=lambda n,W,H,k=1.:cv2.resize(cv2.imread('/home/claude/aether9/Kaynak_Varliklar/Paket/Yuzey2/'+n+'.png'),(W,H),interpolation=cv2.INTER_AREA).astype('f')*k
def pers(I,P,w,h): return cv2.warpPerspective(I,cv2.getPerspectiveTransform(np.float32(P),np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_CUBIC).astype('f')
# --- resimden: kitap rafları (11)
for i,(p,k_) in enumerate((([(3,72),(302,92),(302,172),(3,172)],1.5),([(3,196),(302,200),(302,280),(3,284)],1.35),([(3,312),(302,312),(302,388),(3,402)],1.15),([(3,424),(302,414),(302,500),(3,520)],1.10))): yuzey('raf%d'%i,2424+(i%2)*624,(i//2)*174,620,170,pers(P11,p,620,170)*k_,190)
# --- yüzeyler
N=508
YM_=np.rot90(cv2.imread('/home/claude/aether9/Kaynak_Varliklar/Paket/Yuzey2/mese2.png'));yuzey('parke',2,446,1016,N,cv2.resize(np.hstack([YM_,YM_]),(1016,N),interpolation=cv2.INTER_AREA).astype('f')*.80,96);yuzey('siva',1026,446,N,N,Y2('siva2',N,N,.93)*np.float32((.95,1.,1.02)),205);yuzey('karo',1538,446,N,N,Y2('lino2',N,N,.94),110)
yuzey('lambri',2050,446,900,300,Y2('lambri',900,500,.92)[60:360],130);yuzey('pano',2050,750,900,204,Y2('lambri',900,500,.90)[150:354],140)
# kanepe kumaşı: sahibin oturma odası resmindeki orta sırt minderi; düzeltilir, gölgesi alınır, üstüne dokuma ipliği
P03=cv2.imread('/home/claude/aether9/Kaynak_Varliklar/Paketler_2612/ev/asil/03_oturma_mutfak.jpg');t=pers(P03,[(387,437),(474,427),(489,498),(403,513)],508,508);g_=cv2.GaussianBlur(t,(0,0),130);t*=g_.mean((0,1))/g_;t+=(t-cv2.GaussianBlur(t,(0,0),5))*.9
do_=((np.add.outer(np.arange(N),np.arange(N))//2)%2)[...,None];t=t*(1.42+.10*(do_-.5))*(1+.09*ncd(N,N,1.1)+.05*ncd(N,N,30))[...,None];yuzey('ekose',2954,446,N,N,t,240)
ha=np.zeros((N,N,3),'f');yy,xx=np.mgrid[:N,:N];r_=np.hypot(xx-N/2,yy-N/2)/N*2;RH_=[(96,112,132),(70,84,140),(92,104,88),(120,150,168),(70,70,84),(110,120,100)]
for i in range(26): m=(r_>=i/26)&(r_<(i+1)/26);ha[m]=RH_[(i*5)%6]
an=np.arctan2(yy-N/2,xx-N/2);ha*=(1+.16*np.sin(an*70+np.floor(r_*26)*2.2)+.05*ncd(N,N,1.2))[...,None];yuzey('kilim',3466,446,N,N,ha*1.02,245)
def tul(d,e,k): d.rectangle([0,0,300,500],fill=(226,216,192))
cizim('tul',3976,446,116,500,(226,216,192),tul,235);A[446:946,3976:4092,:3]=np.clip(pers(P03,[(173,82),(261,97),(258,424),(176,430)],116,500)*1.10,0,255)      # perde: aynı resimden, ışığı arkadan almış dantel
# --- çizimler: kendi roket çizimimiz, manzara, gazete, takvim, defter, harita
for i in range(2): cizim('cizim%d'%i,i*604,0,600,440,MV,cizit(i),110)
def man(n):
    def f(d,e,k):
        r=np.random.default_rng(70+n);d.rectangle([0,0,360,280],fill=(204,190,152));d.rectangle([36,32,324,248],fill=(196,196,170));[d.line([(36,32+j),(324,32+j)],fill=(int(206-j*.3),int(200-j*.35),int(170-j*.4))) for j in range(120)];d.polygon([(36,150),(120,128),(210,146),(324,122),(324,248),(36,248)],fill=(122,120,78));d.polygon([(150,248),(190,170),(204,150),(214,150),(226,176),(250,248)],fill=(150,164,158))
        for x,h in((70,70),(92,50),(286,84),(306,60)): d.line([x,190,x,190-h*.4],fill=(70,54,38),width=5);[d.ellipse([x-22+r.normal(0,8)-10,190-h-14+r.normal(0,10),x+22+r.normal(0,8),190-h*.45+r.normal(0,8)],fill=(int(92+r.normal(0,10)),int(92+r.normal(0,10)),52)) for _ in range(6)]
    return f
for i in range(2): cizim('manzara%d'%i,1212+364*i,0,360,280,(204,190,152),man(i),110)
def gaz(d,e,k): d.rectangle([0,0,300,400],fill=(222,216,198));d.text((150,34),'THE COURIER',font=GA(38),fill=(30,30,32),anchor='mm');d.line([10,60,290,60],fill=(40,40,40),width=2);d.text((150,86),'TOMORROW, 9.32',font=Fk(30),fill=(30,30,32),anchor='mm');[d.line([16+96*c,120+9*i,100+96*c-(i%5==4)*30,120+9*i],fill=(120,118,112),width=2) for c in range(3) for i in range(30) if not(c<2 and i<13)];d.rectangle([16,114,196,232],fill=(130,128,120));d.polygon([(100,120),(110,140),(110,224),(90,224),(90,140)],fill=(216,212,200))
cizim('gazete',1940,0,300,400,(222,216,198),gaz,225)
def nt(d,e,k): d.rectangle([0,0,180,240],fill=(246,232,170));[d.text((14,28+27*i),s,font=GA(20),fill=(40,48,110),anchor='lm') for i,s in enumerate(('Dad,','we are on the beach','already. Mum took','the small radio.','Soup in the icebox.','Porch light stays on.','','N.'))]
cizim('not',2244,0,176,240,(246,232,170),nt,220)
def hrt(d,e,k):                                                               # yıldız haritası: kutup çevresi, çizgiler ve kurşun kalem
    d.rectangle([0,0,600,440],fill=(228,218,190));[d.ellipse([300-r,220-r,300+r,220+r],outline=(150,140,120)) for r in(60,120,180)];[d.line([300,220,300+190*math.cos(a),220+190*math.sin(a)],fill=(176,166,144)) for a in np.arange(0,6.28,.5236)];r=np.random.default_rng(12)
    for _ in range(170): a,q_=r.uniform(0,6.28),190*r.random()**.5;s=r.choice([1,1,2,3]);d.ellipse([300+q_*math.cos(a)-s,220+q_*math.sin(a)-s,300+q_*math.cos(a)+s,220+q_*math.sin(a)+s],fill=(40,44,60))
    B=[(300,220),(322,196),(338,170),(352,150),(382,146),(392,116),(360,120),(352,150)];d.line(B,fill=(40,60,120),width=2);[d.ellipse([x-4,y-4,x+4,y+4],fill=(30,40,80)) for x,y in B];d.arc([230,60,520,330],200,330,fill=(180,50,40),width=3);d.text((470,70),'here',font=GA(26),fill=(180,50,40),anchor='mm')
for n in range(3): cizim('foto%d'%n,3180+184*n,1064,180,150,(238,232,214),(lambda n:lambda d,e,k:None)(n),110);I_=Image.new('RGB',(360,300));foto(n)(ImageDraw.Draw(I_),None,1);A[1064:1214,3180+184*n:3360+184*n,:3]=np.asarray(I_.resize((180,150),Image.LANCZOS))[:,:,::-1]
cizim('yildiz',3672,0,420,300,(228,218,190),lambda d,e,k:None,200);I_=Image.new('RGB',(600,440));hrt(ImageDraw.Draw(I_),None,1);A[0:300,3672:4092,:3]=np.asarray(I_.resize((420,300),Image.LANCZOS))[:,:,::-1]
kaz=lambda h,w:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=26,sigmaY=.7)*.4
RN=(('ceviz',(98,58,32),100,.1,None),('koyuahsap',(66,40,26),96,.1,None),('mese',(150,104,60),110,.1,None),('beyaz',(226,222,206),110,0,None),('emaye',(222,206,140),84,.15,None),('su_yesili',(122,176,166),70,.15,None),('pirinc',(172,138,74),76,.05,kaz),('krom',(176,180,178),64,0,kaz),('celik',(172,174,170),66,0,kaz),('kahve',(46,28,18),70,0,None),
 ('siyah',(24,24,25),84,0,None),('koyu',(44,44,44),170,0,None),('bej',(206,190,152),90,.1,None),('abajur',(232,214,176),200,0,None),('yesilcam',(34,110,66),66,0,None),('deri',(120,66,34),110,.3,None),('formika',(196,190,166),84,.1,None),('kirmizi',(160,44,34),100,.1,None),('orgu',(150,120,104),245,0,None),('perde',(214,204,180),235,0,None),('camkase',(180,196,190),66,0,None),('kot',(66,86,116),240,.1,None),('hasir',(176,146,92),220,.1,None),('tavan',(228,222,206),215,.0,None))
for i,(ad,c,p,as_,uz) in enumerate(RN): koy(ad,c,(i%9)*254,960+212*(i//9),250,208,p,as_,.018 if ad in('beyaz','tavan') else .05,uz)
# kitap sırtları gerçek kutu için
def krk(d,e,k):
    r=np.random.default_rng(4);x=0
    while x<500: w=int(r.integers(18,40));c=[(110,50,44),(44,62,84),(140,120,84),(60,84,66),(84,64,46),(160,146,116)][int(r.integers(6))];d.rectangle([x,0,x+w-2,160],fill=c);[d.line([x+3,y,x+w-5,y],fill=tuple(int(v*1.5) for v in c),width=2) for y in(20,30,130)];x+=w
cizim('sirtlar',2296,960,500,160,(40,30,24),krk,170)
def dgm(d,e,k): [ (d.rectangle([4+j*37,4+i*37,36+j*37,36+i*37],fill=(40,40,42)),d.ellipse([7+j*37,7+i*37,33+j*37,33+i*37],fill=(226,222,206)),d.text((20+j*37,20+i*37),'QWERTYUIOPASDFGHJKL.ZXCVBNM,.-'[i*10+j],font=Fk(20),fill=(30,30,32),anchor='mm')) for i in range(3) for j in range(10)]
cizim('tuslar',2800,960,376,120,(30,30,32),dgm,110)
cizim('isik',3180,960,200,100,(255,226,170),lambda d,e,k:e.rectangle([0,0,200,100],fill=255),30)
A[:,:,3]=np.where((A[:,:,3]>40)&(A[:,:,3]<62),62,A[:,:,3]);cv2.imwrite(K+'T_EI_Esya.png',A[:2048])
exec(h0[h0.index("def bol(ad,a,b,k=2):"):h0.index("dose_('terra'")]);ISK=[]
# ================================================ geometri.  X0..X1 ana gövde, mutfak çıkması arkada
X0,X1,YS,YL,ZT=.10,7.50,-5.30,5.30,2.95;KX1,KY0,KY1,KZ=10.50,-5.30,-1.50,2.55;BY=1.15       # BY: oturma ile çalışma odası arası duvar
dose_('parke',(X0,YS,0),(0,1,0),(1,0,0),YL-YS,X1-X0,3.4,1.7);dose_('karo',(X1,KY0,.0),(1,0,0),(0,1,0),KX1-X1,KY1-KY0,1.84,1.84)
izgara('siva',(X0,YL,ZT),(1,0,0),(0,-1,0),X1-X0,YL-YS,2.6);izgara('siva',(X1,KY1,KZ),(1,0,0),(0,-1,0),KX1-X1,KY1-KY0,1.5)
def duvar(o,u,L,H,delik=(),alt='lambri',lh=.92,ust='siva'):                     # o sol alt köşe (bakana göre), u sağa; delik: (a0,a1,z0,z1). altta ahşap kaplama, üstte sıva
    o,u=np.array(o,float),np.array(u,float);A_=sorted({0.,L,*[a for d in delik for a in d[:2]]});v=np.array((0,0,1.))
    for a0,a1 in zip(A_,A_[1:]):
        m=(a0+a1)/2;D=[(z0,z1) for d0,d1,z0,z1 in delik if d0<m<d1];Z=[(0,H)]
        for z0,z1 in D: Z=[(p,min(r_,z0)) for p,r_ in Z if p<z0]+[(max(p,z1),r_) for p,r_ in Z if r_>z1]
        for p,r_ in Z:
            for c0,c1,ad,du,dv in((0,lh,alt,1.35,.92),(lh,H,ust,2.0,2.0)):
                b0,b1=max(p,c0),min(r_,c1)
                if b1-b0>1e-3: dose_(ad,o+u*a0+v*b0,u,v,a1-a0,b1-b0,du,dv)
    n=np.cross(u,v)
    for a0,a1 in zip(A_,A_[1:]):
        if any(d0<(a0+a1)/2<d1 and z0<lh<z1 for d0,d1,z0,z1 in delik): continue
        c=o+u*(a0+a1)/2
        if alt=='lambri': ku(c+n*.012+v*(lh+.01),np.abs(u)*(a1-a0)+np.abs(n)*.03+v*.045,'ceviz')
        ku(c+n*.010+v*.07,np.abs(u)*(a1-a0)+np.abs(n)*.02+v*.14,'ceviz' if alt!='siva' else 'emaye')
    ku(o+u*L/2+n*.02+v*(H-.04),np.abs(u)*L+np.abs(n)*.04+v*.07,'ceviz')
def pencere(c,u,n,w,h,perde=True,cer='ceviz'):                                   # c alt orta, u sağa, n içeri; duvar kalınlığı dışarı doğru; cam yok, çıtalar var
    c,u,n=(np.array(t,float) for t in(c,u,n));v=np.array((0,0,1.));kt=lambda a,b,z,la,lb,lz,ad:ku(c+u*a+n*b+v*z,np.abs(u)*la+np.abs(n)*lb+v*lz,ad)
    for s in(-1,1): kt(s*(w/2+.055),.012,h/2,.11,.035,h+.02,cer);kt(s*(w/2-.0),-.05,h/2,.02,.12,h,cer)
    kt(0,.012,h+.06,w+.26,.04,.12,cer);kt(0,.03,-.02,w+.26,.09,.045,cer);kt(0,-.05,h,w,.12,.02,cer);kt(0,.008,-.09,w+.18,.02,.10,cer)
    for a,b,l_,z in((-w/2+.03,-.045,.045,h/2),(w/2-.03,-.045,.045,h/2),(0,-.05,.022,h/2)): kt(a,b,z,l_,.035,h,cer)
    for z,k_ in((.025,.05),(h/2,.055),(h-.025,.05),(h/4,.02),(3*h/4,.02)): kt(0,-.045,z,w,.035,k_,cer)
    if perde:
        boru([c+u*(-w/2-.24)+n*.075+v*(h+.10),c+u*(w/2+.24)+n*.075+v*(h+.10)],.011,'pirinc',6);nk=44
        for s in(-1,1):
            for i in range(nk):
                f=lambda j,g:(s*(w/2+.21-g*j/nk),.075+.0085*math.sin(j*.785)+.004*math.sin(j*.37+s));ge=.30+.09*w;(a0,b0),(a1,b1)=f(i,ge),f(i+1,ge);(c0_,d0_),(c1_,d1_)=f(i,ge*1.07),f(i+1,ge*1.07);P=[c+u*c0_+n*d0_*1.1+v*(-.14),c+u*c1_+n*d1_*1.1+v*(-.14),c+u*a1+n*b1+v*(h+.12),c+u*a0+n*b0+v*(h+.12)];uv=[(i/nk,1),((i+1)/nk,1),((i+1)/nk,0),(i/nk,0)]
                q(P,[bol('tul',*t) for t in uv]);q([p_-n*.004 for p_ in P[::-1]],[bol('tul',*t) for t in uv[::-1]])
# ön duvar (x=X0, odadan bakınca sağ el -Y... u=(0,1,0) normal +X)
FW=((-3.75,-2.75,.70,2.50),(-.50,.50,0,2.12));duvar((X0,YS,0),(0,1,0),BY-YS,ZT,[(a-YS,b-YS,c,d) for a,b,c,d in FW]);duvar((X0,BY+.1,0),(0,1,0),YL-BY-.1,ZT,[(2.75-BY-.1,3.75-BY-.1,.70,2.50)],'pano',ZT,'pano')
pencere((X0,-3.25,.70),(0,1,0),(1,0,0),1.0,1.8);pencere((X0,3.25,.70),(0,1,0),(1,0,0),1.0,1.8,False)
# sağ duvar (y=YS, normal +Y, u=-X): pencere x=2.1; mutfak çıkmasınınki x 8,7
duvar((X1,YS,0),(-1,0,0),X1-X0,ZT,[(X1-2.95,X1-1.25,.85,2.50)]);pencere((2.1,YS,.85),(-1,0,0),(0,1,0),1.70,1.65)
# arka duvar (x=X1, normal -X, u=-Y): mutfak geçidi y -4,5..-2,5
duvar((X1,BY,0),(0,-1,0),BY-YS,ZT,[(BY+2.5,BY+4.5,0,2.25)])
for y in(-2.5,-4.5): ku((X1+.06,y,1.14),(.26,.14,2.28),'mese')
ku((X1+.06,-3.5,2.31),(.26,2.28,.15),'mese');ku((X1+.06,-3.5,(2.38+KZ)/2),(.11,2.0,KZ-2.38),'tavan')
# ara duvar: oturma yüzü (normal -Y, u=+X) kapı 1,0..1,85; çalışma yüzü (normal +Y, u=-X)
duvar((X0,BY,0),(1,0,0),X1-X0,ZT,[(.90,1.75,0,2.08)]);duvar((4.35,BY+.1,0),(-1,0,0),4.35-X0,ZT,[(4.35-1.85,4.35-1.0,0,2.08)],'pano',ZT,'pano')
for x in(1.0,1.85): ku((x,BY+.05,1.05),(.10,.17,2.10),'ceviz')
ku((1.425,BY+.05,2.13),(1.05,.17,.11),'ceviz');yer(lambda:(ku((.42,0,1.03),(.84,.04,2.04),'ceviz'),[ku((.42,s*.022,z),(.60,.008,h),'koyuahsap') for s in(1,-1) for z,h in((.55,.75),(1.50,.80))],tor((.78,-.02,.98),(0,-1,0),[(0,.012),(.03,.012),(.035,.028),(.06,.022)],'pirinc',12)),1.02,BY+.12,0,math.radians(98))
# çalışma odası: sol duvar (y=YL, normal -Y, u=+X) pencere x=2.1; arka duvar x=4.35 raflı
duvar((X0,YL,0),(1,0,0),4.35-X0,ZT,[(2.1-.43-X0,2.1+.43-X0,.85,2.50)],'pano',ZT,'pano');pencere((2.1,YL,.85),(1,0,0),(0,-1,0),.86,1.65,False);duvar((4.35,YL,0),(0,-1,0),YL-BY-.1,ZT,(),'pano',ZT,'pano')
def raflik(L,sira):                                                             # yerel: arkası y=0, öne -Y, uzunluk X. raflar resimden kitap dizili
    for x in(0,L): ku((x,-.14,1.22),(.03,.28,2.44),'koyuahsap')
    ku((L/2,-.14,2.44),(L,.30,.04),'koyuahsap');n=max(1,round(L/1.15))
    for j in range(7):
        z=.08+.335*j;ku((L/2,-.14,z),(L,.27,.026),'koyuahsap')
        for i in range(n): a=L*i/n+.015;b=L*(i+1)/n-.015;k_=(sira+j*3+i)%4;P=[(a,-.10,z+.013),(b,-.10,z+.013),(b,-.02,z+.32),(a,-.02,z+.32)];res('raf%d'%k_,P)
yer(raflik,4.35,5.28,0,-math.pi/2,2.6,0);yer(raflik,2.05,BY+.12,0,math.pi,.0,0) if 0 else None;yer(lambda:raflik(2.2,2),4.33,BY+.12,0,math.pi);yer(lambda:raflik(1.1,1),X0+.02+.0,2.60,0,math.pi/2) if 0 else None
# masa pencerenin altında, daktilo, yeşil lamba, siyah telefon, haritalar, sürgülü hesap cetveli
DX,DY=2.1,4.78;ku((DX,DY,.755),(1.75,.82,.045),'ceviz');[ku((DX+sx*.80,DY+sy*.34,.37),(.07,.07,.74),'koyuahsap') for sx in(1,-1) for sy in(1,-1)];ku((DX,DY-.36,.67),(1.55,.03,.13),'ceviz');[(ku((DX+s*.40,DY-.378,.67),(.66,.012,.10),'koyuahsap'),ku((DX+s*.40,DY-.392,.67),(.12,.018,.018),'pirinc')) for s in(1,-1)]
ZM=.778;of=open('/home/claude/aether9/Tools/a9_of_arsiv.py',encoding='utf-8').read();exec(of[of.index("def lamba():"):of.index("yer(lamba,MX")].replace("'abajur'","'yesilcam'"));yer(lamba,DX-.55,DY+.20,ZM,-math.pi/2);ISK.append((DX-.55,DY+.05,ZM+.30,.45))
def daktilo():
    ku((0,0,.035),(.32,.33,.07),'siyah');ku((.05,0,.10),(.20,.31,.08),'siyah');q([(-.16,.155,.055),(-.16,-.155,.055),(-.05,-.155,.115),(-.05,.155,.115)],[bol('tuslar',*t) for t in((0,1),(1,1),(1,0),(0,0))]);tor((.12,-.21,.155),(0,1,0),[(0,.012),(.02,.026),(.40,.026),(.42,.012)],'koyu',14);ku((.12,0,.20),(.004,.21,.16),'beyaz');boru([(.10,.20,.15),(.06,.24,.19)],.005,'krom',5)
yer(daktilo,DX,DY-.03,ZM,math.pi/2);yer(telefon,DX+.62,DY+.12,ZM,math.pi/2)
def yat(ad,x,y,a,w,h,z): yer(lambda:res(ad,[(-h/2,w/2,.0022),(-h/2,-w/2,.0022),(h/2,-w/2,.0022),(h/2,w/2,.0022)]),x,y,z,a)
yat('yildiz',DX-.32,DY-.20,math.pi/2+.08,.56,.40,ZM);tor((DX-.62,DY-.12,ZM+.025),(1,.2,0),[(0,.024),(.46,.024)],'beyaz',10);ku((DX+.34,DY-.24,ZM+.006),(.26,.035,.010),'bej',don(.2));bardak(DX+.32,DY+.10,ZM);[boru([(DX+.45,DY+.26,ZM+.02),(DX+.45+.03*math.cos(a),DY+.26+.03*math.sin(a),ZM+.17)],.004,'mese',5) for a in(0,2,4)];tor((DX+.45,DY+.26,ZM),(0,0,1),[(0,.035),(.09,.037),(.09,.033),(.01,.03)],'camkase',12)
def donkol():                                                                   # deri döner koltuk, ahşap kol
    ku((0,0,.47),(.50,.52,.09),'deri');n=9
    for i in range(n): a0,a1=(-.95+1.9*i/n),(-.95+1.9*(i+1)/n);f=lambda a,z,r:(-r*math.cos(a)+.03,r*math.sin(a)*.98,z);[q(P,[bol('deri',*t) for t in((i/n,1),((i+1)/n,1),((i+1)/n,0),(i/n,0))][::s]) for P,s in(([f(a0,.62,.27),f(a1,.62,.27),f(a1,1.02,.31),f(a0,1.02,.31)],1),([f(a0,.62,.30),f(a1,.62,.30),f(a1,1.02,.34),f(a0,1.02,.34)][::-1],-1))]
    for s in(1,-1): boru([(-.20,s*.27,.50),(-.20,s*.30,.70),(.20,s*.30,.72),(.22,s*.27,.50)],.020,'ceviz',6)
    tor((0,0,.10),(0,0,1),[(0,.035),(.32,.03)],'koyu',10);[boru([(0,0,.13),(.30*math.cos(a),.30*math.sin(a),.05)],.024,'ceviz',6) for a in(.4,1.97,3.54,5.11)]
yer(donkol,DX+.05,DY-.80,0,math.pi/2+.35);[q([(2.2,3.3,.011),(2.2+1.15*math.cos(t0),3.3+.75*math.sin(t0),.011),(2.2+1.15*math.cos(t1),3.3+.75*math.sin(t1),.011)],[bol('kilim',.5,.5)]+[bol('kilim',.5+.49*math.cos(t),.5+.49*math.sin(t)) for t in(t0,t1)]) for t0,t1 in((2*math.pi*i/36,2*math.pi*(i+1)/36) for i in range(36))]
def cerc(ad,c,u,w,h,cer='koyuahsap',o=.03):                                     # duvarda çerçeve: c merkez (duvar yüzünde), u sağa
    c,u=np.array(c,float),np.array(u,float);v=np.array((0,0,1.));n=np.cross(u,v);ku(c+n*o/2,np.abs(u)*(w+.09)+np.abs(n)*o+v*(h+.09),cer);p=c+n*(o+.002);res(ad,[p-u*w/2-v*h/2,p+u*w/2-v*h/2,p+u*w/2+v*h/2,p-u*w/2+v*h/2])
cerc('cizim0',(X0,1.95,1.62),(0,1,0),.66,.48);cerc('cizim1',(.52,YL,1.62),(1,0,0),.60,.44)
# --- oturma odası
def kanepe(L=2.15):                                                             # yerel: +Y öne bakar
    ku((0,0,.24),(L,.86,.30),'ekose');ku((0,-.34,.62),(L-.1,.24,.56),'ekose',np.array(((1,0,0),(0,.985,.174),(0,-.174,.985))))
    for i in(-1,0,1): ku((i*(L-.42)/3,.06,.46),((L-.44)/3,.66,.16),'ekose');ku((i*(L-.42)/3,-.20,.74),((L-.46)/3,.17,.46),'ekose',np.array(((1,0,0),(0,.97,.24),(0,-.24,.97))))
    for s in(1,-1): ku((s*(L/2-.10),.02,.38),(.22,.84,.42),'ekose');tor((s*(L/2-.10),-.40,.60),(0,1,0),[(0,.125),(.84,.125)],'ekose',14,False);tor((s*(L/2-.10),.435,.60),(0,1,0),[(0,.126),(.012,.118),(.013,.002)],'orgu',14)
    ku((0,.425,.09),(L-.02,.02,.16),'ekose');ku((-L/2+.12,.05,.735),(.30,.50,.025),'orgu',np.array(((.98,0,.19),(0,1,0),(-.19,0,.98))));ku((-L/2-.015,.05,.50),(.02,.50,.46),'orgu')
yer(kanepe,2.1,-4.72)
def sehpa(L,W,H): ku((0,0,H),(L,W,.05),'mese');[ku((sx*(L/2-.07),sy*(W/2-.07),H/2),(.075,.075,H),'mese') for sx in(1,-1) for sy in(1,-1)];ku((0,0,H-.075),(L-.12,W-.12,.09),'mese');ku((0,0,.12),(L-.14,.05,.05),'mese')
yer(lambda:sehpa(1.25,.62,.44),2.2,-3.35,0,.04);tor((1.95,-3.42,.466),(0,0,1),[(0,.085),(.03,.095),(.03,.075),(.012,.07,'koyu')],'bej',16)
def telmasa(): ku((0,0,.58),(.52,.46,.03),'ceviz');ku((0,0,.20),(.44,.38,.02),'ceviz');[tor((sx*.20,sy*.17,0),(0,0,1),[(0,.016),(.10,.026),(.16,.016),(.22,.028),(.40,.018),(.57,.026)],'ceviz',10) for sx in(1,-1) for sy in(1,-1)]
yer(telmasa,.62,-4.85);n_=len(V);yer(telefon,.62,-4.85,.597,math.pi/2);
for k_ in range(len(F)):                                                        # evin telefonu bej
    if min(F[k_])>=n_: x_,y_,w_,h_=Y['siyah'];X_,Y_,_,_=Y['bej'];U[k_]=[(u_+(X_-x_)/4096,v_+(Y_-y_)/2048) if x_/4096<=u_<=(x_+w_)/4096 and y_/2048<=v_<=(y_+h_)/2048 else (u_,v_) for u_,v_ in U[k_]]
def ayakli(): tor((0,0,0),(0,0,1),[(0,.15),(.02,.14),(.035,.03),(.06,.012),(1.28,.010),(1.30,.03),(1.33,.01),(1.46,.008)],'pirinc',18);tor((0,0,1.28),(0,0,1),[(0,.26),(.28,.16)],'abajur',24,False);tor((0,0,1.281),(0,0,1),[(0,.255),(.278,.155)],'isik',16,False);[boru([(0,0,1.27),(.07*math.cos(a),.07*math.sin(a),1.29),(.08*math.cos(a),.08*math.sin(a),1.36)],.007,'pirinc',5) for a in(0,2.1,4.2)]
yer(ayakli,3.52,-4.88);ISK.append((3.52,-4.88,1.42,1.0))
# annenin koltuğu, radyonun yanında; radyo ayrı modeldir (A9ExpeditionIndoor.cpp SetAt). Koltuğun sırtında bir palto izi: boş askı
yer(telmasa,4.35,-4.95)
def berjer(): ku((0,0,.26),(.72,.74,.28),'orgu');ku((0,.05,.44),(.54,.60,.14),'orgu');ku((0,-.31,.78),(.70,.16,.80),'orgu',np.array(((1,0,0),(0,.98,.20),(0,-.20,.98))));[ku((s*.33,.02,.52),(.13,.70,.24),'orgu') for s in(1,-1)];[tor((sx*.28,sy*.30,0),(0,0,1),[(0,.015),(.12,.025)],'koyuahsap',8) for sx in(1,-1) for sy in(1,-1)]
yer(berjer,5.25,-4.72,0,.22)
def tvm(): ku((0,0,.44),(.46,.86,.035),'ceviz');ku((0,0,.16),(.40,.76,.02),'ceviz');[ku((sx*.18,sy*.38,.22),(.045,.045,.44),'ceviz') for sx in(1,-1) for sy in(1,-1)]
yer(tvm,7.15,-1.35)
for i in range(4): pass
n=40;c_=(4.0,-2.35)
for i in range(n): a0,a1=2*math.pi*i/n,2*math.pi*(i+1)/n;q([(c_[0],c_[1],.011),(c_[0]+1.35*math.cos(a0),c_[1]+.95*math.sin(a0),.011),(c_[0]+1.35*math.cos(a1),c_[1]+.95*math.sin(a1),.011)],[bol('kilim',.5,.5),bol('kilim',.5+.49*math.cos(a0),.5+.49*math.sin(a0)),bol('kilim',.5+.49*math.cos(a1),.5+.49*math.sin(a1))])
cerc('manzara0',(X0,-4.55,1.62),(0,1,0),.46,.36);cerc('manzara1',(X1,-1.35,1.62),(0,-1,0),.50,.39)
for n,(x,z) in enumerate(((2.35,1.55),(2.95,1.70),(3.55,1.52))):
    if 'foto0' in Y: cerc('foto%d'%n,(x,BY,z),(1,0,0),.30,.25,'ceviz',.02)
# iç kapı: açık duran ön kapı kanadı ve tel kapı (dışarısı görünür), askılık, paspas
yer(lambda:(ku((0,.46,1.03),(.045,.92,2.06),'mese'),ku((.024,.46,1.50),(.006,.56,.80),'camkase'),tor((.022,.84,1.0),(1,0,0),[(0,.014),(.03,.014),(.034,.03),(.06,.024)],'pirinc',12)),X0+.03,.52,0,-math.radians(78))
for y in(-.53,.53): ku((X0,y,1.07),(.14,.09,2.14),'ceviz')
ku((X0,0,2.17),(.14,1.2,.11),'ceviz');ku((.62,0,.008),(.52,.85,.016),'hasir');ku((X0+.02,-1.35,1.62),(.03,.80,.09),'ceviz');[boru([(X0+.03,-1.65+.2*i,1.62),(X0+.10,-1.65+.2*i,1.61),(X0+.11,-1.65+.2*i,1.66)],.007,'pirinc',5) for i in range(4)];None
# mavi iş ceketi: askıda, omuzdan aşağı kırışır, iki kolu yanda
def ceket(x,y,z,ad):
    KS=((.0,.03,.03),(-.035,.10,.045),(-.075,.185,.055),(-.14,.205,.062),(-.30,.190,.066),(-.50,.196,.070),(-.66,.214,.078),(-.76,.222,.080),(-.765,.205,.066));n=26;PP=[]
    for dz,w_,d_ in KS: PP.append([(x+max(-.085,d_*(1+.16*math.sin(6*2*math.pi*j/n+dz*5)*min(1,-dz*2.2))*math.sin(2*math.pi*j/n)*(1.0 if math.sin(2*math.pi*j/n)>0 else .9)),y+w_*(1+.02*math.sin(5*2*math.pi*j/n+dz*3))*math.cos(2*math.pi*j/n),z+dz) for j in range(n)])
    for i in range(len(PP)-1):
        for j in range(n): k=(j+1)%n;q([PP[i+1][j],PP[i+1][k],PP[i][k],PP[i][j]],[bol(ad,(j)/n,(i+1)/9),bol(ad,(j+1)/n,(i+1)/9),bol(ad,(j+1)/n,i/9),bol(ad,j/n,i/9)])
    for s in(-1,1): boru([(x+.01,y+s*.165,z-.085),(x+.02,y+s*.235,z-.20),(x+.035,y+s*.245,z-.42),(x+.05,y+s*.235,z-.66)],.050,ad,10);boru([(x+.05,y+s*.235,z-.655),(x+.052,y+s*.234,z-.69)],.054,ad,10)
    boru([(x+.045,y-.055,z-.02),(x+.062,y-.02,z-.07),(x+.064,y,z-.12),(x+.070,y,z-.74)],.006,ad,5)
ceket(X0+.105,-1.05,1.645,'kot')
# merdiven: x 3,3 -> 7,1, ara duvara yaslı; altı kapalı
nb=15
for i in range(nb): x=3.35+.25*i;z=.197*(i+1);ku((x+.125,BY-.47,z-.018),(.285,.92,.036),'mese');ku((x+.012,BY-.47,z-.115),(.024,.92,.165),'beyaz');ku((x+.125,BY-.92,(z-.03)/2),(.25,.03,z-.03),'siva')
for i in range(nb): x=3.35+.25*i;z=.197*(i+1);[ku((x+.07+.12*j,BY-.90,z+.40),(.026,.026,.80),'beyaz') for j in(0,1)] if z+.8<ZT else None
P0=np.array((3.38,BY-.90,1.08));P1=np.array((5.62,BY-.90,2.85));boru([P0,P1],.034,'ceviz',8);ku((3.36,BY-.90,.58),(.10,.10,1.16),'ceviz');tor((3.36,BY-.90,1.16),(0,0,1),[(0,.05),(.03,.062),(.08,.05),(.10,.002)],'ceviz',12);cc_=(4.9,7.5)
# --- mutfak: krem emaye dolaplar, su yeşili buzdolabı, formika, yemek masası; pencere sağ duvarda
duvar((KX1,KY0,0),(-1,0,0),KX1-X1,KZ,[(KX1-9.10,KX1-8.30,1.0,2.2),(.06,.92,0,2.05)],'siva',0.,'siva');pencere((8.70,KY0,1.0),(-1,0,0),(0,1,0),.8,1.2,True,'beyaz');duvar((KX1,KY1,0),(0,-1,0),KY1-KY0,KZ,(),'siva',0.,'siva');duvar((X1,KY1,0),(1,0,0),KX1-X1,KZ,(),'siva',0.,'siva');duvar((X1+.12,YS,0),(0,1,0),.8,KZ,(),'siva',0.,'siva');duvar((X1+.12,-2.5,0),(0,1,0),1.0,KZ,(),'siva',0.,'siva')
yer(lambda:(ku((0,0,1.02),(.86,.05,2.04),'beyaz'),ku((0,.03,1.45),(.56,.01,.75),'camkase'),[ku((s*.46,0,1.03),(.08,.10,2.06),'beyaz') for s in(1,-1)],tor((-.34,.03,1.0),(0,1,0),[(0,.012),(.03,.012),(.035,.028),(.06,.022)],'pirinc',10)),10.01,KY0)
def dolap(L,n,ust=True,tez=True):                                              # yerel: arkası y=0, öne +Y, uzunluk X (0..L)
    ku((L/2,.29,.46),(L,.56,.80),'emaye');ku((L/2,.27,.045),(L,.50,.09),'koyu')
    if tez: ku((L/2,.30,.885),(L+.01,.62,.04),'formika');ku((L/2,.612,.885),(L+.01,.012,.045),'krom');ku((L/2,.012,1.0),(L,.02,.20),'formika')
    for i in range(n): x=L*(i+.5)/n;w=L/n-.03;ku((x,.578,.78),(w,.02,.12),'emaye');ku((x,.578,.40),(w,.02,.56),'emaye');[boru([(x-.04,.59,z),(x-.03,.61,z),(x+.03,.61,z),(x+.04,.59,z)],.006,'krom',5) for z in(.78,)];boru([(x+w/2-.05,.59,.62),(x+w/2-.05,.61,.61),(x+w/2-.05,.61,.54),(x+w/2-.05,.59,.53)],.006,'krom',5)
    if ust:
        ku((L/2,.17,1.86),(L,.32,.76),'emaye')
        for i in range(n): x=L*(i+.5)/n;w=L/n-.03;ku((x,.338,1.86),(w,.02,.70),'emaye');boru([(x+w/2-.05,.35,1.66),(x+w/2-.05,.37,1.65),(x+w/2-.05,.37,1.58),(x+w/2-.05,.35,1.57)],.006,'krom',5)
yer(lambda:dolap(1.55,3,False),9.50,KY0,0,0) if 0 else None;yer(lambda:dolap(1.75,3,False),7.72,KY0)
ku((8.70,KY0+.32,.80),(.62,.44,.02),'beyaz');[ku((8.70+s*.31,KY0+.32,.85),(.03,.46,.12),'beyaz') for s in(1,-1)];[ku((8.70,KY0+.32+s*.22,.85),(.62,.03,.12),'beyaz') for s in(1,-1)];ku((8.70,KY0+.32,.912),(.56,.38,.002),'koyu');boru([(8.70,KY0+.06,.92),(8.70,KY0+.06,1.10),(8.70,KY0+.24,1.12),(8.70,KY0+.26,1.05)],.012,'krom',8);[tor((8.70+s*.10,KY0+.07,.92),(0,0,1),[(0,.014),(.05,.014),(.055,.028),(.07,.022)],'krom',10) for s in(1,-1)]
yer(lambda:dolap(1.55,3),KX1,-3.62+.0,0,math.pi/2) if 0 else None
def ocak(): ku((0,.32,.45),(.76,.62,.88),'beyaz');ku((0,.05,1.05),(.76,.08,.30),'beyaz');ku((0,.636,.42),(.62,.02,.46),'beyaz');ku((0,.648,.46),(.40,.006,.22),'siyah');boru([(-.27,.66,.70),(.27,.66,.70)],.012,'krom',6);[tor((x,y,.89),(0,0,1),[(0,.10),(.012,.10),(.014,.03)],'siyah',16) for x in(-.19,.19) for y in(.18,.48)];[tor((-.28+.14*i,.10,1.08),(0,1,0),[(0,.020),(.03,.018)],'siyah',10) for i in range(5)];ku((0,.17,1.9),(.76,.32,.68),'emaye')
yer(ocak,KX1,-2.95,0,math.pi/2);yer(lambda:dolap(1.0,2),KX1,-4.42+.02,0,math.pi/2);tor((KX1-.18,-2.76,.905),(0,0,1),[(0,.075),(.13,.055),(.16,.05),(.17,.02),(.19,.018)],'krom',16);boru([(KX1-.18,-2.70,1.03),(KX1-.18,-2.62,1.02),(KX1-.18,-2.62,.95),(KX1-.18,-2.70,.94)],.008,'siyah',5)
def buz(): ku((0,.34,.80),(.72,.64,1.52),'su_yesili');ku((0,.68,1.26),(.71,.05,.44),'su_yesili');ku((0,.68,.56),(.71,.05,.90),'su_yesili');[boru([(.26,.71,z),(.26,.745,z),(.26,.745,z+.20),(.26,.71,z+.20)],.013,'krom',6) for z in(.82,1.08)];ku((-.18,.707,1.38),(.12,.005,.03),'krom');res('not',[(.02,.7085,.62),(-.13,.7085,.62),(-.13,.7085,.82),(.02,.7085,.82)])
yer(buz,8.05,KY1,0,math.pi);yer(lambda:(ku((0,0,.10),(.40,.26,.20),'krom'),tor((0,-.13,.10),(0,-1,0),[(0,.02),(.02,.012)],'siyah',8)),7.98,KY0+.24,.905,math.pi);[tor((9.0+.13*i,KY0+.16,.905),(0,0,1),[(0,.05),(.13-.02*i,.052),(.14-.02*i,.03,'mese'),(.16-.02*i,.012,'mese')],'su_yesili' if i%2 else 'bej',14) for i in range(3)]
MX,MY=9.10,-2.55;ku((MX,MY,.735),(1.0,.74,.035),'su_yesili');ku((MX,MY,.735),(1.015,.755,.026),'krom');[boru([(MX+sx*.38,MY+sy*.26,.72),(MX+sx*.44,MY+sy*.31,.01)],.014,'krom',6) for sx in(1,-1) for sy in(1,-1)]
def sand(): ku((0,0,.45),(.42,.42,.05),'bej');ku((-.20,0,.78),(.04,.38,.24),'bej');[boru([(.17,s*.18,.43),(.20,s*.20,0)],.011,'krom',6) for s in(1,-1)];[boru([(-.17,s*.17,.03-.03),(-.19,s*.17,.45),(-.22,s*.17,.90)],.011,'krom',6) for s in(1,-1)]
yer(sand,MX-.02,MY-.62,0,math.pi/2);yer(sand,MX+.74,MY+.05,0,math.pi);yer(sand,MX-.78,MY+.1,0,0) if 0 else None
yer(lambda:kase(),0,0) if 0 else None;tor((MX,MY,.753),(0,0,1),[(0,.05),(.05,.12),(.055,.115),(.012,.04)],'camkase',18);[(tor((MX+.047*math.cos(a),MY+.047*math.sin(a),.772),(.10*math.cos(a),.10*math.sin(a),1),[(.003,.004),(.0,.013),(.006,.023),(.018,.032),(.032,.0365),(.046,.036),(.057,.030),(.063,.020),(.062,.010),(.056,.002)],'kirmizi',22),boru([(MX+.050*math.cos(a),MY+.050*math.sin(a),.827),(MX+.052*math.cos(a)+.004,MY+.052*math.sin(a),.850)],.0014,'ceviz',5)) for a in(0,2.1,4.2)]
tor((9.0,-3.4,KZ),(0,0,-1),[(0,.13,'krom'),(.02,.13),(.05,.15),(.10,.13),(.13,.05),(.131,.001)],'isik',18);ISK.append((9.0,-3.4,KZ-.20,1.1));tor((4.0,-2.3,ZT),(0,0,-1),[(0,.07,'pirinc'),(.03,.06,'pirinc'),(.04,.17),(.09,.19),(.13,.12),(.14,.002)],'isik',20);ISK.append((4.0,-2.3,ZT-.24,1.2));tor((2.1,3.1,ZT),(0,0,-1),[(0,.06,'pirinc'),(.03,.05,'pirinc'),(.04,.14),(.09,.15),(.12,.09),(.13,.002)],'isik',18);ISK.append((2.1,3.1,ZT-.22,.7))
print('köşe',len(V),'üçgen',sum(len(f)-2 for f in F));k1=k0[k0.index("me=bpy.data.meshes.new('AO')"):];exec(k1[:k1.index("json.dump")].replace("SM_AO_Oda","SM_EI_Oda").replace("M_AO_Esya","M_EI_Esya").replace("/tmp/t/ao.blend","/tmp/t/ei.blend"))
json.dump(ISK,open('/tmp/t/ei_isik.json','w'))
