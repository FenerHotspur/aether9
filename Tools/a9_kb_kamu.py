# PORT HALCYON'un ortak yerleri: ahşap kilise, ilkokul (bahçesinde roket tırmanma demiri), sağlık ocağı (yeşil haç), itfaiye. Hepsi özgün; dönem 1950'ler - 1969.
# -> Paket/Kasaba/SM_KB_{Kilise,Okul,Klinik,Itfaiye,KamuYer}.fbx + T_KB_Kamu.png.  python3 Tools/a9_kb_kamu.py     Ön yüz -Y'ye bakar, y = 0; SM_KB_KamuYer kasabanın ekseninde. Işığı: Tools/a9_ev_isik.py Kilise kb ...
e_=open('/home/claude/aether9/Tools/a9_kb_evler.py',encoding='utf-8').read()
exec(e_[:e_.index("AH=dict(on=")]);exec(e_[e_.index("def blok(c,"):e_.index("kp('blokC'")]);exec(e_[e_.index("F2='"):e_.index("kp('sokak'")]);exec(e_[e_.index("def duz("):e_.index("for i,z in enumerate((('beyaz'")].replace('2162+(i%14)*114,1560','8+(i%30)*114,1816'))
A[:]=(90,96,100,200);Y.clear();rg=np.random.default_rng(1963)
yx=lambda h,w:np.mgrid[0:h,0:w].astype('f')
# ---- yüzeyler, 100 piksel = 1 m
def tahta(h=520,w=1000,c=(232,230,220)):                                            # beyaz bindirme tahta: her sıranın altında gölge, uç uca ekler, dipte küf, yer yer dökülmüş boya
    yy,xx=yx(h,w);s=(yy//14).astype(int);k=(yy%14)/14;t=np.float32(c[::-1])*(1+.022*gr(60,1.2,h,w)+.02*gr(40,40,h,w)+np.float32(rg.normal(0,.022,64))[s%64])[...,None];t*=(1-.50*np.clip((k-.86)/.14,0,1)+.05*np.clip(1-k*5,0,1))[...,None]
    for j in range(h//14+1):
        x=int(rg.integers(0,w));t[j*14:j*14+13,x:x+2]*=.62
    dk=np.clip(gr(16,3,h,w)*.55+gr(60,30,h,w)*.45-1.45,0,1)*2.2;dk=np.clip(dk,0,1)[...,None];t=t*(1-dk*.8)+np.float32((104,122,134))*dk*.8;dp=np.clip((yy-h*.80)/(h*.2),0,1)[...,None]**1.5;return t*(1-.20*dp)+np.float32((70,96,92))*.14*dp
def tugla(h=520,w=1000,c=(158,92,68)):
    yy,xx=yx(h,w);b=(yy//8).astype(int);o=(b%2)*11;a=((xx+o)//22).astype(int);R=np.float32(rg.normal(0,1,(97,61)));n=R[b%97,a%61];t=np.float32(c[::-1])*(1+.10*n+.05*gr(1.1,1.1,h,w)+.05*gr(70,70,h,w))[...,None]+np.float32((6,2,14))*R[(b*7)%97,(a*3)%61][...,None];de=((yy%8)<1.3)|(((xx+o)%22)<1.3);t[de]=t[de]*.25+np.float32((150,160,166))*.75;dp=np.clip((yy-h*.86)/(h*.14),0,1)[...,None];return t*(1-.28*dp)
def karo(h,w,d,c,g=.8): yy,xx=yx(h,w);t=np.float32(c[::-1])*(1+.04*gr(1,1,h,w)+.05*gr(40,40,h,w))[...,None];t[((yy%d)<2)|((xx%d)<2)]*=g;return t
kp('tahta',tahta(),0,0);kp('tugla',tugla(),1004,0);kp('blok',blok((196,206,196)),2008,0);kp('kirec',blok((222,216,200)),3012,0)
h_,w_=300,600;yy,xx=yx(h_,w_);t=np.float32((92,100,104))*(1+.09*gr(1.1,1.1,h_,w_)+.06*gr(30,30,h_,w_))[...,None]*(1-.20*((yy%25)<2))[...,None]*(1-.14*((((xx+(yy//25)*17)%50))<1.6))[...,None]*(1+.08*np.float32(rg.normal(0,1,(12,14)))[(yy//25).astype(int)%12,((xx+(yy//25)*17)//50).astype(int)%14])[...,None];kp('kiremit',t,0,524,235)
yy,xx=yx(300,600);t=np.float32((150,156,158))*(1+.04*gr(2,60,300,600)+.05*gr(40,40,300,600))[...,None]*(1-.30*((xx%40)<3)+.12*(((xx%40)>=3)&((xx%40)<6)))[...,None];pa=np.clip(gr(6,50,300,600)*.6+gr(40,30,300,600)*.5-.75,0,1)[...,None];t=t*(1-pa*.7)+np.float32((52,84,126))*pa*.7;kp('sac',t,604,524,140)
kp('zift',np.float32((74,78,80))*(1+.08*gr(1,1,300,300)+.10*gr(30,30,300,300))[...,None],1208,524,240);kp('beton',blok((178,172,160),260,520)*.96,1512,524,230);t=np.float32((66,68,68))*(1+.10*gr(1.,1.,300,600)+.07*gr(50,50,300,600))[...,None];kp('asfalt',t,2036,524,235);t=np.float32((150,170,184))*(1+.13*gr(1.5,1.5,300,600)+.07*gr(40,40,300,600))[...,None];kp('cakil',t,2640,524,240)
yy,xx=yx(300,600);t=np.float32((108,140,156))*(1+.06*gr(1,1,300,600)+.08*gr(40,40,300,600))[...,None];kp('kum',t,3244,524,240)
# ---- pencere ve kapılar (saydamlık 44: akşam içeriden yanar)
def cerc(t,c,k): t[:k]=t[-k:]=np.float32(c[::-1]);t[:,:k]=t[:,-k:]=np.float32(c[::-1]);return t
def sinif(i,h=170,w=300):                                                           # okul penceresi: üç göz, alt kanat açılır; camda çocukların kesip yapıştırdığı kâğıt roketler, yıldızlar
    yy,xx=yx(h,w);t=np.float32((96,92,76))*(.70+.5*(1-yy/h))[...,None]*(1+.10*gr(30,8,h,w))[...,None];t[:int(h*.30)]=np.float32((120,150,158))*(1+.05*gr(30,30,int(h*.3),w))[...,None]
    im=Image.fromarray(np.uint8(t.clip(0,255)[:,:,::-1]));d=ImageDraw.Draw(im);r=np.random.default_rng(i+5)
    for k in range(6):
        x,y=r.integers(20,w-20),r.integers(int(h*.42),h-26);c=((214,82,60),(232,196,84),(236,232,216),(96,150,176),(110,160,96))[r.integers(0,5)]
        if k%2: d.polygon([(x,y-15),(x+6,y-5),(x+6,y+8),(x+11,y+15),(x-11,y+15),(x-6,y+8),(x-6,y-5)],fill=c)
        else: d.polygon([(x+9*(1 if j%2==0 else .42)*math.sin(j*math.pi/5),y-9*(1 if j%2==0 else .42)*math.cos(j*math.pi/5)) for j in range(10)],fill=c)
    t=np.asarray(im)[:,:,::-1].astype('f')
    for x in(w//3,2*w//3): t[:,x-4:x+4]=(176,184,184);t[:,x+4:x+6]*=.6
    t[int(h*.62):int(h*.62)+6]=(176,184,184);return cerc(t,(188,190,184),8)
for i in range(3): kp('sinif%d'%i,sinif(i),i*304,828,44)
def vitray(h=300,w=110):                                                             # sivri kemerli kilise camı: baklava kurşun, soluk amber, yeşil ve gök mavisi
    yy,xx=yx(h,w);u=((xx+yy)//26).astype(int);v=((xx-yy)//26).astype(int);C=np.float32([(70,150,206),(96,170,196),(120,160,120),(176,170,120),(90,140,190)]);t=C[(u*3+v*5)%5]*(1+.10*gr(5,5,h,w))[...,None];t[(((xx+yy)%26)<2)|(((xx-yy)%26)<2)]=(34,36,38);r=w/2;R=w*1.0;ust=np.where(yy<R*.87,np.maximum(np.hypot(xx-0,yy-R*.87)-R,np.hypot(xx-w,yy-R*.87)-R),-9);t[ust>-7]=(206,214,216);t[:,:6]=t[:,-6:]=t[-8:]=(206,214,216);t[:,int(r)-2:int(r)+3]=(206,214,216);return t,ust>0
vt,vm=vitray();kp('vitray',vt,920,828,44);x,y,w,h=Y['vitray'];tt=tahta(300,110);A[y:y+h,x:x+w,:3][vm]=tt[vm].clip(0,255);A[y:y+h,x:x+w,3][vm]=225
def kanat(c,h=280,w=200,cam=0):
    t=np.zeros((h,w,3),'f');t[:]=np.float32(c[::-1])*(1+.03*gr(2,40,h,w)+.03*gr(30,30,h,w))[...,None];n=2
    for j in range(n):
        a=j*w//n;t[:,a:a+3]*=.5
        for b,e in((18,118),(136,196),(212,262)):
            q0,q1=(a+18,b*h//280),(a+w//n-18,e*h//280)
            if cam and b<130: t[q0[1]:q1[1],q0[0]:q1[0]]=(84,92,86)
            cv2.rectangle(t,q0,q1,tuple(float(v)*.60 for v in c[::-1]),3)
    t[:, :6]=t[:,-6:]=t[:6]=(212,220,222);cv2.circle(t,(w//2-12,h//2+14),5,(90,170,196),-1,cv2.LINE_AA);cv2.circle(t,(w//2+12,h//2+14),5,(90,170,196),-1,cv2.LINE_AA);return t
kp('kkapi',kanat((142,42,36)),1034,828);kp('okapi',kanat((72,112,124),cam=1),1238,828);kp('cpkapi',kanat((206,210,204),240,200,cam=1),1442,828)
h,w=360,380;yy,xx=yx(h,w);t=np.float32((38,40,166))*(1+.03*gr(30,3,h,w)+.05*gr(50,50,h,w))[...,None]*(1-.40*((yy%60)<3)+.10*(((yy%60)>=3)&((yy%60)<6)))[...,None]
for i in range(4): a=18+i*88;t[72:112,a:a+80]=(92,104,100);cv2.rectangle(t,(a,72),(a+80,112),(28,28,120),3)
dp=np.clip((yy-h*.8)/(h*.2),0,1)[...,None];t=t*(1-.3*dp);kp('gkapi',t,1646,828)
yy,xx=yx(200,110);t=np.float32((206,212,214))*(1-.55*np.clip((yy%14)/14-.45,0,1))[...,None];kp('panjur',cerc(t,(226,224,214),8),2030,828)
yy,xx=yx(260,300);t=np.float32((168,176,160))*(1+.18*np.cos(xx/20*2*math.pi/1.)*np.cos(yy/20*2*math.pi/1.)+.05*gr(20,20,260,300))[...,None];t[((yy%20)<2)|((xx%20)<2)]=(196,204,204);kp('camtugla',t,2144,828,44)
kp('klpen',cerc(np.float32((104,100,84))*(.7+.5*np.linspace(1,0,130)[:,None,None]*np.ones((130,220,1)))*(1-.35*((np.mgrid[0:130,0:220][0]%10)<4))[...,None],(200,202,196),7),2448,828,44)
# ---- yazılar
B_=(40,44,52);KR=(236,232,218)
kp('kilise',tab(420,300,KR,(('HALCYON',40,54,B_),('COMMUNITY CHURCH',88,44,B_),('SUNDAY 10 AM - ALL WELCOME',132,30,(96,60,44)),('PRAY FOR THE THREE',190,42,(150,44,36)),('AND FOR THOSE WHO WAIT',238,34,(150,44,36))),(120,92,62)),2672,828)
kp('okulad',tab(900,90,(70,104,116),(('PORT HALCYON ELEMENTARY SCHOOL',48,70,(240,238,226)),)),3096,828)
kp('okulpano',tab(420,200,(28,48,42),(('HAVE A SAFE SUMMER',40,44,(236,236,224)),('SCIENCE FAIR 1ST PLACE',92,36,(238,210,110)),('R. OKAFOR - "MY ROCKET"',132,34,(236,236,224)),('SEE YOU AFTER THE MOON',174,34,(170,210,220))),(178,150,104)),3096,922)
kp('klinikad',tab(620,80,(238,238,230),(('PORT HALCYON CLINIC',42,62,(36,92,66)),)),906,1400);t=np.zeros((160,160,3),'f');t[:]=(232,238,240);t[56:104,20:140]=(74,122,30);t[20:140,56:104]=(74,122,30);kp('hac',t,1534,1400,60);kp('acil',tab(260,60,(238,238,230),(('AMBULANCE',32,48,(36,92,66)),)),1700,1400)
kp('itfaiyead',tab(700,80,(236,232,220),(('PORT HALCYON FIRE DEPARTMENT',42,60,(150,32,28)),)),3096,1130);kp('no1',tab(100,80,(150,32,28),(('1',42,80,(236,232,220)),)),3800,1130);kp('yangin',tab(420,200,(236,232,220),(('FIRE DANGER TODAY',36,40,B_),('HIGH',96,84,(176,96,20)),('LAUNCH WATCH: CREW ON CALL',166,32,(150,32,28))),(150,32,28)),2672,1132)
im=Image.new('RGB',(900,240),(150,190,206));d=ImageDraw.Draw(im);r=np.random.default_rng(3)      # çocukların duvar resmi: Ay, roket, el ele çocuklar
d.rectangle((0,186,900,240),fill=(104,152,88));d.ellipse((690,16,800,126),fill=(238,230,190));[d.ellipse((x,y,x+14,y+14),fill=(214,204,160)) for x,y in((720,46),(752,80),(766,40))];d.polygon([(420,30),(452,70),(452,160),(476,196),(364,196),(388,160),(388,70)],fill=(236,234,224));d.rectangle((388,96,452,112),fill=(200,70,52));d.ellipse((404,66,436,98),fill=(80,120,156));d.polygon([(392,196),(420,236),(448,196)],fill=(236,150,50))
for k in range(9):
    x=40+k*36 if k<8 else 560;y=170;c=((206,84,64),(84,120,170),(232,190,80),(110,160,100))[k%4];sk=((222,178,146),(120,82,60),(180,130,96))[k%3];d.ellipse((x-9,y-36,x+9,y-18),fill=sk);d.polygon([(x-9,y-18),(x+9,y-18),(x+13,y+16),(x-13,y+16)],fill=c);d.line((x-5,y+16,x-5,y+34),fill=(50,50,60),width=4);d.line((x+5,y+16,x+5,y+34),fill=(50,50,60),width=4);d.line((x-20,y-4,x+20,y-4),fill=sk,width=4)
[d.polygon([(x+10*(1 if j%2==0 else .42)*math.sin(j*math.pi/5),y-10*(1 if j%2==0 else .42)*math.cos(j*math.pi/5)) for j in range(10)],fill=(244,236,180)) for x,y in((560,40),(620,86),(300,50),(500,30),(850,150),(230,96))];t=np.asarray(im)[:,:,::-1].astype('f')*(1+.05*gr(1.2,1.2,240,900)+.05*gr(40,40,240,900))[...,None];kp('resim',t,0,1112)
for i,z in enumerate((('beyaz',(226,224,214),215),('koyu',(24,25,26),220),('celik',(150,154,154),110),('ampul',(255,206,128),25),('kirmizi',(170,44,36),140),('mavi',(58,100,140),140),('sari',(212,170,62),150),('yesil',(48,100,74),150),('krom',(188,192,192),70),('toprak',(74,56,40),240),('ahsap',(136,112,84),225),('altin',(206,166,80),60),('lastik',(34,34,35),230),('griboya',(120,128,128),190),('turuncu',(208,110,48),150))): duz(z[0],z[1],i,z[2])
cv2.imwrite(K+'T_KB_Kamu.png',A)
exec(e_[e_.index("MT=['KB_Evler']"):e_.index("E=.9;P9")].replace('KB_Evler','KB_Kamu'))
cift=lambda P,uv:q(P,uv)
def kutu(ad,x0,x1,y0,y1,z0,z1,bx=10.,bz=5.2,arka=1):                                  # dört duvar
    dose(ad,(x0,y0,z0),(1,0,0),(0,0,1),x1-x0,z1-z0,bx,bz);dose(ad,(x1,y0,z0),(0,1,0),(0,0,1),y1-y0,z1-z0,bx,bz);dose(ad,(x0,y1,z0),(0,-1,0),(0,0,1),y1-y0,z1-z0,bx,bz)
    if arka: dose(ad,(x1,y1,z0),(-1,0,0),(0,0,1),x1-x0,z1-z0,bx,bz)
def besik(ad,x0,x1,y0,y1,z,h,e=.45,bx=6.,by=3.):                                        # mahya Y yönünde; iki yüz, alt yüz ve kalkan tahtası
    m=(x0+x1)/2;W=(x1-x0)/2;eg=h/W;L=y1-y0+2*e
    for s in(-1,1):
        n=math.ceil(L/bx)
        for i in range(n):
            a,b=y0-e+i*L/n,y0-e+(i+1)*L/n;o=(m+s*(W+e),a,z-eg*e);P=[(m+s*(W+e),a,z-eg*e),(m+s*(W+e),b,z-eg*e),(m,b,z+h),(m,a,z+h)];uv=[bol(ad,*u) for u in((0,1),(1,1),(1,0),(0,0))];q(P if s>0 else P[::-1],uv if s>0 else uv[::-1]);Q=[(x,y,zz-.12) for x,y,zz in P];q(Q[::-1] if s>0 else Q,[bol('beyaz',.5,.5)]*4)
        for y in(y0-e,y1+e): P=[(m+s*(W+e),y,z-eg*e-.18),(m,y,z+h-.18),(m,y,z+h+.02),(m+s*(W+e),y,z-eg*e+.02)];q(P if (s<0)==(y<y0) else P[::-1],[bol('beyaz',.5,.5)]*4)
        ku((m+s*(W+e),(y0+y1)/2,z-eg*e-.07),(.05,L,.20),'beyaz')
def kalkan(ad,x0,x1,y,z,h,on_=1): u=lambda a,b:bol(ad,(a-x0)/10,1-(b-z)/5.2);P=[(x0,y,z),(x1,y,z),((x0+x1)/2,y,z+h)];q(P if on_ else P[::-1],[u(p[0],p[2]) for p in(P if on_ else P[::-1])])
# ================ KİLİSE
x0,x1,D,H,R=-4.2,4.2,16.,4.4,4.0
ku((0,D/2,.22),(8.7,D+.3,.44),'beton');kutu('tahta',x0,x1,0,D,.40,H);kalkan('tahta',x0,x1,0,H,R);kalkan('tahta',x0,x1,D,H,R,0);besik('kiremit',x0,x1,0,D,H,R)
for x in(x0,x1):
    for y in(0,D): ku((x,y,(.4+H)/2),(.20,.20,H-.4),'beyaz')
    for i in range(5): y=2.1+i*2.95;yan('vitray',x+(.03 if x>0 else -.03),y-.55,y+.55,1.25,4.0,x<0);ku((x+(.06 if x>0 else -.06),y,1.20),(.14,1.3,.08),'beyaz')
tx,ty=1.55,2.5                                                                       # çan kulesi: girişin önünde
kutu('tahta',-tx,tx,-ty,0,.40,7.6,arka=0);ku((0,-ty/2,.22),(2*tx+.4,ty+.3,.44),'beton');ku((0,-ty/2,7.68),(2*tx+.5,2*tx+.5,.20),'beyaz')
bx_=1.25;c_=-ty/2;ku((0,c_,7.95),(2*bx_+.3,2*bx_+.3,.40),'beyaz')
for sx in(-1,1):
    for sy in(-1,1): ku((sx*(bx_-.1),c_+sy*(bx_-.1),9.1),(.26,.26,2.0),'beyaz')
for ax in range(4):                                                                 # panjurlu çan odası
    s=1 if ax%2 else -1
    if ax<2: P=[(s*-bx_*.85 if s>0 else -bx_*.85,0,0)]; on('panjur',-.95,.95,8.2,10.0,c_-bx_+.06) if s<0 else q([(.95,c_+bx_-.06,8.2),(-.95,c_+bx_-.06,8.2),(-.95,c_+bx_-.06,10.),(.95,c_+bx_-.06,10.)],[bol('panjur',*u) for u in((0,1),(1,1),(1,0),(0,0))])
    else: yan('panjur',s*(bx_-.06),c_-.95,c_+.95,8.2,10.,s<0)
ku((0,c_,10.16),(2*bx_+.5,2*bx_+.5,.20),'beyaz');w=1.36;T=(0,c_,15.6)
for a in range(4): f=lambda k:(w*(1,1,-1,-1)[k%4]*1.,c_+w*(-1,1,1,-1)[k%4],10.26);q([f(a),f(a+1),T],[bol('kiremit',*u) for u in((0,1),(.5,1),(.25,0))])
bo((0,c_,15.4),(0,c_,17.2),.035,'altin',6);bo((-.42,c_,16.65),(.42,c_,16.65),.035,'altin',6)
on('kkapi',-1.0,1.0,.44,3.24,-ty-.03);q([(-1.05,-ty-.035,3.26),(1.05,-ty-.035,3.26),(0,-ty-.035,4.5)],[bol('vitray',.1,.62),bol('vitray',.9,.62),bol('vitray',.5,.4)]);on('vitray',-.42,.42,5.2,7.1,-ty-.03)
for s in(-1,1): ku((s*1.12,-ty-.05,1.86),(.16,.10,2.86),'beyaz');ku((s*1.35,-ty-.16,2.5),(.14,.18,.30),'ampul');bo((s*1.45,-ty-1.55,.0),(s*1.45,-ty-1.55,.95),.03,'koyu',6);bo((s*1.45,-ty-1.55,.93),(s*1.45,-ty-.1,1.35),.028,'koyu',6)
for i in range(3): ku((0,-ty-.30-.38*(2-i),.075+.145*i),(2.9,.42+.0,.15+.0),'beton');ku((0,-ty-.1-.19*(2-i),.075+.145*i),(2.9,.38*(3-i),.145),'beton')
for s in(-1,1): on('vitray',s*2.9-.5,s*2.9+.5,1.35,3.9,-.03)
print('Kilise',say());yaz_('SM_KB_Kilise')
# ================ İLKOKUL: tek katlı, uzun sınıf kanadı, saçaklı yürüyüş yolu
x0,x1,D,H=-18.,18.,9.5,3.35
ku((0,D/2-1.2,.07),(37.5,D+3.4,.14),'beton');kutu('tugla',x0,x1,0,D,.12,H);cati(x0-.7,x1+.7,D+.7,H,'beyaz',.30)
for i in range(11):
    x=-16.35+i*3.27
    if i==5: continue
    on('sinif%d'%(i%3),x-1.42,x+1.42,1.05,2.75,-.03);ku((x,-.07,1.0),(2.95,.16,.09),'beton')
    q([(x+1.42,D+.03,1.05),(x-1.42,D+.03,1.05),(x-1.42,D+.03,2.75),(x+1.42,D+.03,2.75)],[bol('sinif%d'%((i+1)%3),*u) for u in((0,1),(1,1),(1,0),(0,0))])
on('okapi',-1.0,1.0,.14,2.80,-.03);ku((0,-1.6,3.42),(38.,2.9,.16),'beyaz');ku((0,-3.03,3.42),(38.,.06,.26),'yesil')
for i in range(12): x=-17.6+i*3.2;bo((x,-2.8,.12),(x,-2.8,3.36),.05,'beyaz',7)
on('okulad',-4.6,4.6,3.62,4.54,-2.99);q([(4.6,-2.95,3.62),(-4.6,-2.95,3.62),(-4.6,-2.95,4.54),(4.6,-2.95,4.54)],[bol('yesil',.5,.5)]*4)
for x in(-10,0,10): ku((x,-1.5,3.30),(.5,.5,.06),'ampul')
for x in(-6.55+3.27*0,): on('okulpano',1.15,2.15,1.2,2.3,-.035)
yan('resim',x1+.03,1.,8.5,.7,2.7,False);[ku((x,1.5,H+.6),(1.1,1.3,.7),'celik') for x in(-9,7)]
for i in range(9): x=-14.+i*.42;boru([(x,-3.9,.10),(x,-3.9,.62),(x,-4.25,.62),(x,-4.25,.10)],.018,'celik',5)      # bisiklet demiri
bo((-14.1,-4.08,.10),(-10.5,-4.08,.10),.03,'celik',6)
print('Okul',say());yaz_('SM_KB_Okul')
# ================ SAĞLIK OCAĞI
x0,x1,D,H=-7.,7.,9.,3.1
ku((0,D/2-.6,.07),(15.,D+1.9,.14),'beton');kutu('kirec',x0,x1,0,D,.12,H,5.);cati(x0-.8,x1+.8,D+.6,H,'beyaz',.28)
on('cpkapi',-1.0,1.0,.14,2.54,-.03);on('camtugla',1.35,3.35,.5,2.7,-.03);[(on('klpen',a,a+2.2,1.15,2.45,-.03),ku((a+1.1,-.06,1.10),(2.35,.14,.07),'beton')) for a in(-6.2,-3.6,4.1)]
ku((0,-1.1,2.86),(4.6,2.3,.14),'beyaz');[bo((x,-2.1,.12),(x,-2.1,2.8),.05,'celik',7) for x in(-2.1,2.1)];ku((0,-1.2,2.77),(.5,.5,.05),'ampul')
on('klinikad',-6.4,-1.4,3.52,4.16,-.04);q([(-1.4,.0,3.52),(-6.4,.0,3.52),(-6.4,.0,4.16),(-1.4,.0,4.16)],[bol('beyaz',.5,.5)]*4);ku((4.6,-.10,3.95),(1.5,.16,1.5),'beyaz');on('hac',3.9,5.3,3.25,4.65,-.19)
ku((9.6,3.2,2.75),(4.8,6.6,.16),'beyaz');[bo((11.7,y,0),(11.7,y,2.7),.06,'beyaz',7) for y in(.4,6.)];on('acil',8.2,10.9,2.84,3.42,-.13);yan('cpkapi',x1+.03,2.4,4.4,.14,2.54,False)      # ambulans sundurması
ku((-4.7,-.75,.34),(4.6,.8,.44),'beton');ku((-4.7,-.75,.565),(4.3,.6,.03),'toprak')
print('Klinik',say());yaz_('SM_KB_Klinik')
# ================ İTFAİYE
x0,x1,D,H=-7.5,7.5,13.,4.9
ku((0,D/2,.05),(15.2,D+.2,.10),'beton');kutu('tugla',x0,x1,0,D,.08,H);cati(x0,x1,D,H,'beton',.55)
for x in(-4.3,.35): on('gkapi',x-1.95,x+1.95,.10,3.80,-.03);ku((x,-.08,3.92),(4.3,.16,.24),'beton');[ku((x+s*2.03,-.05,1.95),(.16,.12,3.7),'beyaz') for s in(-1,1)];ku((x,-.35,4.32),(.35,.5,.18),'koyu');ku((x,-.55,4.24),(.24,.24,.04),'ampul')
on('cpkapi',4.0,5.4,.10,2.35,-.03);on('klpen',5.7,7.1,1.1,2.3,-.03);on('itfaiyead',-6.6,2.6,4.62,5.40,-.06);on('no1',4.4,5.4,4.0,4.8,-.04)
kutu('tugla',3.6,6.8,8.8,12.,H,10.8);ku((5.2,10.4,10.95),(3.6,3.6,.30),'beton');[on('panjur',4.6,5.8,9.0,10.4,8.77)];yan('panjur',6.83,9.8,11.,9.0,10.4,False);yan('panjur',3.57,9.8,11.,9.0,10.4,True)      # hortum kurutma kulesi
bo((5.2,10.4,11.1),(5.2,10.4,12.4),.05,'celik',6);kr=[(5.2+.42*math.cos(a),10.4+.42*math.sin(a),12.5) for a in np.linspace(0,2*math.pi,13)];boru(kr,.10,'sari',6)      # siren
ku((6.4,-.12,1.0+2.05),(.24,.2,.34),'kirmizi');on('yangin',7.9,9.9,.9,1.85,-1.0) if 0 else 0
print('Itfaiye',say());yaz_('SM_KB_Itfaiye')
# ================ YER VE BAHÇE, kasabanın ekseninde. Yapıların yeri A9ExpeditionTown.cpp ile aynı: Kilise (172, 17,5), Okul (208, 19), Klinik (146, -16, dönük), Itfaiye (174, -14, dönük)
def yer(ad,x0,x1,y0,y1,z=.012,b=6.,c=3.): dose(ad,(x0,y0,z),(1,0,0),(0,1,0),x1-x0,y1-y0,b,c)
yer('beton',171.0,173.0,4.6,13.6,.020,5.2,2.6);yer('cakil',176.8,184.6,4.6,27.,.012)                                      # kilise yolu ve çakıl park
yer('beton',206.8,209.2,4.6,16.2,.020,5.2,2.6);yer('asfalt',191.,204.,4.6,12.,.014);yer('beton',190.,226.,14.4,16.4,.018,5.2,2.6)      # okul: otobüs cebi, kaldırım
yer('beton',145.,147.,-14.6,-4.6,.020,5.2,2.6);yer('asfalt',132.4,139.,-23.,-4.6,.014);yer('asfalt',149.,157.,-13.,-4.6,.013)          # sağlık ocağı: ambulans yolu, park
yer('beton',164.6,181.4,-14.,-4.6,.020,5.2,2.6)
# kilise levhası, çitler
def levha(ad,x,y,w,h,z0,yon=-1):                                                     # iki ayaklı levha; yon -1: yüzü -Y'ye
    for s in(-1,1): ku((x+s*(w/2+.05),y,(z0+h)/2+.05),(.10,.10,z0+h+.1),'beyaz')
    for k in(-1,1): P=[(x-w/2,y+k*.03,z0),(x+w/2,y+k*.03,z0),(x+w/2,y+k*.03,z0+h),(x-w/2,y+k*.03,z0+h)];u=[bol(ad,*t) for t in((0,1),(1,1),(1,0),(0,0))];q(P if k<0 else [P[1],P[0],P[3],P[2]],u)
levha('kilise',167.6,7.4,2.1,1.5,.7);levha('yangin',184.2,-7.2,2.1,1.0,.8)
bo((186.6,8.6,0),(186.6,8.6,9.2),.055,'celik',8);ku((186.6,8.6,9.28),(.16,.16,.16),'altin');n=7                    # okulun bayrağı: okulun yazılı flaması
for i in range(n):
    a,b=i/n,(i+1)/n;dy=lambda t:.10*math.sin(t*6.)*t;P=[(186.66+1.9*a,8.6+dy(a),8.05+.30*a),(186.66+1.9*b,8.6+dy(b),8.05+.30*b),(186.66+1.9*b,8.6+dy(b),9.05-.42*b),(186.66+1.9*a,8.6+dy(a),9.05-.42*a)];q(P,[bol('okulad',a,1),bol('okulad',b,1),bol('okulad',b,0),bol('okulad',a,0)])
# okul bahçesi x 229..247, y 8..30: kum havuzu, roket tırmanma demiri, salıncak, kaydırak, telli çit
yer('kum',230.5,246.,9.,28.,.010)
cx,cy=238.,14.2;Rk=lambda z:1.15 if z<3.2 else 1.15*math.sqrt(max(0,1-((z-3.2)/2.3)**2))                              # roket: halkalar ve dikmeler, içine girilir
for z in(.25,.95,1.65,2.35,3.05,3.8,4.55,5.1): r_=Rk(z);boru([(cx+r_*math.cos(a),cy+r_*math.sin(a),z) for a in np.linspace(0,2*math.pi,17)],.024,'kirmizi' if z in(3.05,5.1) else 'celik',5)
for k in range(8): a=k*math.pi/4;boru([(cx+Rk(z)*math.cos(a),cy+Rk(z)*math.sin(a),z) for z in(0,.8,1.6,2.4,3.2,3.8,4.4,4.9,5.3,5.49)],.026,'mavi' if k%2 else 'celik',5)
for k in range(3): a=k*2.094+.4;f=lambda r,z:(cx+r*math.cos(a),cy+r*math.sin(a),z);boru([f(1.15,2.0),f(1.95,.75),f(2.0,0)],.026,'kirmizi',5);boru([f(1.15,.95),f(1.93,.78)],.022,'kirmizi',5);cift([f(1.17,1.0),f(1.90,.80),f(1.17,1.95)],[bol('kirmizi',.5,.5)]*3)
ku((cx,cy,1.62),(1.5,1.5,.05),'ahsap');bo((cx,cy,5.4),(cx,cy,6.1),.02,'celik',5)
sx,sy=234.,23.                                                                       # salıncak: biri yan dönmüş
for x in(sx-2.4,sx+2.4): bo((x,sy-1.0,0),(x,sy,2.6),.035,'yesil',6);bo((x,sy+1.0,0),(x,sy,2.6),.035,'yesil',6)
bo((sx-2.4,sy,2.6),(sx+2.4,sy,2.6),.035,'yesil',6)
for i,(o,e) in enumerate(((-1.5,.0),(0.,.35),(1.5,-.1))):
    for d_ in(-.22,.22): bo((sx+o+d_,sy,2.58),(sx+o+d_,sy+e,.55+.05*abs(e)),.007,'krom',3)
    ku((sx+o,sy+e,.53+.05*abs(e)),(.50,.20,.035),'lastik')
kx,ky=242.6,22.4;P=[(kx,ky-2.0,2.1),(kx,ky-1.2,1.55),(kx,ky+.4,.55),(kx,ky+1.1,.32),(kx,ky+1.6,.30)]                       # kaydırak
for a,b in zip(P[:-1],P[1:]):
    q([(a[0]-.24,a[1],a[2]),(a[0]+.24,a[1],a[2]),(b[0]+.24,b[1],b[2]),(b[0]-.24,b[1],b[2])][::-1],[bol('krom',.5,.5)]*4)
    for s in(-1,1): cift([(a[0]+s*.25,a[1],a[2]-.03),(b[0]+s*.25,b[1],b[2]-.03),(b[0]+s*.25,b[1],b[2]+.12),(a[0]+s*.25,a[1],a[2]+.12)],[bol('kirmizi',.5,.5)]*4)
for s in(-1,1): bo((kx+s*.26,ky-2.9,0),(kx+s*.26,ky-2.0,2.12),.022,'mavi',5);bo((kx+s*.26,ky-1.9,0),(kx+s*.26,ky-2.0,2.1),.022,'mavi',5);boru([(kx+s*.26,ky-2.35,1.4),(kx+s*.26,ky-2.1,2.75),(kx+s*.26,ky-1.5,1.85)],.018,'mavi',5)
for i in range(6): t=(i+.6)/6.4;bo((kx-.26,ky-2.9+.9*t,2.1*t),(kx+.26,ky-2.9+.9*t,2.1*t),.016,'mavi',4)
def cit(a,b,h=1.15):                                                                 # alçak boru çit, dikmeler ve iki sıra
    a,b=np.array(a,float),np.array(b,float);L=np.linalg.norm(b-a);n=max(1,round(L/2.6))
    for i in range(n+1): p=a+(b-a)*i/n;bo((*p,0),(*p,h),.028,'celik',6)
    for z in(h,h*.52,.12): bo((*a,z),(*b,z),.018,'celik',5)
cit((229.5,8.),(236.4,8.));cit((239.6,8.),(247.,8.));cit((247.,8.),(247.,30.));cit((247.,30.),(229.5,30.));cit((229.5,30.),(229.5,8.))
for x,y in((232.2,9.2),(244.6,9.2)): ku((x,y,.44),(1.7,.36,.05),'ahsap');[ku((x+s*.6,y,.21),(.08,.30,.42),'beton') for s in(-1,1)]
ku((241.2,18.6,.05),(.20,.20,.0901),'turuncu');tp=[(236.2,18.9,.11)];ku(tp[0],(.17,.17,.17),'kirmizi')                    # unutulmuş oyuncaklar
print('KamuYer',say());yaz_('SM_KB_KamuYer')
