# MOTOR HAVUZU GARAJI: basın alanının arkasında, güney bağlantı yolunun kenarında (sahibin medya paketi, resim 34'ten esin; çizim bizimdir) -> Paket/Garaj/{SM_MH_Dis.fbx,T_MH_Esya.png}, Paket/Dis/T_DV_Garaj.png + /tmp/t/mh.blend
#   python3 Tools/a9_mh_garaj.py;  python3 Tools/a9_oda_pisir.py mh pisir      Kendi ekseni = tünel ekseni, metre: +X roket, +Y kuzey; sıfır zeminin ortası (84, -38,75). Kepenkler -Y'de, yola bakar. 19,2 x 11,5 m.
k0=open('/home/claude/aether9/Tools/a9_ao_oda.py',encoding='utf-8').read();exec(k0[:k0.index("# ------------------------------------------------ konsol yüzleri")].replace("Paket/Atesleme/","Paket/Garaj/"))
exec(k0[k0.index("def saat(ad,sa,dk):"):k0.index("for i,(n_,sa,dk)")]);exec(k0[k0.index("def yuzey(ad"):k0.index("n1=lambda")]);ELI=lambda z:ImageFont.truetype(next(f for f in('/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') if os.path.exists(f)),z)
n1=lambda h,w,s:gur(h,w,s,1.)[...,0];HX,HY,ZE,ZR=9.6,5.75,4.6,6.2;BAY=(-6.4,0.,6.4);KG,KZ=2.3,3.7
def ncd(h,w,sy,sx=None):
    sx=sx or sy;f_=np.exp(-2*np.pi**2*((sy*np.fft.fftfreq(h)[:,None])**2+(sx*np.fft.rfftfreq(w)[None])**2));z=np.fft.irfft2(np.fft.rfft2(rg.normal(0,1,(h,w)))*f_,(h,w));return np.float32((z-z.mean())/z.std())
def damga(t,p,s,x,y,z,r,a=.8,f=Ftn):                                        # aşınmış şablon yazı
    I=Image.new('L',(t.shape[1],t.shape[0]),0);ImageDraw.Draw(I).text((x,y),s,font=f(z),fill=255,anchor='mm');m=np.asarray(I).astype('f')/255*np.clip(a+.22*n1(*t.shape[:2],2.5)+.12*n1(*t.shape[:2],.8),0,1);return t*(1-m[...,None])+np.float32(r)*m[...,None],p*(1-m)+150*m
# ---- zemin: 3,2 x 3,83 m plaka; hepsi aynı döküm, üstündeki iz ayrı. Yağ parlak, su izi mat.
W_,H_=512,614;taban=np.float32((118,126,128))[None,None]*(1+.045*ncd(H_,W_,40)+.035*ncd(H_,W_,9)+.035*ncd(H_,W_,1.1))[...,None];cat=np.clip(ncd(H_,W_,14)-1.5,0,1);taban*=(1-.16*cat)[...,None];pz=np.clip(150+16*ncd(H_,W_,12),110,200)
dx=np.minimum(np.arange(W_),W_-1-np.arange(W_));dy=np.minimum(np.arange(H_),H_-1-np.arange(H_));d_=np.minimum(dx[None],dy[:,None]);taban*=(1-.42*np.exp(-(d_/1.6)**2))[...,None];yy,xx=np.mgrid[:H_,:W_].astype('f')
Y2=lambda n,W,H,k=1.:cv2.resize(cv2.imread('/home/claude/aether9/Kaynak_Varliklar/Paket/Yuzey2/'+n+'.png'),(W,H),interpolation=cv2.INTER_AREA).astype('f')*k     # sahibin resminden (a9_yz_parca.py)
BT=[Y2('beton%d'%i,W_,H_,1.02) for i in range(4)]
def golge_(t): return cv2.GaussianBlur(t.mean(2),(0,0),3)
def leke(t,p,x,y,r,g,yas):                                                  # yağ: ortası koyu ve parlak, kenarı emilmiş
    R=np.hypot((xx-x)/(1+.2*rg.normal()),yy-y)+r*.22*n1(H_,W_,r*.35);m=np.clip((r-R)/(r*.30),0,1)*g*np.clip(d_/22,0,1);h=np.clip((1.7*r-R)/(r*.9),0,1)*.30*g*np.clip(d_/22,0,1);t=t*(1-h[...,None])*(1-.72*m[...,None]);return t,p*(1-m)+(70 if not yas else 128)*m
def iz(t,x,g): m=np.exp(-((xx-x-3*np.sin(yy/90))/20)**4)*(.55+.45*np.sign(np.sin(yy/5.2+.9*np.sign(xx-x))))*g*np.clip(n1(H_,W_,26)*.4+.8,0,1);return t*(1-m[...,None])
def plaka(k):                                                               # beton resmin kendisi; ıslak ve yağlı yer koyu olduğu için parlaktır. Derz çizilir
    t=BT[(0,1,3,2,0,2,1)[k]].copy();t=t[::-1] if k in(3,5) else t[:,::-1] if k in(4,6) else t;p=np.clip(178+(golge_(t)-golge_(t).mean())*1.5,84,214);t=t*(1-.50*np.exp(-(d_/2.0)**2))[...,None]
    if k in(4,5,6): t,p=damga(t,p,'BAY %d'%(k-3),256,330,128,(206,214,214),.55)
    return t,p
for i in range(7): t,p=plaka(i);yuzey('z%d'%i,i*W_,0,W_,H_,t,120);A[0:H_,i*W_:(i+1)*W_,3]=np.clip(p,68,230)
# ---- oluklu sac (2 m), etek sacı, kepenk, çatı altı
N=508;yy2,xx2=np.mgrid[:N,:N].astype('f');f8=(xx2/N*10)%1;og=np.clip((np.abs(f8-.5)-.17)*8,0,1);isik_=np.roll(og,2,1)-np.roll(og,-2,1);ek=np.exp(-((yy2-3)/2.4)**2)
def sac_(c,kir): 
    s=np.float32(c)[None,None]*(1+.035*ncd(N,N,60)+.02*ncd(N,N,1.)-.13*(1-og)+.20*isik_-.30*ek)[...,None];ak=np.clip(ncd(N,N,70,3)-1.15,0,2)*.30;s=s*(1-ak[...,None])+np.float32((62,84,108))*ak[...,None]
    for i in range(10): [cv2.circle(s,(int((i+.5)*N/10),y),3,(70,78,80),-1,cv2.LINE_AA) for y in(12,N//2)]
    if kir: m=np.clip((yy2/N-.35)*1.5+.22*ncd(N,N,16),0,1)*kir;s=s*(1-.55*m[...,None])+np.float32((40,62,92))*.55*m[...,None]
    return s
yuzey('sac',3586,2,N,N,Y2('sac0',N,N,1.04),150);yuzey('etek',3586,514,N,N,Y2('etek',N,N,1.04),170);yuzey('cati',2,620,N,N,sac_((108,118,118),0),175)
kp=(yy2/N*20)%1;kep=np.float32((126,136,136))[None,None]*(1+.16*np.cos(2*np.pi*kp)-.45*np.exp(-((kp-.5)/.05)**2)+.03*ncd(N,N,40)+.02*ncd(N,N,1.))[...,None];ak=np.clip(ncd(N,N,60,2)-1.2,0,2)*.3;kep=kep*(1-ak[...,None])+np.float32((56,76,104))*ak[...,None];yuzey('kepenk',514,620,N,N,kep,120)
# ---- duvardaki yazılar
def tb(L,z,r,w=300,h=200,cer=True):
    def f(d,e,k):
        if cer: d.rounded_rectangle([5,5,w-6,h-6],10,outline=r,width=4)
        [d.text((w/2,h*y),s,font=Fk(b),fill=r,anchor='mm') for s,y,b in L]
    return f
T_=[('max',(('MAX LOAD',.32,46),('5 TONS',.70,54)),(206,166,40),(30,30,30)),('goz',(('SAFETY FIRST',.24,34),('EYE PROTECTION',.55,28),('REQUIRED',.80,28)),(222,222,206),(24,92,56)),('sig',(('NO SMOKING',.36,40),('BILL, THIS MEANS YOU',.72,20)),(222,216,200),(166,34,26)),('hiz',(('5 MPH',.38,62),('SOUND HORN',.76,30)),(222,222,206),(30,34,40))]
for i,(n_,L,z,r) in enumerate(T_): cizim(n_,1028+i*304,620,300,200,z,tb(L,z,r),130)
def alet(d,e,k):                                                            # delikli pano, aletlerin boyalı gölgeleri; aletlerin kendisi ayrı modeldir
    [d.ellipse([i-2,j-2,i+2,j+2],fill=(26,40,34)) for i in range(14,900,20) for j in range(12,360,20)]
    B=(214,212,196);[(d.line([(60+58*i,70),(60+58*i,300-24*i)],fill=B,width=20-2*i)) for i in range(6)];[d.rounded_rectangle([430+52*i,40,456+52*i,160],10,fill=B) or d.rectangle([438+52*i,160,448+52*i,300],fill=B) for i in range(4)]
    d.rectangle([690,60,850,110],fill=B);d.rectangle([758,110,782,310],fill=B);d.rectangle([660,322,878,356],fill=(234,224,160));d.text((769,339),'RETURN THE 9/16. NO QUESTIONS.',font=ELI(12),fill=(40,50,110),anchor='mm')
cizim('alet',1028,824,900,360,(54,84,72),alet,190)
def tahta(d,e,k):
    C=(216,222,212);d.text((300,34),'MOTOR POOL   WORK ORDERS',font=Fk(30),fill=C,anchor='mm');d.line([20,58,580,58],fill=C,width=3)
    for i,(a_,b_) in enumerate((('VAN 1','crew day: washed twice'),('VAN 2','brakes. see Hangar B'),('PICKUP','runs. do not improve'),('BUS 9','door, rain, same as ever'),('TANKER','needs a longer road'),('MARLOW','two spaces. again.'))): d.text((26,92+42*i),a_,font=Fk(23),fill=C,anchor='lm');d.text((190,92+42*i),b_,font=ELI(22),fill=(196,212,190),anchor='lm')
    d.line([20,340,580,340],fill=C,width=3);d.text((300,368),'PARTS LEFT OVER AFTER REPAIR:   3',font=Fk(22),fill=(240,214,130),anchor='mm')
cizim('tahta',1932,824,600,400,(38,54,48),tahta,200)
def takv(d,e,k):
    for j in range(190): t=j/190;d.line([(0,j),(300,j)],fill=(int(90+130*t),int(140+66*t),int(176+10*t)))
    d.polygon([(0,190),(0,150),(70,140),(150,152),(230,138),(300,150),(300,190)],fill=(58,92,58));d.rounded_rectangle([90,120,214,160],10,fill=(176,44,32));d.polygon([(112,122),(130,98),(178,98),(196,122)],fill=(200,214,218));[d.ellipse([x-13,146,x+13,172],fill=(28,28,28)) for x in(116,190)]
    d.rectangle([0,190,300,400],fill=(238,234,220));d.text((150,212),'JULY 1969',font=Fk(26),fill=(166,34,26),anchor='mm');g=1
    for r_ in range(5):
        for c_ in range(7):
            if r_*7+c_>=2 and g<=31: d.text((28+41*c_,246+31*r_),str(g),font=Fk(19),fill=(166,34,26) if c_==0 else (40,42,46),anchor='mm');(d.ellipse([28+41*c_-16,246+31*r_-15,28+41*c_+16,246+31*r_+15],outline=(30,60,150),width=3) if g==16 else None);g+=1
cizim('takvim',2536,824,300,400,(238,234,220),takv,190);cizim('saat',2840,824,300,300,KREM,saat('CAPE',7,14),70)
def anahtar(d,e,k):
    d.text((200,24),'KEYS',font=Fk(26),fill=(226,222,206),anchor='mm')
    for i,s in enumerate(('VAN 1','VAN 2','PICKUP','BUS 9','TANKER','CRANE','JEEP?','BILL')): x,y=54+97*(i%4),58+110*(i//4);d.rectangle([x-40,y,x+40,y+22],fill=(226,222,206));d.text((x,y+11),s,font=Fk(16),fill=(34,36,40),anchor='mm');d.ellipse([x-4,y+30,x+4,y+38],fill=(190,190,186));(d.rectangle([x-9,y+36,x+9,y+72],fill=(196,150,40)) if i in(1,2,3,4) else None)
cizim('anahtar',3144,824,400,280,(74,60,44),anahtar,170)
def kutular(d,e,k):                                                        # rafın ön yüzü: parça kutuları ve teneke yazıları
    rk=np.random.default_rng(8);C=((166,126,80),(150,112,70),(60,84,110),(150,46,34),(70,100,70),(204,196,170));x=0;S=('BELTS','BULBS 6V','BULBS 12V','GASKETS','POINTS','PLUGS','FUSES','HOSE','SHIMS','MISC','MORE MISC','DO NOT OPEN')
    for i in range(12):
        w=int(rk.integers(64,92));c=C[int(rk.integers(6))];h=int(rk.integers(84,146));d.rectangle([x,150-h,x+w-4,150],fill=c);d.rectangle([x+6,150-h*.62,x+w-10,150-h*.62+26],fill=(226,220,200));d.text((x+w/2-2,150-h*.62+13),S[i],font=Fk(10 if len(S[i])>8 else 13),fill=(34,34,38),anchor='mm');x+=w
cizim('kutu',3144,1108,900,150,(26,28,28),kutular,190)
def etk(s,z,r): return lambda d,e,k:([d.text((60,34+30*i),t,font=Fk(24 if len(t)<8 else 17),fill=r,anchor='mm') for i,t in enumerate(s)])
for i,(n_,s,z,r) in enumerate((('teneke1',('MOTOR','OIL','30'),(196,150,40),(34,34,36)),('teneke2',('HAND','SOAP'),(60,96,120),(230,226,210)),('teneke3',('GREASE','No. 2'),(150,40,30),(236,228,206)),('teneke4',('COFFEE','NOT OIL'),(206,196,166),(120,40,28)))): cizim(n_,1028+124*i,1192,120,120,z,etk(s,z,r),120)
for i in range(4): x=1028+124*i;A[1192:1312,x:x+120]=A[1192:1312,x:x+120][::-1].copy()                # silindire sarılınca düz okunsun
cizim('pano1',1528,1192,300,200,(222,216,196),tb((('PICKUP',.16,22),('oil   ok     tires  ok',.36,17),('brakes  ok   horn  loud',.54,17),('passenger door: lift, then pull',.72,14),('signed  Rosa',.88,15)),0,(44,52,96),cer=False),220)
# ---- renkler
kaz=lambda h,w:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=26,sigmaY=.7)*.5;agac=lambda h,w:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=60,sigmaY=1.6)*1.4
sirt=lambda h,w:np.where((np.mgrid[:h,:w][1]//16+np.mgrid[:h,:w][0]//30)%2==0,.12,-.35).astype('f')
R_=(('ahsap',(128,92,58),190,0,agac),('celik',(150,152,148),110,.1,kaz),('koyu',(58,64,66),150,.5,None),('siyah',(30,30,31),150,0,None),('lastik',(36,36,37),215,0,sirt),('lastiky',(40,40,41),200,0,None),('kirmizi',(158,34,24),92,.55,None),('sari',(212,158,30),120,.6,None),('haki',(84,92,62),140,.6,None),('beyaz',(222,218,204),110,.2,None),('krom',(184,186,186),62,0,kaz),('karton',(166,128,86),220,0,None),('bez',(150,112,92),240,0,lambda h,w:rg.normal(0,.06,(h,w)).astype('f')),('pas',(122,74,44),225,0,None),('yag',(22,21,20),70,0,None),('turuncu',(206,92,34),110,.35,None),
 ('mavi',(56,84,116),120,.45,None),('yesil',(40,104,72),120,.3,None),('dokum',(74,78,80),170,.2,None),('bakir',(168,104,62),90,0,kaz),('deri',(82,50,34),130,.1,None),('jant',(206,196,166),110,.35,None),('kiris',(96,104,102),160,.35,None),('serit',(212,158,30),130,0,lambda h,w:np.where((np.mgrid[:h,:w].sum(0)//42)%2==0,0,-.86).astype('f')))
for i,(ad,c,p,as_,uz) in enumerate(R_): koy(ad,c,(i%16)*254,1420+(i//16)*254,250,250,p,as_,.06,uz)
yuzey('cizgi',2340,1674,508,42,Y2('serit',508,42,1.08),170);yuzey('cizgi1',2340,1720,508,42,Y2('serit1',508,42,1.08),170);yuzey('pano_k',2852,1674,150,238,Y2('kutu',150,238,1.1),150);yuzey('kiris2',3006,1674,1016,74,Y2('kiris',1016,74,1.05),150)
cizim('isik',2200,1674,120,60,(255,248,226),lambda d,e,k:e.rectangle([0,0,120,60],fill=255),30)
A[:,:,3]=np.where((A[:,:,3]>40)&(A[:,:,3]<68),68,A[:,:,3]);cv2.imwrite(K+'T_MH_Esya.png',A[:2048])
def bol(ad,a,b,k=2): x,y,w,h=Y[ad];return((x+k+min(max(a,0),1)*(w-2*k))/4096,(y+k+min(max(b,0),1)*(h-2*k))/2048)
# ================================================ geometri: içerisi
exec(k0[k0.index("def don(a)"):k0.index("HX,HY,ZT,KT")])
def kir(a,b,w,h,ad='kiris'):                                                # iki nokta arası kiriş
    a,b=np.array(a,float),np.array(b,float);t=b-a;L=np.linalg.norm(t);t/=L;y=np.cross((0,0,1.),t) if abs(t[2])<.95 else np.array((0,1.,0));y/=np.linalg.norm(y);z=np.cross(t,y);ku((a+b)/2,(L,w,h),ad,np.array((t,y,z)).T)
cz=lambda y:ZR-(ZR-ZE)*abs(y)/HY
for i in range(6):
    for j in range(3):
        k={(1,0):4,(3,0):5,(5,0):6,(0,0):1,(2,0):1,(4,0):1,(1,1):2,(2,1):3,(3,1):3,(4,1):2,(0,1):0,(5,1):3,(0,2):3,(3,2):2}.get((i,j),0);x0,y0=-HX+3.2*i,-HY+HY*2/3*j;res('z%d'%k,[(x0,y0,0),(x0+3.2,y0,0),(x0+3.2,y0+HY*2/3,0),(x0,y0+HY*2/3,0)])
for i in range(3):                                                          # park çizgileri
    for s in(1,-1): x=BAY[i]+s*2.05;[q([(x+.075,-5.0+1.95*k,.004),(x+.075,-5.0+1.95*(k+1),.004),(x-.075,-5.0+1.95*(k+1),.004),(x-.075,-5.0+1.95*k,.004)],[bol('cizgi' if (k+i)%2 else 'cizgi1',*t) for t in((0,1),(1,1),(1,0),(0,0))]) for k in range(3)]
    [q([(BAY[i]-2.05+2.05*k,.77,.0045),(BAY[i]+2.05*k,.77,.0045),(BAY[i]+2.05*k,.92,.0045),(BAY[i]-2.05+2.05*k,.92,.0045)],[bol('cizgi1' if k else 'cizgi',*t) for t in((0,1),(1,1),(1,0),(0,0))]) for k in range(2)]
def duvar(o,u,L,z0,z1,disa=False,f=lambda a:None,alt='sac'):                # dikey sac: 2 m doku, sıfırdan yukarı
    o,u=np.array(o,float),np.array(u,float);n=max(1,round(L/2))
    for i in range(n):
        a,b=L*i/n,L*(i+1)/n;q([tuple(o+u*a+(0,0,z0)),tuple(o+u*b+(0,0,z0)),tuple(o+u*b+(0,0,f(b) or z1)),tuple(o+u*a+(0,0,f(a) or z1))][::-1 if disa else 1],[bol(alt,*t) for t in((0,1),(1,1),(1,0),(0,0))][::-1 if disa else 1])
PW,P0,P1=0.,2.45,3.60                                                     # arka pencereler: yarı genişlik, alt, üst
def govde(disa):
    s=.10 if disa else 0.;X,Y_=HX+s,HY+s
    # arka duvar (+Y), pencereli
    duvar((X,Y_,0),(-1,0,0),2*X,0,1.25,disa,alt='etek');duvar((X,Y_,0),(-1,0,0),2*X,1.25,P0,disa);duvar((X,Y_,0),(-1,0,0),2*X,P1,ZE,disa);xs=[X]+[v for b in BAY[::-1] for v in(b+PW,b-PW)]+[-X]
    duvar((X,Y_,0),(-1,0,0),2*X,P0,P1,disa)                                  # resimde arka duvar penceresizdir
    # yan duvarlar: üçgen alın
    for sx in(1,-1):
        o,u=((X,-Y_,0),(0,1,0)) if sx>0 else ((-X,Y_,0),(0,-1,0));duvar(o,u,2*Y_,0,1.25,disa,alt='etek');duvar(o,u,2*Y_,1.25,2.9,disa);duvar(o,u,2*Y_,2.9,ZE,disa,lambda a:ZR-(ZR-ZE)*abs(a-Y_)/Y_)
    # ön duvar (-Y): üç kepenk boşluğu
    duvar((-X,-Y_,0),(1,0,0),2*X,KZ,ZE,disa);xs=[-X]+[v for b in BAY for v in(b-KG,b+KG)]+[X]
    for a,b in zip(xs[::2],xs[1::2]): duvar((a,-Y_,0),(1,0,0),b-a,0,1.25,disa,alt='etek');duvar((a,-Y_,0),(1,0,0),b-a,1.25,KZ,disa)
govde(False)
for sy in(1,-1):                                                           # çatının altı, aşıklar
    for i in range(10): x0=-HX+1.92*i;[q([(x0,sy*a,cz(a)),(x0+1.92,sy*a,cz(a)),(x0+1.92,sy*b,cz(b)),(x0,sy*b,cz(b))],[bol('cati',*t) for t in((0,1),(1,1),(1,0),(0,0))]) for a,b in((0,1.92),(1.92,3.84),(3.84,HY))]
    for y in(.9,2.3,3.7,5.0): kir((-HX,sy*y,cz(y)-.09),(HX,sy*y,cz(y)-.09),.06,.13)
XK=(-9.45,-3.2,3.2,9.45)
for x in XK:
    for sy in(1,-1): kir((x,sy*(HY-.14),0),(x,sy*(HY-.14),ZE-.05),.18,.24);kir((x,sy*(HY-.10),ZE-.30),(x,0,ZR-.34),.16,.24);ku((x,sy*(HY-.14),.015),(.34,.34,.03),'koyu')
    ku((x,0,ZR-.38),(.10,.7,.34),'kiris');kir((x,-HY+.3,ZE-.42),(x,HY-.3,ZE-.42),.05,.05,'koyu')
for z in(1.27,2.38): kir((-HX+.05,HY-.05,z),(HX-.05,HY-.05,z),.07,.09);[kir((sx*(HX-.05),-HY,z),(sx*(HX-.05),HY,z),.09,.07) for sx in(1,-1)]
[kir((sx*(HX-.07),-3.0,1.3),(sx*(HX-.07),3.0,4.3),.02,.07,'koyu') for sx in(1,)]
for b in BAY:                                                              # pencere çerçevesi, kepenk makarası ve rayları
    pass
    tor((b-KG-.08,-HY+.36,KZ+.36),(1,0,0),[(0,.31),(.02,.31),(.02,.27,'kepenk'),(2*KG+.14,.27,'kepenk'),(2*KG+.14,.31),(2*KG+.16,.31)],'koyu',18);[ku((b+s*(KG+.03),-HY+.07,KZ/2+.1),(.08,.14,KZ+.2),'koyu') for s in(1,-1)];[ku((b+s*(KG+.10),-HY+.36,KZ+.36),(.05,.55,.66),'koyu') for s in(1,-1)]
    [ku((b+s*(KG+.16),-HY+.42,.45),(.15,.15,.9),'serit') for s in(1,-1)]
def kepenk(b,z,y=-HY+.07):
    n=max(1,round((KZ-z)/1.));[res('kepenk',P) for i in range(n) for j in range(2) for P in([(b+KG-2.3*(j),y,z+(KZ-z)*i/n),(b+KG-2.3*(j+1),y,z+(KZ-z)*i/n),(b+KG-2.3*(j+1),y,z+(KZ-z)*(i+1)/n),(b+KG-2.3*j,y,z+(KZ-z)*(i+1)/n)],)];ku((b,y,z+.03),(2*KG,.06,.10),'koyu')
kepenk(BAY[0],2.15);kepenk(BAY[1],3.42);kepenk(BAY[2],3.42);[boru([(b+KG-.14,-HY+.20,KZ+.1),(b+KG-.14,-HY+.20,1.1)],.008,'krom',5) for b in BAY]
ISK=[(x,y) for x in BAY for y in(-2.7,1.6)]                                # asılı floresanlar
for x,y in ISK:
    ku((x,y,4.02),(2.5,.26,.06),'beyaz');[q([(x-1.25,y+s*.13,4.0),(x+1.25,y+s*.13,4.0),(x+1.25,y+s*.20,3.93),(x-1.25,y+s*.20,3.93)],[bol('beyaz',*t) for t in((0,0),(1,0),(1,1),(0,1))]) for s in(1,-1)]
    for s in(1,-1): tor((x-1.2,y+s*.065,3.965),(1,0,0),[(0,.02,'beyaz'),(.03,.02,'isik'),(2.37,.02,'isik'),(2.4,.02,'beyaz')],'isik',6)
    [boru([(x+s*1.0,y,4.05),(x+s*1.0,y,cz(y)-.1)],.006,'koyu',4) for s in(1,-1)]
# ---- takım tezgâhı, sol arka köşe
TY=HY-.62
def tezgah():
    ku((0,0,.88),(4.2,.86,.08),'ahsap');ku((0,.40,1.0),(4.2,.05,.18),'ahsap');ku((0,.05,.24),(4.0,.70,.05),'ahsap');[ku((x,y,.42),(.10,.10,.84),'ahsap') for x in(-2.0,0,2.0) for y in(-.36,.34)];ku((0,-.36,.76),(4.0,.05,.14),'ahsap')
    # mengene
    ku((-1.75,-.30,.96),(.16,.22,.08),'dokum');ku((-1.75,-.36,1.05),(.13,.10,.12),'mavi');ku((-1.75,-.22,1.05),(.13,.10,.12),'mavi');boru([(-1.75,-.40,1.02),(-1.75,-.58,1.02)],.014,'celik',8);boru([(-1.84,-.57,1.02),(-1.66,-.57,1.02)],.007,'celik',6);ku((-1.75,-.31,1.10),(.13,.03,.03),'celik');ku((-1.75,-.27,1.10),(.13,.03,.03),'celik')
    for x,n,h in((-1.15,'teneke1',.20),(-1.0,'teneke1',.20),(-.80,'teneke3',.12),(1.75,'teneke4',.15)): tor((x,.20,.92),(0,0,1),[(0,.062),(.004,.066,n),(h,.066,n),(h+.004,.062,'celik')],'celik',16)
    for x,a in((-.45,-.05),(-.12,.06)): ku((x,.30,1.09),(.23,.012,.31),'ahsap',np.array(((math.cos(a),0,-math.sin(a)),(0,1,0),(math.sin(a),0,math.cos(a)))));c,s=math.cos(a),math.sin(a);res('pano1',[(x+dx*c-dz*s,.292,1.09+dx*s+dz*c) for dx,dz in((-.105,-.14),(.105,-.14),(.105,.12),(-.105,.12))]);ku((x,.288,1.235),(.08,.02,.03),'krom')
    for i in range(7): a=rr.uniform(-.5,.5);L=rr.uniform(.14,.30);x=-.9+.27*i;boru([(x,-.18,.93),(x+L*math.sin(a),-.18+L*math.cos(a),.93)],.007+.002*(i%3),'krom',6);tor((x,-.18,.921),(0,0,1),[(0,.020),(.018,.020)],'krom',10)
    ku((.95,-.15,.935),(.34,.24,.02),'bez',don(.4));tor((1.05,-.12,.945),(0,0,1),[(0,.055),(.05,.06),(.09,.05,'bakir'),(.12,.022),(.16,.018)],'bakir',14);boru([(1.05,-.12,1.09),(1.18,-.14,1.16)],.005,'bakir',5)
    for x,w,h,d_ in((-1.4,.5,.30,.4),(-.75,.42,.24,.36),(.9,.55,.34,.42)): ku((x,.05,.265+h/2),(w,d_,h),'karton',don(rr.normal(0,.08)));ku((x,.05,.268+h),(w*.9,.05,.004),'bez')
    tor((.2,.0,.27),(0,0,1),[(0,.12),(.30,.13),(.30,.12,'yag'),(.26,.115,'yag')],'celik',18);[tor((1.55+.16*i,.02,.27),(0,0,1),[(0,.07),(.18,.075),(.18,.066,'siyah')],('kirmizi','sari')[i],14) for i in range(2)]
yer(tezgah,-6.9,TY)
def dy(ad,x,w,z,h,c='koyu',y=HY-.10): ku((x,y+.014,z+h/2),(w+.05,.024,h+.05),c);res(ad,[(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z+h),(x-w/2,y,z+h)])
dy('alet',-7.0,2.4,1.36,.96)
for i in range(6):                                                         # panodaki aletler; dördüncünün yeri boş
    if i!=3: x=-8.2+2.4*(60+58*i)/900;z=2.32-.96*70/360;L=.96*(230-24*i)/360;boru([(x,HY-.115,z-.02),(x,HY-.115,z-L+.02)],.013-.001*i,'krom',6);[tor((x,HY-.125,z_),(0,1,0),[(0,.032-.002*i),(.016,.032-.002*i)],'krom',12) for z_ in(z-.02,z-L+.02)]
for i in range(4): x=-8.2+2.4*(443+52*i)/900;tor((x,HY-.118,2.20),(0,0,-1),[(0,.014),(.03,.021),(.27,.021),(.30,.012)],('kirmizi','sari','kirmizi','yesil')[i],10);boru([(x,HY-.118,1.90),(x,HY-.118,1.55)],.006,'krom',6)
x=-8.2+2.4*770/900;boru([(x,HY-.118,1.52),(x,HY-.118,2.14)],.014,'ahsap',8);ku((x,HY-.125,2.10),(.36,.06,.09),'dokum')
ku((-7.0,HY-.34,2.40),(2.3,.24,.05),'beyaz');ku((-7.0,HY-.12,2.40),(.06,.24,.04),'koyu');ku((-7.0,HY-.45,2.36),(2.3,.012,.08),'beyaz');[tor((-8.1,HY-.34+s*.05,2.35),(1,0,0),[(0,.018,'beyaz'),(.03,.018,'isik'),(2.17,.018,'isik'),(2.2,.018,'beyaz')],'isik',6) for s in(1,-1)]                                # tezgâhın üstünde kendi lambası
# ---- takım dolabı ve takım arabası
def cekmece():
    ku((0,0,.46),(.70,.48,.80),'kirmizi');[(ku((0,-.246,.16+.125*i),(.64,.012,.105),'kirmizi'),ku((0,-.262,.195+.125*i),(.50,.022,.014),'krom')) for i in range(6)];ku((0,.02,1.02),(.66,.40,.28),'kirmizi');[(ku((0,-.186,.93+.09*i),(.60,.012,.074),'kirmizi'),ku((0,-.20,.955+.09*i),(.44,.02,.012),'krom')) for i in range(3)]
    [tor((sx*.27,sy*.17,.0),(0,0,1),[(0,.03),(.06,.03)],'siyah',10) for sx in(1,-1) for sy in(1,-1)];ku((.12,0,1.17),(.24,.18,.02),'bez',don(.3))
yer(cekmece,-4.25,HY-.42)
def araba():
    for z in(.24,.80): ku((0,0,z),(.86,.50,.03),'kirmizi');[ku((0,s*.25,z+.04),(.86,.015,.07),'kirmizi') for s in(1,-1)];[ku((s*.43,0,z+.04),(.015,.50,.07),'kirmizi') for s in(1,-1)]
    [ku((sx*.41,sy*.23,.52),(.035,.035,.72),'kirmizi') for sx in(1,-1) for sy in(1,-1)];boru([(.43,-.20,.84),(.55,-.20,.92),(.55,.20,.92),(.43,.20,.84)],.013,'krom',8)
    for sx in(1,-1):
        for sy in(1,-1): tor((sx*.38-.015,sy*.20,.065),(1,0,0),[(0,.062),(.03,.062)],'siyah',14);ku((sx*.38,sy*.20,.16),(.05,.05,.10),'celik')
    tor((-.28,.10,.815),(0,0,1),[(0,.034),(.17,.034,'teneke2'),(.175,.02,'celik'),(.21,.012,'celik')],'celik',12);tor((-.18,.14,.815),(0,0,1),[(0,.034),(.17,.034,'teneke3'),(.175,.02,'celik'),(.21,.012,'celik')],'celik',12);tor((.05,.10,.815),(0,0,1),[(0,.07),(.10,.075),(.10,.068,'siyah')],'celik',14)
    [boru([(-.05+.07*i,-.20,.825),(-.02+.07*i,.02,.825)],.008,'krom',6) for i in range(4)];ku((.38,-.06,.72),(.014,.26,.34),'bez');ku((.40,-.04,.62),(.014,.20,.30),'bez');[tor((-.22+.2*i,.02,.255),(0,0,1),[(0,.075),(.004,.08,'teneke%d'%(1+2*(i%2))),(.15,.08,'teneke%d'%(1+2*(i%2))),(.155,.075,'yag')],'celik',14) for i in range(3)]
yer(araba,-3.55,-.4,0,1.25)
# ---- çelik raf, lastikler, variller
def raf():
    [ku((sx*1.08,sy*.24,1.1),(.045,.045,2.2),'koyu') for sx in(1,-1) for sy in(1,-1)]
    for i,z in enumerate((.16,.72,1.28,1.84)):
        ku((0,0,z),(2.2,.52,.035),'koyu');u=.0 if i%2 else .02
        if i in(1,2): res('kutu',[(-1.05,-.20,z+.018),(1.05,-.20,z+.018),(1.05,-.20,z+.37),(-1.05,-.20,z+.37)][::1]);ku((0,.02,z+.17),(2.1,.42,.30),'karton')
    for i in range(6): tor((-.90+.34*i,-.02,.18),(0,0,1),[(0,.12),(.24,.12),(.27,.03),(.30,.03,'siyah')],('haki','kirmizi','celik')[i%3],16)
    [tor((-.86+.42*i,-.02,1.86),(0,0,1),[(0,.15),(.02,.155),(.16,.155),(.16,.06,'siyah')],'dokum' if i%2 else 'celik',18) for i in range(3)];[ku((.55+.33*i,0,2.0),(.24,.30,.26),('kirmizi','haki')[i]) for i in range(2)];[boru([(.47+.33*i,0,2.13),(.47+.33*i,0,2.18),(.63+.33*i,0,2.18),(.63+.33*i,0,2.13)],.01,'siyah',5) for i in range(2)]
yer(raf,-1.95,HY-.46)
def lastik(): tor((0,0,0),(0,0,1),[(0,.245,'siyah'),(0,.31,'lastiky'),(.035,.355,'lastiky'),(.05,.365,'lastik'),(.165,.365,'lastik'),(.18,.355,'lastiky'),(.215,.31,'lastiky'),(.215,.245,'lastiky')],'lastiky',28,False);tor((0,0,0),(0,0,1),[(.215,.245,'siyah'),(.15,.225,'siyah'),(.06,.225,'siyah'),(0,.245,'siyah')],'siyah',28,False)
[yer(lastik,.35+rr.normal(0,.02),HY-.55+rr.normal(0,.02),.222*i,rr.uniform(0,6)) for i in range(4)];[yer(lastik,1.18+rr.normal(0,.02),HY-.60,.222*i,1.) for i in range(3)]
n=len(V);lastik();tor((0,0,.05),(0,0,1),[(0,.235,'jant'),(.02,.235,'jant'),(.05,.19,'jant'),(.06,.10,'jant'),(.10,.07,'jant'),(.10,.03,'koyu')],'jant',24);t_=.16;D=np.array(((1,0,0),(0,math.sin(t_),-math.cos(t_)),(0,math.cos(t_),math.sin(t_))))
for i in range(n,len(V)): V[i]=tuple(D@np.array(V[i])+(1.95,HY-.38,.37))
def varil(c,pompa=False):
    tor((0,0,0),(0,0,1),[(0,.285),(.015,.292),(.29,.288),(.30,.298),(.32,.288),(.58,.288),(.59,.298),(.61,.288),(.87,.292),(.885,.285),(.885,.27),(.865,.268)],c,28);tor((.16,0,.865),(0,0,1),[(0,.03),(.02,.03)],'celik',10)
    if pompa: boru([(.16,0,.87),(.16,0,1.20)],.018,'celik',8);boru([(.16,0,1.18),(.34,0,1.18),(.36,0,1.05)],.014,'celik',8);boru([(.16,0,1.20),(.05,0,1.34)],.009,'kirmizi',6)
yer(varil,8.95,HY-.55,0,.4,'kirmizi');yer(varil,8.32,HY-.50,0,2.8,'mavi',True);yer(varil,8.98,HY-1.22,0,1.,'pas');ku((7.72,HY-.40,.20),(.36,.36,.40),'haki');ku((7.72,HY-.40,.43),(.10,.26,.05),'siyah')
# ---- motor ayağı: sıra altı motor, zincirli vinçle
def motor():
    ku((0,0,.72),(.72,.26,.36),'dokum');ku((0,0,.95),(.74,.20,.13),'dokum');ku((0,0,1.05),(.72,.17,.09),'turuncu');tor((-.12,0,1.09),(0,0,1),[(0,.02),(.03,.02)],'krom',10);ku((0,-.02,.47),(.60,.22,.16),'siyah');[tor((-.29+.116*i,.10,.93),(0,.6,1),[(0,.012),(.05,.012),(.09,.007,'beyaz')],'beyaz',8) for i in range(6)]
    boru([(-.31,-.17,.92),(.30,-.17,.92)],.045,'pas',10);[boru([(-.29+.116*i,-.08,.92),(-.29+.116*i,-.17,.92)],.030,'pas',8) for i in range(6)];boru([(.02,-.17,.90),(.02,-.20,.62)],.035,'pas',10);tor((-.40,0,.62),(-1,0,0),[(0,.09),(.05,.09),(.05,.03)],'celik',18);tor((-.40,0,.92),(-1,0,0),[(0,.06),(.04,.06),(.05,.16,'koyu'),(.055,.16,'koyu')],'celik',16);tor((.37,0,.70),(1,0,0),[(0,.19),(.05,.19),(.05,.06)],'celik',28)
    tor((.10,.05,1.12),(0,0,1),[(0,.05),(.08,.05),(.08,.14,'siyah'),(.17,.14,'siyah'),(.18,.03,'krom')],'celik',20);tor((-.22,.16,.86),(0,.3,1),[(0,.05),(.14,.05)],'celik',14)
    [ku((.0,s*.34,.05),(1.1,.08,.08),'kirmizi') for s in(1,-1)];ku((.50,0,.06),(.10,.74,.08),'kirmizi');ku((.50,0,.40),(.09,.09,.66),'kirmizi');boru([(.50,0,.70),(.42,0,.70)],.05,'celik',10);[tor((x,s*.34-.02,.04),(0,1,0),[(0,.045),(.04,.045)],'siyah',12) for x in(-.5,.5) for s in(1,-1)]
    [boru([(x,0,1.09),(0,0,1.95)],.008,'krom',5) for x in(-.28,.28)]
yer(motor,-6.5,-1.7,0,.35)
def zincir(x,y,z0,z1,k=.045):
    n_=int((z1-z0)/(k*1.45))
    for i in range(n_): z=z0+k*1.45*i;w=.016;a=(w,0) if i%2 else (0,w);boru([(x+a[0],y+a[1],z),(x+a[0],y+a[1],z+k),(x-a[0],y-a[1],z+k),(x-a[0],y-a[1],z),(x+a[0],y+a[1],z)],.0055,'celik',4)
kir((-9.4,-1.7,4.55),(-3.2,-1.7,4.55),.14,.24,'sari');ku((-6.5,-1.7,4.33),(.34,.26,.20),'koyu');tor((-6.5,-1.84,4.18),(0,1,0),[(0,.13),(.28,.13)],'sari',18);zincir(-6.5,-1.7,2.02,4.10);boru([(-6.5,-1.7,2.04),(-6.46,-1.7,1.98),(-6.5,-1.7,1.93),(-6.55,-1.7,1.97)],.012,'krom',6);[zincir(-6.5+s*.10,-1.58,1.25,4.14,.036) for s in(1,-1)]
# ---- sağ duvar: saat, takvim, iş tahtası, koltuk; sol duvar: hava kompresörü, hortum
def dx_(ad,y,w,z,h,s=1,c='koyu'): X=s*(HX-.10);ku((X+s*.014,y,z+h/2),(.024,w+.05,h+.05),c);P=[(X,y+s*w/2,z),(X,y-s*w/2,z),(X,y-s*w/2,z+h),(X,y+s*w/2,z+h)];res(ad,P)
dx_('tahta',.2,1.8,1.40,1.2,1,'ahsap');dx_('takvim',1.75,.45,1.45,.60);dx_('saat',.2,.50,2.95,.50);dx_('sig',-1.6,.60,1.75,.40);dx_('goz',2.75,.60,1.70,.40);dx_('anahtar',-4.3,.84,1.35,.588,1,'ahsap');dx_('hiz',-3.0,.60,1.85,.40)
ku((HX-.12,.2,1.36),(.10,1.8,.03),'ahsap');[ku((HX-.13,-.3+.2*i,1.385),(.02,.07,.018),'beyaz') for i in range(2)]
def koltuk():                                                              # hurdadan çıkma araba koltuğu; kolçağı bantlı
    ku((0,0,.27),(.56,1.30,.20),'deri');ku((-.02,0,.12),(.50,1.2,.10),'koyu');D=np.array(((.97,0,.24),(0,1,0),(-.24,0,.97)));ku((.30,0,.62),(.17,1.30,.58),'deri',D);[ku((-.02,s*.33,.375),(.50,.012,.012),'siyah') for s in(-1,0,1)];ku((-.08,.3,.376),(.20,.14,.006),'bez');res('teneke4',[(-.2,-.45,.383),(-.2,-.25,.383),(.05,-.25,.383),(.05,-.45,.383)])
yer(koltuk,HX-.62,.35);ku((HX-.42,-.75,.22),(.42,.42,.44),'ahsap');tor((HX-.44,-.70,.44),(0,0,1),[(0,.08),(.15,.075),(.19,.05),(.20,.055,'siyah')],'krom',18);tor((HX-.36,-.88,.44),(0,0,1),[(0,.03),(.085,.038),(.085,.034),(.07,.033,'yag')],'beyaz',14)
def komp():
    tor((0,-.62,.42),(0,1,0),[(0,.10),(.03,.22),(.08,.26),(1.16,.26),(1.21,.22),(1.24,.10)],'yesil',26);[ku((s*.16,y,.10),(.05,.07,.20),'koyu') for s in(1,-1) for y in(-.4,.4)];ku((0,0,.70),(.34,.90,.03),'koyu');ku((0,.24,.82),(.20,.26,.22),'dokum');[ku((0,.24,.95+.03*i),(.24,.24,.012),'dokum') for i in range(5)];tor((-.02,-.24,.83),(0,1,0),[(-.14,.10),(.14,.10)],'mavi',18)
    tor((.16,.24,.84),(1,0,0),[(0,.19),(.04,.19)],'koyu',24);tor((.16,-.24,.83),(1,0,0),[(0,.07),(.04,.07)],'koyu',16);[boru([(.18,.24+a*.19,.84+b*.0),(.18,-.24+a*.07,.83)],.008,'siyah',4) for a,b in((1,0),(-1,0))];boru([(0,.24,1.1),(0,.45,1.05),(0,.5,.68)],.012,'bakir',8);tor((.0,.0,.68),(0,0,1),[(0,.012),(.09,.012),(.09,.035,'beyaz'),(.10,.035,'beyaz')],'bakir',12)
yer(komp,-HX+.45,1.2);dx_('max',-1.7,.66,3.05,.44,-1);dx_('sig',.2,.54,1.75,.36,-1)
for i in range(4): r_=.20-.012*i;boru([(-HX+.16+.02*i,-3.2+r_*math.cos(t),1.75+r_*math.sin(t)) for t in np.linspace(0,2*np.pi,20)],.012,'siyah',5)
boru([(-HX+.10,-3.2,1.75),(-HX+.24,-3.2,1.75)],.05,'kirmizi',10);boru([(-HX+.2,-3.0,1.75),(-HX+.22,-2.95,.6),(-HX+.35,-2.9,.02),(-HX+1.1,-2.4,.015),(-HX+1.9,-2.7,.015)],.012,'siyah',5)
tor((-HX+.26,-4.2,.10),(0,0,1),[(0,.075),(.42,.075),(.48,.03),(.52,.03,'siyah')],'kirmizi',16);tor((HX-.26,-5.0,.10),(0,0,1),[(0,.075),(.42,.075),(.48,.03),(.52,.03,'siyah')],'kirmizi',16)
# kriko, sehpalar, yatar tahta
def kriko(): ku((0,0,.09),(.62,.26,.10),'kirmizi');[tor((x,s*.15-.02,.05),(0,1,0),[(0,.05),(.04,.05)],'siyah',12) for x in(-.25,.25) for s in(1,-1)];tor((.22,0,.14),(0,0,1),[(0,.05),(.03,.055)],'celik',12);boru([(-.28,0,.12),(-1.0,0,.72)],.015,'celik',8)
yer(kriko,3.05,2.0,0,-.5)
def sehpa(): [boru([(sx*.13,sy*.13,0),(sx*.03,sy*.03,.30)],.012,'sari',5) for sx in(1,-1) for sy in(1,-1)];boru([(0,0,.28),(0,0,.42)],.018,'celik',8);ku((0,0,.43),(.09,.05,.03),'celik')
[yer(sehpa,x,y) for x,y in((3.5,2.75),(3.85,2.55))]
def yatar(): ku((0,0,.09),(1.0,.46,.03),'ahsap');ku((-.40,0,.12),(.20,.36,.05),'deri');[tor((sx*.42,sy*.17,.03),(1,0,0),[(0,.03),(.02,.03)],'siyah',10) for sx in(1,-1) for sy in(1,-1)]
yer(yatar,4.55,3.4,0,.35)
[boru([(x,HY-.09,1.3),(x,HY-.09,ZE-.1)],.013,'celik',6) for x in(-4.55,2.6)];ku((2.6,HY-.12,1.45),(.22,.14,.30),'celik');ku((2.6,HY-.20,1.48),(.05,.03,.10),'kirmizi');boru([(HX-.09,-4.9,1.3),(HX-.09,-4.9,ZE-.1)],.013,'celik',6)
# resimdeki havalandırma kanalı, elektrik panosu, kiriş üstü şişeler
for k in range(8):
    x=-8.4+2.4*k;ku((x,HY-1.05,4.18),(2.36,.52,.40),'celik');ku((x+1.2,HY-1.05,4.18),(.05,.56,.44),'koyu');[kir((x,HY-1.05+s*.22,4.38),(x,HY-1.05+s*.22,cz(HY-1.05)-.1),.02,.02,'koyu') for s in(1,-1)]
    if k%2: ku((x,HY-1.32,4.18),(.70,.02,.24),'koyu');[ku((x-.30+.06*j,HY-1.335,4.18),(.035,.012,.20),'celik') for j in range(11)]
for k in range(9): x0=-HX+.1+2.13*k;res('kiris2',[(x0,HY-.105,1.225),(x0+2.13,HY-.105,1.225),(x0+2.13,HY-.105,1.315),(x0,HY-.105,1.315)]);res('kiris2',[(x0,HY-.105,2.335),(x0+2.13,HY-.105,2.335),(x0+2.13,HY-.105,2.425),(x0,HY-.105,2.425)])
for x in(3.6,): ku((x,HY-.14,1.78),(.40,.14,.63),'koyu');res('pano_k',[(x-.205,HY-.212,1.46),(x+.205,HY-.212,1.46),(x+.205,HY-.212,2.10),(x-.205,HY-.212,2.10)]);boru([(x,HY-.10,2.10),(x,HY-.10,ZE-.1)],.018,'celik',8);boru([(x-.12,HY-.10,1.46),(x-.12,HY-.10,.05)],.018,'celik',8)
for k,(x,c,h) in enumerate(((-3.0,'kirmizi',.17),(-2.86,'mavi',.15),(-2.72,'sari',.19),(-2.56,'turuncu',.16),(-2.44,'haki',.13),(.35,'teneke1',.18),(.52,'teneke3',.12),(.66,'kirmizi',.17),(5.0,'haki',.20),(5.17,'teneke4',.15),(5.33,'mavi',.18),(5.9,'sari',.16))): tor((x,HY-.17,1.32),(0,0,1),[(0,.040),(h*.7,.040),(h*.82,.016),(h,.016,'siyah')],c,12)
ku((-1.2,HY-.17,1.315),(4.6,.16,.012),'kiris');ku((5.4,HY-.17,1.315),(1.4,.16,.012),'kiris')
print('köşe',len(V),'üçgen',sum(len(f)-2 for f in F))
k1=k0[k0.index("me=bpy.data.meshes.new('AO')"):];exec(k1[:k1.index("json.dump")].replace("SM_AO_Oda","SM_MH_Oda").replace("M_AO_Esya","M_MH_Esya").replace("/tmp/t/ao.blend","/tmp/t/mh.blend"));json.dump(ISK+[(-7.0,HY-.34,2.30,.34)],open('/tmp/t/mh_isik.json','w'))
# ================================================ dışarısı: üssün öbür yapıları gibi oyunun ışığında
V.clear();F.clear();U.clear();A2=A;S_=2048;A=np.zeros((S_,S_,4),'uint8');A[:]=(120,128,122,170);Yi=dict(Y);Y.clear()
for i,ad in enumerate(('sac','etek','cati','kepenk')): x,y,w,h=Yi[ad];A[2:2+h,2+i*512:2+i*512+w]=A2[y:y+h,x:x+w];Y[ad]=(2+i*512,2,w,h)
g_=A[2:510,1026:1534,:3].astype('f');A[2:510,1026:1534,:3]=np.clip(g_*np.float32((1.32,1.36,1.38)),0,255)
def adl(d,e,k):
    d.rectangle([10,10,1190,190],outline=(226,222,206),width=6);d.text((640,78),'MOTOR POOL',font=Fk(104),fill=(232,228,212),anchor='mm');d.text((640,152),'CAPE HALCYON SPACE CENTER   -   WE KEEP IT ROLLING',font=Fk(30),fill=(222,176,70),anchor='mm')
    L=lambda P,c:d.polygon([(118+x*640,100-y*640) for x,y in P],fill=c);L([(-.125,.030),(-.060,.048),(-.030,.066),(.004,.064),(.026,.042),(.040,.010),(.070,-.060),(.086,-.098),(.060,-.080),(.030,-.052),(-.004,-.034),(-.030,-.010),(-.050,.026)],(232,228,212));L([(-.010,.030),(.060,.105),(.066,.050),(.050,.000),(.020,-.010)],(214,120,40))
cizim('adlevha',0,516,1200,200,(44,66,84),adl,150)
for i in range(3): cizim('no%d'%i,1204+204*i,516,200,200,(206,170,50),(lambda s:lambda d,e,k:d.text((100,104),s,font=Fk(150),fill=(30,32,34),anchor='mm'))(str(i+1)),150)
cizim('yavas',0,720,300,200,(222,222,206),tb((('5 MPH',.38,62),('SOUND HORN',.76,30)),0,(30,34,40)),150)
bt=np.float32((140,150,152))[None,None]*(1+.05*ncd(500,500,40)+.04*ncd(500,500,1.2)+.03*ncd(500,500,8))[...,None];bt[:3]*=.6;bt[:,:3]*=.6;[cv2.ellipse(bt,(int(rg.uniform(60,440)),int(rg.uniform(60,440))),(int(rg.uniform(8,34)),int(rg.uniform(8,24))),0,0,360,(96,102,104),-1,cv2.LINE_AA) for _ in range(5)];yuzey('beton',304,720,500,500,cv2.GaussianBlur(bt,(0,0),.9),200)
cizim('cam',808,720,360,120,(44,56,64),lambda d,e,k:[d.polygon([(x,120),(x+50,0),(x+80,0),(x+30,120)],fill=(74,90,98)) for x in(20,150,280)],60)
for i,(ad,c,p,as_) in enumerate((('kiris',(92,102,100),160,.35),('sari',(212,158,30),130,.6),('koyu',(56,62,64),150,.4),('beyaz',(222,218,204),130,.3),('siyah',(30,30,31),160,0),('serit',(212,158,30),130,0),('kirmizi',(158,34,24),120,.5),('celik',(150,152,148),110,.1))): koy(ad,c,(i%8)*254,1230,250,250,p,as_,.06,(lambda h,w:np.where((np.mgrid[:h,:w].sum(0)//42)%2==0,0,-.86).astype('f')) if ad=='serit' else None)
cv2.imwrite('/home/claude/aether9/Kaynak_Varliklar/Paket/Dis/T_DV_Garaj.png',A)
def bol(ad,a,b,k=2): x,y,w,h=Y[ad];return((x+k+min(max(a,0),1)*(w-2*k))/2048,(y+k+min(max(b,0),1)*(h-2*k))/2048)
govde(True);E=.42;cd=lambda y:cz(y)+.10
for sy in(1,-1):                                                           # çatı, saçak, oluk
    for i in range(10): x0=-HX-.35+(2*HX+.7)/10*i;x1=x0+(2*HX+.7)/10;[q([(x0,sy*a,cd(a)),(x1,sy*a,cd(a)),(x1,sy*b,cd(b)),(x0,sy*b,cd(b))][::sy],[bol('cati',*t) for t in((0,0),(1,0),(1,1),(0,1))][::sy]) for a,b in((0,2.05),(2.05,4.1),(4.1,HY+E))]
    ku((0,sy*(HY+E+.05),cd(HY+E)-.05),(2*HX+.72,.13,.13),'kiris');[boru([(x,sy*(HY+E+.03),cd(HY+E)-.1),(x,sy*(HY+.18),cd(HY+E)-.45),(x,sy*(HY+.18),.12)],.05,'kiris',8) for x in(-HX-.05,HX+.05)]
    [kir((sx*(HX+.33),0,cd(0)-.05),(sx*(HX+.33),sy*(HY+E),cd(HY+E)-.05),.05,.20,'beyaz') for sx in(1,-1)]
ku((0,0,ZR+.16),(2*HX+.7,.36,.06),'kiris');[(tor((x,0,ZR+.10),(0,0,1),[(0,.22),(.34,.22),(.36,.33),(.44,.33),(.60,.05)],'kiris',16)) for x in(-3.2,3.2)]
for i,b in enumerate(BAY):
    [ku((b+s*(KG+.06),-HY-.12,KZ/2),(.12,.08,KZ),'kiris') for s in(1,-1)];ku((b,-HY-.12,KZ+.06),(2*KG+.24,.08,.14),'kiris')
    for s in(1,-1): x=b+s*(KG+.28);tor((x,-HY-.45,-.05),(0,0,1),[(0,.085),(1.05,.085),(1.10,.05)],'serit',14)
    x=b+KG+.42 if i<2 else b-KG-.42;res('no%d'%i,[(x-.24,-HY-.13,2.5),(x+.24,-HY-.13,2.5),(x+.24,-HY-.13,2.98),(x-.24,-HY-.13,2.98)]);ku((x,-HY-.115,2.74),(.52,.02,.52),'koyu')
    boru([(b,-HY-.1,4.42),(b,-HY-.35,4.62),(b,-HY-.80,4.62),(b,-HY-.95,4.50)],.022,'koyu',6);tor((b,-HY-.97,4.50),(0,-.15,-1),[(0,.05),(.05,.07),(.10,.20),(.17,.24)],'beyaz',18)
kepenk(BAY[0],2.15,-HY-.02);[kepenk(b,3.42,-HY-.02) for b in BAY[1:]]
ku((0,-HY-.16,4.18),(5.0,.05,.84),'koyu');res('adlevha',[(-2.44,-HY-.19,3.775),(2.44,-HY-.19,3.775),(2.44,-HY-.19,4.585),(-2.44,-HY-.19,4.585)])
for i in range(8): x0=-HX+2.4*i;res('beton',[(x0,-HY-2.05,-.015),(x0+2.4,-HY-2.05,-.015),(x0+2.4,-HY,.0),(x0,-HY,.0)])     # kapı önü betonu yola iner
[ku(c,s,'beton') for c,s in(((0,0,-.10),(2*HX+.3,2*HY+.3,.19)),((HX+.6,0,-.10),(1.0,2*HY,.12)))]
res('yavas',[(HX+.03-1.1,-HY-.125,1.6),(HX+.03-.5,-HY-.125,1.6),(HX+.03-.5,-HY-.125,2.0),(HX+.03-1.1,-HY-.125,2.0)])
print('dış üçgen',sum(len(f)-2 for f in F));bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('SM_MH_Dis');me.from_pydata([tuple(100*c for c in p) for p in V],[],F);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([(u,1-v) for t in U for u,v in t]).ravel());me.materials.append(bpy.data.materials.new('DV_Garaj'));o=bpy.data.objects.new('SM_MH_Dis',me);bpy.context.scene.collection.objects.link(o)
o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.export_scene.fbx(filepath=K+'SM_MH_Dis.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
