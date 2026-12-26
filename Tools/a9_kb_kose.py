# PORT HALCYON, parkın karşısındaki köşe: kafe ve eczane, çizgili tenteli tuğla bina, sinema, tuğla kaldırım, kobra lambalar, park sayaçları, sokak grubunun köşesi. Cepheler sahibin resimlerinden düzleştirildi (Paketler_2612/kose72).
# -> Paket/Kasaba/SM_KB_{Kafe,Tugla,Sinema,Kose}.fbx + T_KB_Kose.png.   python3 Tools/a9_kb_kose.py [bak]     Bina ekseni a9_kb_bina.py ile aynı: ön yüz -Y'ye bakar, y=0; SM_KB_Kose kasabanın ekseninde.
import bpy,math,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();s0=open('/home/claude/aether9/Tools/a9_oy_orman.py',encoding='utf-8').read();exec(s0[:s0.index("KD='/home")])
R_='/home/claude/aether9/Kaynak_Varliklar/';K=R_+'Paket/Kasaba/';P7=R_+'Paketler_2612/kose72/asil/4k/';rg=np.random.default_rng(1969);NX,NY=4096,2048;A=np.zeros((NY,NX,4),'uint8');A[:]=(90,96,100,200);Y={};k=3840/1344.
im=lambda n:cv2.imread(P7+n+'_4k.png').astype('f');I1,I2,I3,I4,I5=im('01_1972_corner_pbr_ground_2x2'),im('02_1972_corner_wall_brick_2x2'),im('03_1972_corner_architecture_kit'),im('04_1972_corner_sidewalk_street_kit'),im('05_1972_corner_signs_neon_lighting')
def kp(ad,t,x,y,a=215): h,w=t.shape[:2];A[y:y+h,x:x+w,:3]=np.clip(t,0,255);A[y:y+h,x:x+w,3]=a;Y[ad]=(x,y,w,h)
def dz(I,P,w,h): return cv2.warpPerspective(I,cv2.getPerspectiveTransform(np.float32(P)*k,np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_AREA if 0 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
R=lambda t,w,h:cv2.resize(t,(w,h),interpolation=cv2.INTER_AREA)
def camla(ad,P,a=44):                                                              # vitrin: akşam içeriden yanar (alfa 44)
    x,y,w,h=Y[ad]
    for (a0,b0,a1,b1) in P: A[y+int(b0*h):y+int(b1*h),x+int(a0*w):x+int(a1*w),3]=a
kon=dz(I3,[(371,67),(671,104),(671,374),(371,392)],1000,640);kp('kafe_on',kon,0,0)
kp('kafe_yan',dz(I3,[(58,151),(371,67),(371,392),(58,357)],1200,610),1004,0)
kp('tugla_ust',dz(I3,[(744,72),(1278,138),(1278,374),(744,377)],1100,560),0,644)
kp('dukkan',dz(I3,[(362,570),(626,570),(626,697),(362,716)],760,330),1104,644)
sn=dz(I3,[(818,560),(1170,560),(1170,686),(818,714)],1000,430);m=((sn.min(2)>168)&(sn.max(2)-sn.min(2)<22)).astype('f');m[:330]=0;m=cv2.dilate(m,np.ones((7,7)))[...,None];sn=sn*(1-m)+np.float32((62,74,86))*(1+.10*rg.normal(0,1,(430,1000,1)))*m;kp('sinema',sn,1868,644)
kp('tug',R(I2[20:1060,20:1890],760,424),0,1208);kp('tente',R(I2[20:1060,2010:3800],520,300),764,1208);kp('bordo',R(I2[1160:1600,2010:3800],520,170),764,1512);kp('siva',R(I1[1110:2140,1960:3820],700,390),1288,1208)
kp('kaldirim',R(I1[14:1060,14:1900],1000,554),1992,1208);kp('bordur',R(I1[1660:1900,14:1900],900,116),1992,1766);kp('tas',R(I3[int(385*k):int(410*k),int(420*k):int(420*k)+10],10,10),0,1640)
kp('cafe_neon',dz(I5,[(178,80),(507,94),(507,250),(178,250)],520,260),0,1690,30);kp('drugs',dz(I5,[(676,119),(1190,82),(1198,212),(678,234)],760,170),524,1690,34)
# sinema tabelası: harfler bizim
F_='/home/claude/aether9/Content/Slate/Fonts/BarlowCondensed-Medium.ttf';t=dz(I5,[(703,532),(968,504),(970,617),(704,640)],600,250);b=cv2.GaussianBlur(t,(0,0),30);t=np.full((250,600,3),(196,226,238),'f')*(1+.03*cv2.GaussianBlur(rg.normal(0,1,(250,600)).astype('f'),(0,0),5)[...,None]*4);[cv2.line(t,(0,y),(600,y),(150,166,176),2) for y in(8,86,164,242)]
def yaz(t,L):
    L_=Image.fromarray(np.clip(t,0,255).astype('uint8')[:,:,::-1]);d=ImageDraw.Draw(L_);[d.text((300,y),s,font=ImageFont.truetype(F_,72),fill=(38,30,28),anchor='mm') for s,y in L];return np.asarray(L_)[:,:,::-1].astype('f')
kp('afis',yaz(t,(('FIRST WATER',47),('SHOWS 7 AND 9',125),('BALCONY 40c',203))),1288,1602,34)
kp('afis2',yaz(t,(('NOW IN COLOR',47),('FIRST WATER',125),('AIR COOLED',203))),1288,1602+0,34) if 0 else None
kp('tepe',dz(I3,[(1046,412),(1182,412),(1182,474),(1046,474)],420,200),2996,1208,120)
def duz(ad,c,i,a=190,s=.05):
    t=np.float32(c[::-1])*(1+s*cv2.GaussianBlur(rg.normal(0,1,(110,110)).astype('f'),(0,0),7)[...,None]*8);x,y=2900+(i%8)*114,1412+(i//8)*114;A[y:y+110,x:x+110,:3]=t.clip(0,255);A[y:y+110,x:x+110,3]=a;Y[ad]=(x,y,110,110)
for i,z in enumerate((('celik',(150,154,154),120),('koyu',(40,42,44),150),('siyah',(26,26,27),170),('ampul',(255,206,128),25),('sodyum',(255,178,92),25),('beton',(150,146,136),220),('zift',(66,66,66),230),('bej',(196,176,142),200),('ahsap',(126,92,58),210),('kadife',(110,22,34),235),('duy',(40,34,28),170),('pirinc',(150,120,62),110),('kirem',(212,200,170),180),('krom',(188,192,192),60),('kutu',(44,40,38),200),('kagit',(226,216,192),230))): duz(z[0],z[1],i,z[2])
camla('kafe_on',((.045,.50,.355,.83),(.56,.50,.68,.92),(.72,.50,.965,.83),(.38,.52,.55,.95)));camla('kafe_yan',((.03,.50,.24,.84),));camla('dukkan',((.02,.10,.98,.78),));camla('tugla_ust',())
cv2.imwrite(K+'T_KB_Kose.png',A)
MT=['KB_Kose'];kod=s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("m='DV_Esya'","m=None").replace("U.append(uv);M.append(m)","U.append(uv);M.append(m or MT[0])");exec(kod);exec(s0[s0.index("def yaz_(ad,u1=None):"):s0.index("L=24.\n")]);_a=open('/home/claude/aether9/Tools/a9_sl_alet.py',encoding='utf-8').read();exec(_a[_a.index("def tor("):_a.index("def ",_a.index("def tor(")+9)])
def bol(ad,a,b,g=1.5): x,y,w,h=Y[ad];return((x+g+min(max(a,0),1)*(w-2*g))/NX,(y+g+min(max(b,0),1)*(h-2*g))/NY)
def on(ad,x0,x1,z0,z1,y=0.,a0=0.,a1=1.,b0=0.,b1=1.): q([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],[bol(ad,a0,b1),bol(ad,a1,b1),bol(ad,a1,b0),bol(ad,a0,b0)])
def yan(ad,x,y0,y1,z0,z1,sol,a0=0.,a1=1.,b0=0.,b1=1.):                               # sol: -X'e bakan yüz; resmin sağı öndedir
    P=[(x,y1,z0),(x,y0,z0),(x,y0,z1),(x,y1,z1)];u=[bol(ad,a0,b1),bol(ad,a1,b1),bol(ad,a1,b0),bol(ad,a0,b0)];q(P if sol else P[::-1],u if sol else u[::-1])
def dose(ad,P0,ux,uz,L,H,bx,bz):                                                    # büyük yüzeye karo karo döşe: ux, uz birim yönler
    P0,ux,uz=[np.array(v,float) for v in(P0,ux,uz)];nx,nz=math.ceil(L/bx-1e-6),math.ceil(H/bz-1e-6)
    for i in range(nx):
        for j in range(nz):
            a,b=i*bx,min((i+1)*bx,L);c,d=j*bz,min((j+1)*bz,H);f=lambda s,t:tuple(P0+ux*s+uz*t);ua,ub,va,vb=0,(b-a)/bx,1,1-(d-c)/bz;q([f(a,c),f(b,c),f(b,d),f(a,d)],[bol(ad,ua,va),bol(ad,ub,va),bol(ad,ub,vb),bol(ad,ua,vb)])
def cati(x0,x1,d,z,ad='beton',h=.35): dose('zift',(x0,0,z),(1,0,0),(0,1,0),x1-x0,d,x1-x0,d);[ku(c,s,ad) for c,s in((((x0+x1)/2,.12,z+h/2),(x1-x0+.10,.28,h+.12)),(((x0+x1)/2,d-.12,z+h/2),(x1-x0+.10,.28,h+.12)),((x0+.12,d/2,z+h/2),(.28,d,h+.12)),((x1-.12,d/2,z+h/2),(.28,d,h+.12)))]
def tente(x0,x1,z,cik,dus,ad='tente',bx=1.9):                                        # eğik kumaş, dalgalı etek
    n=max(1,round((x1-x0)/bx))
    for i in range(n):
        a,b=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n;q([(a,-cik,z-dus),(b,-cik,z-dus),(b,-.02,z),(a,-.02,z)],[bol(ad,0,1),bol(ad,1,1),bol(ad,1,0),bol(ad,0,0)])
        for j in range(8): u,v=a+(b-a)*j/8,a+(b-a)*(j+1)/8;m=(u+v)/2;q([(m,-cik-.01,z-dus-.27),(v,-cik,z-dus-.20),(v,-cik,z-dus),(u,-cik,z-dus),(u,-cik,z-dus-.20)],[bol(ad,(j+.5)/8,.32),bol(ad,(j+1)/8,.24),bol(ad,(j+1)/8,0),bol(ad,j/8,0),bol(ad,j/8,.24)])
    for x,s in((x0,1),(x1,-1)): P=[(x,-.02,z-dus),(x,-cik,z-dus),(x,-.02,z)];q(P if s<0 else P[::-1],[bol(ad,.0,.9),bol(ad,.12,.9),bol(ad,.0,.1)])
    for x in(x0+.05,x1-.05): boru([(x,-.02,z-dus-.02),(x,-cik,z-dus-.02)],.012,'koyu',5)
say=lambda:sum(len(f)-2 for f in F)
# ================ KAFE VE ECZANE: 9,6 x 12 m, 6,1 m
W,D,H=4.8,12.,6.1;on('kafe_on',-W,W,0,H);yan('kafe_yan',-W,0,D,0,H,True);dose('siva',(W,0,0),(0,1,0),(0,0,1),D,H,6.,3.4);dose('tug',(W,D,0),(-1,0,0),(0,0,1),2*W,H,3.2,1.8);cati(-W,W,D,H-.10,'bordo',.14)
ku((0,-.07,4.02),(2*W+.2,.18,.52),'bordo');ku((-W-.05,1.3,4.02),(.14,2.7,.52),'bordo');ku((0,-.16,3.70),(2*W+.3,.36,.07),'celik');ku((-W-.12,1.3,3.70),(.28,2.8,.07),'celik')      # bordo kuşak ve saçak
for x in(-W+.10,-W+1.15,-.28,1.32,W-.10): ku((x,-.035,2.12),(.09,.10,3.05),'celik')
for a,b in((-W,-1.15),(2.2,W)): ku(((a+b)/2,-.05,.30),(b-a,.14,.60),'bordo');ku(((a+b)/2,-.06,.635),(b-a,.20,.05),'celik')
on('cafe_neon',-3.95,-2.55,2.10,2.80,-.075);on('cafe_neon',2.55,3.6,2.35,2.88,-.075,.0,1.,.0,1.)
ku((-W-.13,9.7,3.86),(.20,3.3,.72),'celik');yan('drugs',-W-.235,8.1,11.3,3.53,4.19,True);n=len(V);tente(-1.7,1.7,3.42,.85,.42,'tente',1.7);V[n:]=[(-W+p[1],9.7-p[0],p[2]) for p in V[n:]]
print('kafe',say());yaz_('SM_KB_Kafe')
# ================ TUĞLA BİNA: 11 x 12 m, altı dükkân 4,0 m, üstü tuğla kat 5,3 m
W,D,H0,H=5.5,12.,3.9,9.2
on('dukkan',-W+.35,0,.12,3.0);on('dukkan',0,W-.35,.12,3.0);ku((0,.02,3.42),(2*W,.22,.96),'bej');ku((0,-.10,3.92),(2*W+.2,.36,.14),'bej');ku((0,-.02,.07),(2*W,.16,.14),'beton')
for x in(-W+.18,0,W-.18): dose('tug',(x-.20,-.10,.0),(1,0,0),(0,0,1),.40,3.0,3.2,1.8);[q(P,[bol('tug',*t) for t in((0,1),(.03,1),(.03,0),(0,0))]) for P in([(x-.20,0,0),(x-.20,-.10,0),(x-.20,-.10,3.0),(x-.20,0,3.0)],[(x+.20,-.10,0),(x+.20,0,0),(x+.20,0,3.0),(x+.20,-.10,3.0)])]
on('tugla_ust',-W,W,H0,H);tente(-W+.45,-.25,3.62,1.35,.95);tente(.25,W-.45,3.62,1.35,.95)
for s in(-1,1): dose('tug',(s*W,D if s<0 else 0,0),(0,-1 if s<0 else 1,0),(0,0,1),D,H,3.2,1.8)
dose('tug',(W,D,0),(-1,0,0),(0,0,1),2*W,H,3.2,1.8);cati(-W,W,D,H-.35,'bej',.36);ku((0,-.20,8.42),(2*W+.4,.46,.16),'bej');ku((0,-.10,7.80),(2*W+.2,.22,.10),'bej')
for i in range(15): ku((-W+.4+i*(2*W-.8)/14,-.16,8.18),(.16,.30,.32),'bej')
for x in(-W+.1,0,W-.1): ku((x,-.18,8.62),(.36,.50,.60),'bej')
for i in range(6): x=-W+1.32+i*1.71-(.0 if i<3 else -.02);ku((x,-.06,4.78),(1.06,.18,.11),'bej')
print('tugla',say());yaz_('SM_KB_Tugla')
# ================ SİNEMA (HALCYON): 9 x 16 m
W,D,H=4.6,16.,7.4;on('sinema',-W,W,0,3.55);dose('siva',(-W,0,3.55),(1,0,0),(0,0,1),2*W,H-3.55,4.6,2.4)
for s in(-1,1): dose('tug',(s*W,D if s<0 else 0,0),(0,-1 if s<0 else 1,0),(0,0,1),D,H,3.2,1.8)
dose('tug',(W,D,0),(-1,0,0),(0,0,1),2*W,H,3.2,1.8);cati(-W,W,D,H-.1,'bej',.3)
z0,z1=3.55,5.05;PL=[(-4.2,-.05),(-3.1,-1.95),(3.1,-1.95),(4.2,-.05)]                 # yamuk saçak tabela
for (a,b),(c,d),ad in((PL[0],PL[1],None),(PL[1],PL[2],1),(PL[2],PL[3],None)):
    p=lambda t,z,o=0.:(a+(c-a)*t,b+(d-b)*t-o*.0,z)
    if ad:
        for u in(0,1): q([p(u/2+.012,z0+.24),p(u/2+.488,z0+.24),p(u/2+.488,z1-.24),p(u/2+.012,z1-.24)],[bol('afis',*t) for t in D4_] if 0 else [bol('afis',0,1),bol('afis',1,1),bol('afis',1,0),bol('afis',0,0)])
    else: q([p(.03,z0+.24),p(.97,z0+.24),p(.97,z1-.24),p(.03,z1-.24)],[bol('afis',0,1),bol('afis',1,1),bol('afis',1,0),bol('afis',0,0)])
    for zz in(z0,z1-.24): q([p(0,zz),p(1,zz),p(1,zz+.24),p(0,zz+.24)],[bol('kutu',*t) for t in((0,1),(1,1),(1,0),(0,0))])
    L=math.hypot(c-a,d-b);nx,ny=(d-b)/L,-(c-a)/L
    for zz in(z0+.12,z1-.12):
        for i in range(int(L/.21)): t=(i+.5)/int(L/.21);tor((a+(c-a)*t-nx*0,b+(d-b)*t,zz),(-(-(d-b))/L*1. if 0 else (d-b)/L*-1.*-1.,-(c-a)/L,0),[(-.01,.045),(.035,.052),(.06,.036),(.075,.0)],'ampul',6)
q([(PL[0][0],PL[0][1],z0),(PL[3][0],PL[3][1],z0),(PL[2][0],PL[2][1],z0),(PL[1][0],PL[1][1],z0)],[bol('kirem',*t) for t in((0,0),(1,0),(1,1),(0,1))]);q([(PL[0][0],PL[0][1],z1),(PL[1][0],PL[1][1],z1),(PL[2][0],PL[2][1],z1),(PL[3][0],PL[3][1],z1)],[bol('zift',*t) for t in((0,0),(1,0),(1,1),(0,1))])
for i in range(9):
    for j in range(5): x=-2.9+i*.725;y=-.25-j*.36;tor((x,y,z0),(0,0,-1),[(0,.05),(.03,.055),(.055,.035),(.065,0)],'ampul',6)
TP=((0,1),(.97,1),(.97,.75),(.94,.60),(.80,.50),(.645,.48),(.62,.25),(.555,.09),(.5,.03),(.445,.09),(.385,.25),(.36,.48),(.2,.48),(.06,.54),(0,.72));q([(-1.7+3.4*a,-1.90,z1+1.55*(1-b)) for a,b in TP],[bol('tepe',a,b) for a,b in TP]);q([(-1.7+3.4*a,-1.86,z1+1.55*(1-b)) for a,b in TP][::-1],[bol('kutu',a,b) for a,b in TP][::-1]);ku((0,-1.84,z1+.10),(3.3,.08,.20),'kutu')
print('sinema',say());yaz_('SM_KB_Sinema')
# ================ KALDIRIM VE EŞYA (kasabanın ekseni, sağ taraf: y < 0)
def yer(f_,x,y,a,z=.0):
    n=len(V);f_();c,s=math.cos(a),math.sin(a);V[n:]=[(x+p[0]*c-p[1]*s,y+p[0]*s+p[1]*c,p[2]+z) for p in V[n:]]
bx=3.3
for i in range(11):                                                                 # balıksırtı tuğla, bordür
    a,b=89.7+i*bx,89.7+(i+1)*bx;q([(a,-10.5,.128),(b,-10.5,.128),(b,-7.78,.128),(a,-7.78,.128)],[bol('kaldirim',0,1),bol('kaldirim',1,1),bol('kaldirim',1,.0),bol('kaldirim',0,.0)])
    q([(a,-7.78,.129),(b,-7.78,.129),(b,-7.585,.124),(a,-7.585,.124)],[bol('bordur',0,.45),bol('bordur',1,.45),bol('bordur',1,.0),bol('bordur',0,.0)]);q([(b,-7.585,-.02),(a,-7.585,-.02),(a,-7.585,.124),(b,-7.585,.124)],[bol('bordur',1,1),bol('bordur',0,1),bol('bordur',0,.45),bol('bordur',1,.45)])
for i in range(3):                                                                  # kafenin yanındaki küçük meydan
    for j in range(8): a,b=122.05+i*bx*.6,122.05+(i+1)*bx*.6;c=-10.5-j*1.6;q([(a,c-1.6,.126),(b,c-1.6,.126),(b,c,.126),(a,c,.126)],[bol('kaldirim',0,.9),bol('kaldirim',.6,.9),bol('kaldirim',.6,.0),bol('kaldirim',0,.0)])
ku((128.07,-16.9,.05),(.18,12.8,.17),'beton');ku((125.0,-23.4,.05),(6.2,.18,.17),'beton')
def kobra():                                                                        # alüminyum kol, sodyum lamba (yola uzanır: +Y)
    tor((0,0,0),(0,0,1),[(0,.17),(.05,.17),(.07,.105),(3.4,.088),(7.2,.070),(7.25,.05),(7.28,0)],'celik',10);boru([(0,0,6.35),(0,.45,7.05),(0,1.15,7.55),(0,2.05,7.80)],.040,'celik',7);boru([(0,0,5.75),(0,.30,6.55),(0,.85,7.12),(0,1.5,7.50)],.026,'celik',6)
    for (y,z,w,h),(y2,z2,w2,h2) in zip(((2.0,7.80,.05,.05),(2.25,7.84,.14,.09),(2.6,7.86,.19,.11),(2.9,7.83,.16,.08)),((2.25,7.84,.14,.09),(2.6,7.86,.19,.11),(2.9,7.83,.16,.08),(3.0,7.80,.05,.03))):
        for i in range(8): a,b=2*math.pi*i/8,2*math.pi*(i+1)/8;q([(w*math.cos(a),y,z+h*math.sin(a)),(w*math.cos(b),y,z+h*math.sin(b)),(w2*math.cos(b),y2,z2+h2*math.sin(b)),(w2*math.cos(a),y2,z2+h2*math.sin(a))][::-1],[bol('celik',*t) for t in((0,0),(1,0),(1,1),(0,1))])
    tor((0,2.62,7.79),(0,0,-1),[(0,.16),(.06,.15),(.12,.10),(.145,0)],'sodyum',12)
def sayac(): tor((0,0,0),(0,0,1),[(0,.12),(.03,.12),(.05,.035),(1.02,.030),(1.03,.055),(1.10,.075),(1.22,.080),(1.26,.066),(1.32,.088),(1.42,.090),(1.50,.066),(1.54,0)],'koyu',12);ku((0,.082,1.41),(.10,.02,.07),'krom');ku((0,.080,1.18),(.05,.02,.05),'krom')
def masa(): tor((0,0,.72),(0,0,1),[(0,.36),(.005,.38),(.022,.38),(.022,.0)],'koyu',20);[boru([(r*math.cos(a),r*math.sin(a),z) for r,z in((.10,.72),(.07,.45),(.14,.20),(.34,.02))],.011,'siyah',5) for a in(.4,1.97,3.54,5.11)]
def iskemle():
    tor((0,0,.44),(0,0,1),[(0,.18),(.006,.20),(.020,.20),(.02,.0)],'siyah',16);[boru([(x*.9,y*.9,.44),(x*1.3,y*1.3,0)],.009,'siyah',5) for x,y in((.15,.15),(-.15,.15),(.15,-.15),(-.15,-.15))]
    boru([(-.16,.12,.44),(-.19,.17,.66),(-.15,.20,.85),(0,.215,.92),(.15,.20,.85),(.19,.17,.66),(.16,.12,.44)],.010,'siyah',6);[boru([(0,.15,.52),(s1*.08,.17,.66),(s1*.10,.19,.76),(s1*.05,.20,.83),(s1*.01,.20,.76)],.006,'siyah',4) for s1 in(-1,1)]
def sandik(): ku((0,0,.24),(.36,.36,.48),'ahsap');ku((0,0,.485),(.38,.38,.02),'ahsap')
def gitar():                                                                        # açık gitar kutusu: gövde ve arkaya yatan kapak, içi kadife
    PR=[(-.62,.11),(-.45,.12),(-.18,.115),(-.05,.19),(.10,.215),(.22,.175),(.36,.24),(.50,.245),(.60,.17)]
    for z0,z1,ic,eg in((.0,.12,.118,0.),(.0,.07,.066,1.)):
        n=len(V)
        for (a,ra),(b,rb) in zip(PR,PR[1:]):
            for s in(1,-1): P=[(a,s*ra,z0),(b,s*rb,z0),(b,s*rb,z1),(a,s*ra,z1)];q(P if s<0 else P[::-1],[bol('siyah',*t) for t in((0,0),(1,0),(1,1),(0,1))])
            q([(a,-ra+.02,.03),(b,-rb+.02,.03),(b,rb-.02,.03),(a,ra-.02,.03)],[bol('kadife',*t) for t in((0,0),(1,0),(1,1),(0,1))]);q([(a,ra,z0),(b,rb,z0),(b,-rb,z0),(a,-ra,z0)],[bol('siyah',*t) for t in((0,0),(1,0),(1,1),(0,1))])
        if eg: c,s=math.cos(1.95),math.sin(1.95);V[n:]=[(p[0],.25+(p[1]-.25)*c-(p[2]-0)*s*-1.*-1.,.12+(p[1]-.25)*-s*-1.*-1.*1.+p[2]*c*-1.*-1.) for p in V[n:]]
    ku((.30,-.03,.037),(.20,.14,.004),'kagit')
X=lambda *L:[yer(f,x,y,math.radians(a),.128) for f,x,y,a in L]
X((kobra,95.5,-8.15,0),(kobra,123.4,-8.15,0),*[(sayac,x,-8.05,0) for x in(93.,99.4,105.8,112.2,118.6)],(masa,124.2,-13.6,10),(iskemle,124.9,-13.4,-95),(iskemle,123.5,-13.9,100),(masa,125.9,-16.4,40),(iskemle,126.6,-16.2,-95),(iskemle,125.3,-16.8,120),(masa,124.0,-19.2,0),(iskemle,124.7,-19.3,-85),(iskemle,123.3,-19.,85))      # gitar kutusu ve sandık (sandik,124.6,-9.3,12),(gitar,126.2,-9.5,25): çalgıcılar gelince geri konur
SN=[((122.2,-12.0,4.6),(128.0,-12.2,3.9)),((128.0,-12.2,3.9),(122.2,-17.4,4.6)),((122.2,-17.4,4.6),(128.0,-20.8,3.9)),((128.0,-12.2,3.9),(128.0,-20.8,3.9))];[tor((128.,y,0),(0,0,1),[(0,.06),(4.0,.045),(4.01,0)],'koyu',8) for y in(-12.2,-20.8)]
for a,b in SN:
    a,b=np.array(a),np.array(b);n=max(6,int(np.linalg.norm(b-a)/.55));T=[tuple(a+(b-a)*t-np.array((0,0,.55*(1-(2*t-1)**2)))) for t in np.linspace(0,1,n+1)];boru(T,.007,'siyah',4)
    for p in T[1:-1]: tor(p,(0,0,-1),[(0,.013),(.045,.014)],'duy',6);tor((p[0],p[1],p[2]-.045),(0,0,-1),[(0,.013),(.025,.028),(.05,.031),(.072,.018),(.08,0)],'ampul',7)
print('kose',say());yaz_('SM_KB_Kose')
