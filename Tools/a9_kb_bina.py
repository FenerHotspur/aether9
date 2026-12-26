# PORT HALCYON, ana cadde binaları (sahibin şehir paketi, resim 01 ve 09, 26 Aralık 2026) -> Paket/Kasaba/SM_KB_{Motel,Lokanta,Tamir,Benzin,Bakkal,DukA,DukB}.fbx + T_KB_Bina.png.   python3 Tools/a9_kb_bina.py
# Her binanın kendi ekseni, metre: ön yüz -Y'ye (caddeye) bakar ve y=0'dadır, sıfır yerde, ön yüzün ortasında; bina +Y'ye uzar. Yüzeyler sahibin duvar, tahta, sac ve beton resimleri; vitrin içleri sahibin cadde resmi.
import math,numpy as np,cv2
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();s0=open('/home/claude/aether9/Tools/a9_oy_orman.py',encoding='utf-8').read();exec(s0[:s0.index("KD='/home")])
R_='/home/claude/aether9/Kaynak_Varliklar/';K=R_+'Paket/Kasaba/';YZ=R_+'Paket/Yuzey2/';GE=R_+'Paketler_2612/ev/asil/';GS=R_+'Paketler_2612/sehir/asil/';rg=np.random.default_rng(1963);A=np.zeros((2048,2048,4),'uint8');A[:]=(120,128,130,220);Y={}
def don(h,w,s): t=cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s);return ((t-t.mean())/t.std())[...,None]
def kp(ad,t,x,y,a=215): h,w=t.shape[:2];A[y:y+h,x:x+w,:3]=np.clip(t,0,255);A[y:y+h,x:x+w,3]=a;Y[ad]=(x,y,w,h)
R=lambda t,w,h:cv2.resize(t,(w,h),interpolation=cv2.INTER_AREA if w<t.shape[1] else cv2.INTER_CUBIC).astype('f')
def duz(t,s=90,k=.7): t=t.astype('f');b=cv2.GaussianBlur(t,(0,0),s);return t*(1-k)+k*t/np.maximum(b,4)*b.mean((0,1))
def pers(I,P,w,h,o=(0,0),s=1.): return cv2.warpPerspective(I,cv2.getPerspectiveTransform(np.float32(P)/s+np.float32(o),np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_CUBIC).astype('f')
bo_=lambda c,w,h,s=.05:np.float32(c[::-1])[None,None]*(1+s*don(h,w,1.6)+s*.9*don(h,w,14.))
def soy(t,n,c): m=np.clip((don(*t.shape[:2],3.)+.5*don(*t.shape[:2],12.)-n)*2.2,0,.85);return t*(1-m)+np.float32(c[::-1])*m
def kir_(t,k=.35): h,w=t.shape[:2];ak=cv2.GaussianBlur(cv2.resize(rg.normal(0,1,(max(h//90,3),w//5)).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC),(0,0),1.2)[...,None];return t*(1-.42*k*np.clip(ak*.5+.15,0,1)*np.float32((1.12,1.,.86)))
I1=cv2.imread(GS+'01_binalar.jpg');I9=cv2.imread(GS+'09_cadde.jpg')
# --- döşenen yüzeyler
kp('briket',kir_(R(cv2.imread(YZ+'briket_ust0.png'),500,500)*np.float32((.86,.93,.94)),.30),0,0)
sv=R(duz(cv2.imread(YZ+'siva.png')[:,:394]),500,500)*np.float32((1.02,.98,.94))*1.02;kp('siva',kir_(soy(sv,2.3,(150,142,126)),.26),504,0)
bs=kir_(bo_((206,202,190),500,500,.03),.22);mk=np.clip((don(500,500,22.)+.75*don(500,500,5.)-2.05)*5,0,1);kn=np.clip(cv2.GaussianBlur(mk,(0,0),2.2)[...,None]-mk,0,1);kp('sivab',(bs*(1-mk)+R(cv2.imread(YZ+'beton1.png'),500,500)*.92*mk)*(1-.55*kn),1008,0)      # dökülmüş beyaz sıva, altı gri
ta=cv2.imread(GE+'22_tahta.jpg');th=kir_(R(ta,500,500)*np.float32((.80,.85,.88)),.42);kp('tahta',soy(th,1.05,(122,112,98)),1512,0)
sa=R(duz(cv2.imread(GE+'21_sac.jpg'),220,.5),500,500);ps=np.clip((don(500,500,30.)+.4*don(500,500,6.)-.15)*1.1,0,.75);kp('sac',sa*(1-ps)+sa.mean(2,keepdims=True)*np.float32((.62,.82,1.22))*ps,0,504,130)
kp('beton',R(cv2.imread(YZ+'beton2.png'),400,400)*1.02,504,504);sh=np.zeros((400,400,3),'f')
for j in range(10):
    for i in range(9): x0=int(i*50-(j%2)*25);c=np.float32((84,86,92))*rg.uniform(.72,1.22);cv2.rectangle(sh,(x0,j*40),(x0+49,j*40+39),c.tolist(),-1);cv2.line(sh,(x0+49,j*40),(x0+49,j*40+39),(38,38,42),2)
    sh[j*40+36:j*40+40]*=.45
kp('shingle',sh*(1+.13*don(400,400,1.)+.10*don(400,400,20.)),908,504);kp('zift',bo_((66,66,66),300,300,.10),1312,504)
def krem_(w,h): t=kir_(bo_((226,214,184),w,h,.02),.20);t[:,:3]*=.45;t[:,3:6]*=1.1;t[:3]*=.5;t[-4:]*=.55;return t
kp('krem',krem_(300,240),1616,504,120)
yv=np.arange(128);or_=(.62+.55*np.abs(np.sin(yv/128*math.pi*4)))[:,None,None];kp('kanal',bo_((150,152,152),420,128,.03)*or_,1616,748,60);kp('dikyiv',(bo_((224,214,186),128,200,.02)*(.80+.22*np.abs(np.sin(np.arange(128)/128*math.pi*8)))[None,:,None]),1920,504,130)
tn=bo_((206,192,160),400,240,.03);dl=np.arange(400);tn*=(.80+.24*np.abs(np.sin(dl/400*math.pi*12)))[None,:,None];kp('tente',kir_(tn,.25),0,1008)
yat=bo_((128,112,92),400,240,.05)
for k in range(8): yat[k*30:k*30+30]*=rg.uniform(.78,1.16);yat[k*30+27:k*30+30]*=.3
kp('doseme',yat*(1+.10*cv2.resize(rg.normal(0,1,(240,30)).astype('f'),(400,240))[...,None]),404,1008)
# --- düz boyalar
for i,(ad,c,a) in enumerate((('turkuaz',(74,150,150),200),('yesilsac',(150,176,160),180),('beyaz',(204,202,190),200),('celik',(142,144,144),90),('paslikol',(134,92,70),205),('kahve',(104,80,60),215),('ic',(34,31,28),230),('siyah',(34,34,34),150),('kirmizi',(170,40,34),120),('tugla',(120,72,58),220),('sari',(206,164,40),190),('ampul',(255,226,170),30))): kp(ad,soy(bo_(c,120,120,.05),2.0,(118,96,78)) if a>100 and ad not in('ic','siyah') else bo_(c,120,120),808+(i%8)*124,1008+(i//8)*124,a)
# --- kapı ve pencereler: çerçeve ve cam ayrı parlar (alfa 44 = cam; akşam içeriden yanar)
def cerc(t,al,P,c): 
    b=soy(bo_(c,t.shape[1],t.shape[0],.05),2.,(110,92,78))
    for x0,y0,x1,y1 in P: t[y0:y1,x0:x1]=b[y0:y1,x0:x1];al[y0:y1,x0:x1]=190;t[y1:min(y1+5,t.shape[0]),x0:x1]*=.55
def cam(ad,w,h,x,y,ic,P,c): t=ic.copy();al=np.full((h,w),44,'f');cerc(t,al,P,c);kp(ad,t,x,y);A[y:y+h,x:x+w,3]=al
kr=lambda w,h,k,dx=(),dy=():[(0,0,w,k),(0,h-k,w,h),(0,0,k,h),(w-k,0,w,h)]+[(int(a*w)-k//3,0,int(a*w)+k//3+1,h) for a in dx]+[(0,int(b*h)-k//3,w,int(b*h)+k//3+1) for b in dy]
v1=pers(I9,[(322,436),(518,404),(526,546),(330,578)],420,330,(20,270),2.1);v2=pers(I9,[(698,370),(852,338),(858,464),(702,496)],420,330,(20,270),2.1);v3=pers(I9,[(1036,286),(1122,272),(1124,398),(1038,416)],280,360,(20,270),2.1);v4=pers(I9,[(1264,250),(1338,238),(1340,350),(1264,362)],280,360,(20,270),2.1)
ay=lambda t,k=1.35:np.clip((t-t.mean())*1.25+t.mean(),0,255)*k
cam('vitrin1',420,330,0,1252,ay(v1),kr(420,330,14,(.5,)),(120,116,106));cam('vitrin2',420,330,424,1252,ay(v2),kr(420,330,14,(.5,)),(120,116,106));cam('vitrin3',280,360,848,1260,ay(v3),kr(280,360,14,(.5,)),(108,90,70));cam('vitrin4',280,360,1132,1260,ay(v4),kr(280,360,14,(.5,)),(108,90,70))
jl=bo_((78,80,78),240,220,.03);jl*=(.55+.6*np.abs(np.sin(np.arange(220)/220*math.pi*15)))[:,None,None];cam('camM',240,220,1416,1260,jl,kr(240,220,11,(),(.5,)),(112,106,96))
lo=pers(I1,[(812,244),(893,244),(895,344),(812,346)],260,300,(20,290),2.2);cam('camL',260,300,1660,1260,ay(lo,1.1),kr(260,300,12),(150,152,152));cam('camT',360,130,0,1624,bo_((66,72,70),360,130,.12),kr(360,130,9,(.17,.33,.5,.67,.83)),(96,92,84));bn=pers(I1,[(576,228),(710,224),(712,340),(576,344)],420,300,(660,290),2.2);cam('camB',420,300,364,1586,ay(bn,1.05),kr(420,300,12,(.34,.67),(.24,)),(120,158,142))
kpk=bo_((198,196,186),400,300,.03)*(.80+.24*np.abs(np.sin(np.arange(300)/300*math.pi*11)))[:,None,None];kp('kepenk',soy(kpk,1.5,(128,80,56)),788,1624)
def kapi(ad,w,h,x,y,c,pan,camli,al0=205,kol='celik'):
    t=soy(bo_(c,w,h,.05),2.1,(130,116,98));al=np.full((h,w),al0,'f')
    for x0,y0,x1,y1 in pan: t[y0:y1,x0:x1]*=.90;t[y0:y0+4,x0:x1]*=.6;t[y0:y1,x0:x0+4]*=.7;t[y1-3:y1,x0:x1]*=1.15
    for x0,y0,x1,y1 in camli: t[y0:y1,x0:x1]=bo_((58,50,42),x1-x0,y1-y0,.10);al[y0:y1,x0:x1]=44;t[y0:y0+5,x0:x1]*=.4
    cv2.circle(t,(w-22,int(h*.54)),8,(70,130,160),-1,cv2.LINE_AA);t[int(h*.50):int(h*.59),w-28:w-16]=np.float32((80,128,150));kp(ad,t,x,y);A[y:y+h,x:x+w,3]=al
kapi('kapiM',170,390,1192,1630,(74,150,150),[(18,20,152,370)],[]);kapi('kapiL',190,400,1366,1624,(150,152,152),[],[(22,24,168,190),(22,206,168,376)],90);kapi('kapiB',190,400,1560,1624,(150,140,120),[(24,280,166,376)],[(24,24,166,262)]);kapi('kapiD',190,400,1754,1624,(112,74,54),[(24,250,166,376)],[(24,24,166,232)])
kp('sayac',pers(I1,[(330,264),(376,264),(376,358),(330,358)],90,180,(660,290),2.2),1948,1624);cv2.imwrite(K+'T_KB_Bina.png',A)
# ================ model
MT=['KB_Bina'];kod=s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("m='DV_Esya'","m=None").replace("U.append(uv);M.append(m)","U.append(uv);M.append(m or MT[0])");exec(kod);exec(s0[s0.index("def yaz_(ad,u1=None):"):s0.index("L=24.\n")]);_a=open('/home/claude/aether9/Tools/a9_sl_alet.py',encoding='utf-8').read();exec(_a[_a.index("def tor("):_a.index("def ",_a.index("def tor(")+9)])
exec(open('/home/claude/aether9/Tools/a9_dv_kapla.py',encoding='utf-8').read().replace("m='DV_Mahalle'","m=None"));MY=Y;MOL=dict(briket=(1.62,1.62),siva=(2.4,2.4),sivab=(3.0,3.0),tahta=(1.56,1.56),sac=(2.,2.),beton=(2.2,2.2),shingle=(2.4,2.4),zift=(3.,3.),krem=(1.25,1.0),kanal=(2.4,.36),dikyiv=(.6,1.),tente=(2.4,1.7),doseme=(2.4,1.4));MAY=dict(siva=(1,1),sivab=(1,1),beton=(1,1),zift=(1,1),briket=(0,0),sac=(0,1),tahta=(1,0))
D4=((0,1),(1,1),(1,0),(0,0))
def on(x0,x1,z0,z1,ad,D=(),y=0.):                                              # delikli ön yüz (-Y'ye bakar): D = (x0,x1,z0,z1)
    X=sorted({x0,x1,*[v for d in D for v in d[:2]]});Z=sorted({z0,z1,*[v for d in D for v in d[2:]]})
    for a,b in zip(X,X[1:]):
        for c,e in zip(Z,Z[1:]):
            m,n=(a+b)/2,(c+e)/2
            if not any(d[0]<m<d[1] and d[2]<n<d[3] for d in D): kapla([(a,y,c),(b,y,c),(b,y,e),(a,y,e)],ad)
def govde(x0,x1,d,h,ad,arka=True,alt=None):                                     # iki yan ve arka duvar
    kapla([(x1,0,0),(x1,d,0),(x1,d,h),(x1,0,h)],ad);kapla([(x0,d,0),(x0,0,0),(x0,0,h),(x0,d,h)],ad)
    if arka: kapla([(x1,d,0),(x0,d,0),(x0,d,h),(x1,d,h)],ad)
def res(ad,x0,x1,z0,z1,y): q([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],[bol(ad,*t) for t in D4])
def acik(ad,x0,x1,z0,z1,g=.10,ren='beyaz',den=True):                           # duvardaki açıklık: içe gömülü cam ya da kapı, söveleri ve denizliği
    res(ad,x0,x1,z0,z1,g)
    for P in([(x0,0,z0),(x0,g,z0),(x0,g,z1),(x0,0,z1)],[(x1,g,z0),(x1,0,z0),(x1,0,z1),(x1,g,z1)],[(x0,g,z1),(x1,g,z1),(x1,0,z1),(x0,0,z1)][::1],[(x0,0,z0),(x1,0,z0),(x1,g,z0),(x0,g,z0)]): q(P,[bol(ren,.5,.5)]*4)
    if den: ku(((x0+x1)/2,-.05,z0-.04),(x1-x0+.16,.16,.08),'beton')
def cati(x0,x1,d,z,h=.35,ad='zift',ren='beton'):                               # düz çatı ve parapet
    kapla([(x0,0,z),(x1,0,z),(x1,d,z),(x0,d,z)],ad);t=.16
    for c,s in((((x0+x1)/2,t/2,z+h/2),(x1-x0,t,h)),(((x0+x1)/2,d-t/2,z+h/2),(x1-x0,t,h)),((x0+t/2,d/2,z+h/2),(t,d,h)),((x1-t/2,d/2,z+h/2),(t,d,h))): ku(c,s,ren)
def lamba(x,z,y=-.02): ku((x,y-.02,z),(.10,.05,.16),'siyah');tor((x,y-.10,z+.07),(0,0,-1),[(0,.03),(.03,.06),(.14,.055),(.17,.02)],'ampul',10)
def kaldirim(x0,x1,g=1.9,z=.12): kaplakutu(((x0+x1)/2,-g/2,z/2),(x1-x0,g,z),'beton',yok=(5,))
kutu_ic=lambda x0,x1,z0,z1,d:[q(P,[bol('ic',.5,.5)]*4) for P in([(x0,d,z0),(x1,d,z0),(x1,d,z1),(x0,d,z1)],[(x0,0,z0),(x0,d,z0),(x0,d,z1),(x0,0,z1)],[(x1,d,z0),(x1,0,z0),(x1,0,z1),(x1,d,z1)],[(x0,d,z1),(x1,d,z1),(x1,0,z1),(x0,0,z1)])]+[kapla([(x0,0,z0),(x1,0,z0),(x1,d,z0),(x0,d,z0)],'beton')]
def say(): return sum(len(f)-2 for f in F)
# --- 1 MOTEL: altı odalı kanat, 24 x 5,2 m; alçak çatı, sundurma, turkuaz kapılar
W=12.;H=2.75;Dl=[]
for k in range(3):
    c=-8.+8.*k
    for s in(-1,1): Dl+=[('kapiM',c+s*2.7-.46,c+s*2.7+.46,.14,2.24),('camM',c+s*1.05-.62,c+s*1.05+.62,1.0,2.15)]
on(-W,W,0,H,'briket',[d[1:] for d in Dl]);govde(-W,W,5.2,H,'briket');[acik(d[0],*d[1:],ren='turkuaz' if 'kapi' in d[0] else 'beyaz',den='cam' in d[0]) for d in Dl];kaldirim(-W-.2,W+.2,1.8,.14)
for k in range(3):
    for s in(-1,1): lamba(-8.+8.*k+s*1.95,1.95)
ym,zm=1.9,4.05;y0,y1=-1.95,5.6;ze=2.62
kapla([(-W-.35,y0,ze),(W+.35,y0,ze),(W+.35,ym,zm),(-W-.35,ym,zm)],'shingle');kapla([(W+.35,y1,ze),(-W-.35,y1,ze),(-W-.35,ym,zm),(W+.35,ym,zm)],'shingle')
for s in(1,-1): P=[(s*W,0,H),(s*W,5.2,H),(s*W,ym,zm-.06)];kapla(P if s>0 else P[::-1],'tahta')
ku((0,y0-.02,ze-.06),(2*W+.7,.05,.20),'beyaz');q([(-W-.35,0,ze+.03),(W+.35,0,ze+.03),(W+.35,y0,ze-.04),(-W-.35,y0,ze-.04)],[bol('beyaz',*t) for t in D4])
for x in np.linspace(-W+.1,W-.1,7): bo((x,-1.68,.14),(x,-1.68,ze),.045,'celik',8)
print('motel',say());yaz_('SM_KB_Motel')
# --- 2 LOKANTA: emaye ve çelik, önü yuvarlak köşeli, 11 x 6,5 m
W=5.5;H=4.0;r=1.3;P=[(-W,6.5)]+[(-W+r-r*math.cos(a),r-r*math.sin(a)) for a in np.linspace(0,math.pi/2,5)]+[(W-r+r*math.sin(a),r-r*math.cos(a)) for a in np.linspace(0,math.pi/2,5)]+[(W,6.5)]
KU=(('beton',0,.16),('tugla',.16,.36),('kanal',.36,.52),('krem',.52,1.12),('kanal',1.12,1.24),('cam',1.24,2.50),('kanal',2.50,2.98),('dikyiv',2.98,3.78),('kanal',3.78,4.0))
uz=0.
for a,b in zip(P,P[1:]):
    L=math.dist(a,b);duzg=L>3 and abs(a[1]-b[1])<.01
    for ad,z0,z1 in KU:
        if duzg:
            for x0,x1 in((a[0],-.62),(.62,b[0])):
                if ad!='cam': kapla([(x0,0,z0),(x1,0,z0),(x1,0,z1),(x0,0,z1)],ad) if ad in MOL else q([(x0,0,z0),(x1,0,z0),(x1,0,z1),(x0,0,z1)],[bol(ad,*t) for t in D4])
                else: [res('camL',x0+(x1-x0)*i/2,x0+(x1-x0)*(i+1)/2,z0,z1,0) for i in range(2)]
            if z0>=2.5: kapla([(-.62,0,z0),(.62,0,z0),(.62,0,z1),(-.62,0,z1)],ad)
        elif ad=='cam': n=max(1,round(L/1.5));[q([(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n,z0),(a[0]+(b[0]-a[0])*(i+1)/n,a[1]+(b[1]-a[1])*(i+1)/n,z0),(a[0]+(b[0]-a[0])*(i+1)/n,a[1]+(b[1]-a[1])*(i+1)/n,z1),(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n,z1)],[bol('camL',u*(1 if L>1 else .5)+(.2 if L<1 else 0),v) for u,v in D4]) for i in range(n)]
        else: Q=[(*a,z0),(*b,z0),(*b,z1),(*a,z1)];kapla(Q,ad) if ad in MOL else q(Q,[bol(ad,*t) for t in D4])
kapla([(W,6.5,0),(-W,6.5,0),(-W,6.5,H),(W,6.5,H)],'siva');q([(p[0],p[1],H-.06) for p in P],[bol('zift',.5+.45*p[0]/W,p[1]/6.6) for p in P]);res('kapiL',-.52,.52,.30,2.42,-.02);[ku((s*.57,-.05,1.36),(.10,.14,2.28),'celik') for s in(1,-1)]
ku((0,-.45,2.72),(3.0,.95,.36),'celik');q([(-1.5,-.93,2.54),(1.5,-.93,2.54),(1.5,-.93,2.90),(-1.5,-.93,2.90)],[bol('kanal',*t) for t in D4]);kaplakutu((0,-.55,.14),(2.2,1.1,.28),'beton',yok=(5,));kaplakutu((0,2.9,.08),(2*W+.7,7.6,.16),'beton',yok=(5,));[ku((s*2.9,-.02,3.38),(.62,.06,.40),'siyah') for s in(1,-1)];ku((2.6,4.6,4.3),(1.5,1.2,.7),'celik');tor((-2.8,4.8,3.95),(0,0,1),[(0,.12),(.7,.12),(.72,.20),(.85,.20),(.95,.03)],'celik',10)
print('lokanta',say());yaz_('SM_KB_Lokanta')
# --- 3 TAMİRHANE: iki kapılı sıvalı garaj, 13 x 10 m
W=6.5;H=5.0;Bg=[(-5.0,-1.0,0.,3.2),(1.0,5.0,0.,3.2)];Cg=[(-4.4,-1.6,3.65,4.35),(1.6,4.4,3.65,4.35)]
on(-W,W,0,H,'siva',Bg+Cg);govde(-W,W,10.,H,'siva');[acik('camT',*c) for c in Cg];cati(-W,W,10.,H-.3,.42)
for i,(x0,x1,z0,z1) in enumerate(Bg): kutu_ic(x0,x1,z0,z1,5.);k=1.55 if i==0 else 2.95;res('kepenk',x0,x1,k,z1,.14);ku(((x0+x1)/2,.14,k),(x1-x0,.06,.07),'paslikol');[ku((x,-.03,.55),(.14,.10,1.1),'sari') for x in(x0-.10,x1+.10)]
q([(-5,4.6,1.0),(-1,4.6,1.0),(-1,4.6,2.6),(-5,4.6,2.6)],[bol('vitrin2',*t) for t in D4]);ku((3.2,4.4,.5),(2.4,.7,1.0),'kahve');[tor((1.5+.0*i,3.6,.12+.22*i),(0,0,1),[(-.10,.20),(-.10,.36),(.10,.36),(.10,.20)],'siyah',12) for i in range(4)]
kaplakutu((0,-1.2,.04),(2*W-.6,2.4,.08),'beton',yok=(5,));boru([(-5.8,-.05,.4),(-5.8,-.05,4.55),(5.8,-.05,4.55),(5.8,-.05,2.2)],.028,'paslikol',6);res('sayac',-6.05,-5.55,1.3,2.25,-.08);res('sayac',5.55,6.05,1.4,2.3,-.08);ku((0,-.30,4.62),(.36,.5,.14),'celik');q([(-.15,-.52,4.545),(-.15,-.10,4.545),(.15,-.10,4.545),(.15,-.52,4.545)],[bol('ampul',.5,.5)]*4)
print('tamir',say());yaz_('SM_KB_Tamir')
# --- 4 BENZİNCİ: küçük büro, önde sundurma; pompalar ayrı (sokak eşyası)
W=3.6;H=3.1;on(-W,W,0,H,'siva',[(-.55,.55,.14,2.34),(-3.2,-.8,.95,2.45),(.8,3.2,.95,2.45)]);govde(-W,W,5.5,H,'siva');acik('kapiL',-.55,.55,.14,2.34,ren='yesilsac',den=False);acik('camB',-3.2,-.8,.95,2.45,ren='yesilsac');acik('camB',.8,3.2,.95,2.45,ren='yesilsac')
for z0,z1,y in((.14,.42,-.012),): q([(-W-.01,y,z0),(-.56,y,z0),(-.56,y,z1),(-W-.01,y,z1)],[bol('yesilsac',*t) for t in D4]);q([(.56,y,z0),(W+.01,y,z0),(W+.01,y,z1),(.56,y,z1)],[bol('yesilsac',*t) for t in D4])
kaplakutu((0,1.8,H+.25),(9.6,17.6-6.,.10),'zift',yok=(5,));c=(0,-.1+.0,H)
zt0,zt1=H,H+.55;y0,y1=-6.6,5.9
for k in range(4): z=zt0+.55*k/4;e=.05*(k%2);ku((0,(y0+y1)/2,z+.07),(9.4+2*e,y1-y0+2*e,.137),'yesilsac')
kapla([(-4.7,y0,zt1),(4.7,y0,zt1),(4.7,y1,zt1),(-4.7,y1,zt1)],'zift');q([(-4.7,y1,zt0-.005),(4.7,y1,zt0-.005),(4.7,y0,zt0-.005),(-4.7,y0,zt0-.005)],[bol('beyaz',*t) for t in D4]);[bo((x,-5.6,.1),(x,-5.6,H),.075,'paslikol',10) for x in(-3.6,3.6)]
kaplakutu((0,2.1,.07),(2*W+1.4,7.4,.14),'beton',yok=(5,));kaplakutu((0,-5.6,.08),(8.6,1.3,.16),'beton',yok=(5,));[q([(x-.55,-3.2,H-.01),(x+.55,-3.2,H-.01),(x+.55,-4.0,H-.01),(x-.55,-4.0,H-.01)][::-1],[bol('ampul',*t) for t in D4]) for x in(-2.4,2.4)];res('sayac',-3.55,-3.25,1.2,1.9,-.03)
print('benzin',say());yaz_('SM_KB_Benzin')
# --- 5 BAKKAL: eski ahşap, yalancı alın, sundurma; ayaklar üstünde
W=3.9;Z=.62;H=5.6;d=10.;on(-W,W,Z,H,'tahta',[(-.52,.52,Z,Z+2.2),(-3.1,-1.4,Z+.75,Z+2.25),(1.4,3.1,Z+.75,Z+2.25)]);acik('kapiB',-.52,.52,Z,Z+2.2,ren='beyaz',den=False);acik('vitrin3',-3.1,-1.4,Z+.75,Z+2.25);acik('vitrin4',1.4,3.1,Z+.75,Z+2.25)
hy=3.35+Z;kapla([(W,0,Z),(W,d,Z),(W,d,hy),(W,0,hy)],'tahta');kapla([(-W,d,Z),(-W,0,Z),(-W,0,hy),(-W,d,hy)],'tahta');kapla([(W,d,Z),(-W,d,Z),(-W,d,hy),(0,d,hy+1.5),(W,d,hy)],'tahta')
kapla([(-W-.3,0,hy-.11),(-W-.3,d+.3,hy-.11),(0,d+.3,hy+1.5),(0,0,hy+1.5)][::-1],'sac',eu=(0,1,0));kapla([(W+.3,d+.3,hy-.11),(W+.3,0,hy-.11),(0,0,hy+1.5),(0,d+.3,hy+1.5)][::-1],'sac',eu=(0,1,0));kapla([(W,.12,hy),(-W,.12,hy),(-W,.12,H),(W,.12,H)],'tahta');ku((0,.05,H+.04),(2*W+.2,.24,.09),'beyaz');[ku((s*W,.05,(H+Z)/2),(.12,.16,H-Z),'beyaz') for s in(1,-1)]
kapla([(-W-.35,-2.5,Z+2.45),(W+.35,-2.5,Z+2.45),(W+.35,0,Z+3.15),(-W-.35,0,Z+3.15)],'sac');q([(-W-.35,0,Z+3.08),(W+.35,0,Z+3.08),(W+.35,-2.5,Z+2.38),(-W-.35,-2.5,Z+2.38)],[bol('doseme',*t) for t in D4]);ku((0,-2.28,Z+2.36),(2*W+.4,.10,.14),'kahve')
kaplakutu((0,-1.25,Z-.05),(2*W+.4,2.5,.10),'doseme');kaplakutu((0,d/2,Z-.12),(2*W,d,.24),'tahta',yok=(4,))
for x in(-W+.05,-1.35,1.35,W-.05): ku((x,-2.28,Z+1.18),(.12,.12,2.36),'beyaz');[kir_g for kir_g in ()]
for x in(-W+.2,0,W-.2):
    for y in(-2.2,.2,3.3,6.6,d-.2): ku((x,y,.24),(.40,.40,.50),'beton')
[ku((0,-2.5-.15-.28*i,Z-.16-.18*i),(1.9,.30,.06),'doseme') for i in range(3)];[ku((s*.92,-2.9,.24),(.06,.95,.30),'kahve') for s in(1,-1)];lamba(-.85,Z+2.1);ku((-2.6,-.42,Z+.42),(1.5,.40,.06),'doseme');[ku((-2.6+s*.6,-.42,Z+.2),(.07,.36,.40),'kahve') for s in(1,-1)]
print('bakkal',say());yaz_('SM_KB_Bakkal')
# --- 6 DÜKKÂN A (nalbur): briket, düz saçak, çatıda tabela iskeleti
W=4.8;H=4.2;Dl=[('vitrin1',-4.2,-.95,.75,2.65),('kapiL',-.55,.55,.14,2.45),('vitrin2',.95,4.2,.75,2.65)];on(-W,W,0,H,'briket',[x[1:] for x in Dl]);on(-1.7,1.7,H,H+.55,'briket');kapla([(1.7,.16,H),(-1.7,.16,H),(-1.7,.16,H+.55),(1.7,.16,H+.55)],'briket');ku((0,.08,H+.58),(3.5,.22,.07),'beton');govde(-W,W,9.,H,'briket');[acik(x[0],*x[1:],ren='celik',den='vit' in x[0]) for x in Dl];cati(-W,W,9.,H-.4,.42)
ku((0,-.80,2.98),(2*W+.4,1.6,.16),'beyaz');kapla([(-W-.2,-1.6,3.065),(W+.2,-1.6,3.065),(W+.2,0,3.065),(-W-.2,0,3.065)],'zift');[bo((x,-1.35,3.06),(x,-.02,3.75),.018,'paslikol',5) for x in(-4.2,-2.1,2.1,4.2)];lamba(-.78,2.3);lamba(.78,2.3);kaldirim(-W-.3,W+.3,2.2)
for x in(-1.5,0,1.5): bo((x,.5,H-.1),(x,.5,H+1.55),.035,'paslikol',6);bo((x,1.6,H-.1),(x,.52,H+1.3),.030,'paslikol',6)
[bo((-1.6,.5,z),(1.6,.5,z),.030,'paslikol',6) for z in(H+.75,H+1.5)];tor((-3.2,5.,H-.4),(0,0,1),[(0,.10),(.55,.10),(.56,.18),(.68,.18),(.78,.03)],'celik',10)
print('dukA',say());yaz_('SM_KB_DukA')
# --- 7 DÜKKÂN B: dökülmüş beyaz sıva, bez tente
W=4.0;H=4.0;Dl=[('vitrin3',-3.4,-1.35,.80,2.65),('kapiD',-.55,.55,.14,2.45),('vitrin4',1.35,3.4,.80,2.65)];on(-W,W,0,H,'sivab',[x[1:] for x in Dl]);on(-1.6,1.6,H,H+.5,'sivab');kapla([(1.6,.16,H),(-1.6,.16,H),(-1.6,.16,H+.5),(1.6,.16,H+.5)],'sivab');ku((0,.08,H+.53),(3.3,.22,.07),'beton');govde(-W,W,9.,H,'sivab');[acik(x[0],*x[1:],ren='kahve',den='vit' in x[0]) for x in Dl];cati(-W,W,9.,H-.35,.38)
x0,x1=-W+.1,W-.1;za,zb,yt=3.25,2.62,-1.5;P=[(x0,yt,zb),(x1,yt,zb),(x1,-.02,za),(x0,-.02,za)];kapla(P,'tente');q([(p[0],p[1],p[2]-.02) for p in P][::-1],[bol('tente',*t) for t in D4]);n=22
for i in range(n): a,b=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n;Q=[(a,yt,zb-.14),((a+b)/2,yt,zb-.22),(b,yt,zb-.14),(b,yt,zb),(a,yt,zb)];w_=[bol('tente',.1+.04*k,.9) for k in range(5)];q(Q,w_);q(Q[::-1],w_[::-1])
for s in(x0,x1): Q=[(s,yt,zb),(s,-.02,za),(s,-.02,zb)];q(Q,[bol('tente',.2,.5)]*3);q(Q[::-1],[bol('tente',.2,.5)]*3)
lamba(.80,2.2);kaldirim(-W-.3,W+.3,2.2);print('dukB',say());yaz_('SM_KB_DukB')
