# FUTURE CITY, 1. örnek ev "THE ORBIT" (1961 Florida bahçe evi): alçak çatı, geniş saçak, panjur cam, delikli blok perde, resim penceresi, araba sundurması; önünde kaldırım, bordür, araba yolu, asfalt.
# -> Paket/Gelecek/SM_FC_Ev.fbx, SM_FC_Yol.fbx (12 m sokak parçası) + T_FC_Ev.png.   python3 Tools/a9_fc_ev.py      Metre; ön yüz -Y'ye bakar, y=0 ön duvar, z=0 ev döşemesi, bahçe -0,15.
import bpy,math,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
z_=open('/home/claude/aether9/Tools/a9_kb_kose.py',encoding='utf-8').read()
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();s0=open('/home/claude/aether9/Tools/a9_oy_orman.py',encoding='utf-8').read();exec(s0[:s0.index("KD='/home")])
R_='/home/claude/aether9/Kaynak_Varliklar/';K=R_+'Paket/Gelecek/';W2=R_+'Paket/Yuzey2/';rg=np.random.default_rng(1961);NX,NY=4096,4096;A=np.zeros((NY,NX,4),'uint8');A[:]=(120,126,130,220);Y={}
def kp(ad,t,x,y,a=225): h,w=t.shape[:2];assert x+w<=NX and y+h<=NY,ad;A[y:y+h,x:x+w,:3]=np.clip(t,0,255);A[y:y+h,x:x+w,3]=a;Y[ad]=(x,y,w,h)
def g(sx,sy,h,w): a=cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=sx,sigmaY=sy);return a/a.std()
im=lambda n,w,h: cv2.resize(cv2.imread(W2+n+'.png')[:,:,:3],(w,h),interpolation=cv2.INTER_AREA).astype('f')
gri=lambda t:t.mean(2,keepdims=True)
# ---- sıva: gerçek sıvanın dokusu, 1961 turkuazı; saçak altından inen su izi, dipte çim sıçraması
def siva(c,h=1000,w=1000,iz=1.):
    d=im('siva2',w,h);d=gri(d)/gri(d).mean();yy=np.linspace(0,1,h)[:,None];t=np.float32(c[::-1])*(d**1.3)*(1+.022*g(1.1,1.1,h,w)+.03*g(120,120,h,w))[...,None]
    ak=np.clip(.55*g(5,150,h,w)-.35,0,1)*np.clip(1-yy*1.6,0,1);dip=np.clip((yy-.86)*7+.35*g(18,9,h,w),0,1)**1.4;t=t*(1-.16*iz*ak[...,None]*np.float32((1.1,1.,.85)));return t*(1-.30*iz*dip[...,None])+np.float32((62,92,96))*.26*iz*dip[...,None]
kp('siva',siva((150,196,186)),0,0);kp('krem',siva((226,214,184)),1004,0);kp('ic',siva((232,222,200),600,600,.0),2008,0)
kp('tugla',im('tugla2',1000,1000)*np.float32((1.05,1.02,1.)),3012-0,0);kp('lambri',im('lambri',600,340)*1.25,2008,604);kp('mese',im('mese2',400,400),2612,604)
kp('terrazzo',im('terrazzo',800,400),0,1004);kp('beton',cv2.imread(W2+'beton0.png')[:,:,:3].astype('f')[:512,:512]*1.18,804,1004);kp('beton2',cv2.imread(W2+'beton2.png')[:,:,:3].astype('f')[60:572,:512]*1.12,1320,1004)
# ---- kaldırım taşı: süpürge izli döküm beton, kenarı perdahlı, yıpranmış köşe, ince çatlak, yosunlu derz
def kald(cat):
    h=w=720;b=im('beton1' if cat else 'beton0',w,h);b=gri(b)/gri(b).mean();t=np.float32((176,186,192))*(b**.75)*(1+.030*g(28,.9,h,w)+.022*g(.9,.9,h,w)+.03*g(90,90,h,w))[...,None];yy,xx=np.mgrid[0:h,0:w].astype('f');k=np.minimum(np.minimum(xx,w-xx),np.minimum(yy,h-yy))
    t*=(1+.05*np.exp(-((k-20)/9)**2)-.10*np.exp(-((k-31)/3)**2)-.55*np.clip(1-k/(7+2.5*np.abs(g(9,9,h,w))),0,1))[...,None];m=np.clip(1-k/(26+16*np.abs(g(20,20,h,w))),0,1)*np.clip(g(16,16,h,w)*.6+.1,0,1);t=t*(1-.55*m[...,None])+np.float32((52,84,76))*.55*m[...,None]
    if cat:
        p=np.array([(int(120+i*8.2),int(80+i*8.5+46*math.sin(i*.33)+rg.normal(0,5))) for i in range(74)]);c=np.zeros((h,w),'uint8');cv2.polylines(c,[p],False,255,2,cv2.LINE_AA);cv2.polylines(c,[p[40:]*(1,1)+np.stack([np.arange(34)*-7,np.arange(34)*2],1)],False,200,1,cv2.LINE_AA);c=cv2.GaussianBlur(c,(0,0),.8)/255.;t*=(1-.70*c[...,None])
    for _ in range(9): a,b_=rg.integers(40,h-40,2);cv2.circle(t,(int(a),int(b_)),int(rg.integers(3,8)),(96,102,106),-1,cv2.LINE_AA)      # ezilmiş sakız, yağ
    return cv2.GaussianBlur(t,(0,0),.5)
kp('kald0',kald(0),1840,1004);kp('kald1',kald(1),2564,1004)
a_=cv2.imread(W2+'asfalt.png')[:,:,:3].astype('f');a_=a_[190:610,330:750];a_=cv2.resize(a_,(800,800),interpolation=cv2.INTER_CUBIC);a_=a_*(1+.10*g(.9,.9,800,800))[...,None];b_=cv2.GaussianBlur(a_.astype('f'),(0,0),30);a_=b_.mean((0,1))+(a_-b_)*.42+(b_-b_.mean((0,1)))*.35;kp('asfalt',a_*1.22,3290,1004)      # yeni sokak: çatlak az, renk düzgün
# ---- çatı: beyaz çakıl serpilmiş kırma asfalt kiremit
def kiremit(h=800,w=800):
    yy,xx=np.mgrid[0:h,0:w].astype('f');r=(yy//40).astype(int);u=(xx+(r%2)*50+(r*37)%23)%100;ton=rg.uniform(.86,1.10,(40,16))[r,((xx+(r%2)*50)//100).astype(int)];t=np.float32((196,204,206))*ton[...,None]*(1+.10*g(1.1,1.1,h,w)+.04*g(40,40,h,w))[...,None];t*=(1-.45*np.exp(-((yy%40)/2.6)**2)-.30*(u<2.2))[...,None];k=np.clip(g(10,70,h,w)*.6-.55,0,1);return t*(1-.35*k[...,None])
kp('cati',kiremit(),0,1520);kp('sacak',np.float32((214,224,228))*(1+.02*g(2,2,300,600)-.16*((np.mgrid[0:300,0:600][1]%60)<2.5))[...,None],804,1520)
def boya(c,h=160,w=400,s=.05,pas=0.):
    t=np.float32(c[::-1])*(1+s*.4*g(60,1.2,h,w)+s*.5*g(30,30,h,w))[...,None];m=np.clip(g(9,9,h,w)-1.6,0,1)*pas;return t*(1-m[...,None])+np.float32((40,62,104))*m[...,None]
x=804
for i,(ad,c,al,p) in enumerate((('beyaz',(232,230,220),225,.3),('alu',(178,182,182),120,0),('mercan',(214,96,72),215,.1),('ahsapk',(96,60,36),225,0),('koyu',(38,40,42),225,0),('pirinc',(186,146,72),90,0),('sari',(222,176,64),225,.2),('yesil',(70,104,72),225,0),('ampul',(255,220,160),30,0),('kumas',(196,120,56),235,0),('gri',(120,124,124),225,.5),('toprak',(74,56,40),240,0))): kp(ad,boya(c,pas=p,s=.10 if ad in('kumas','toprak') else .05),804+(i%6)*404,1824+(i//6)*164,al)
def jaluzi(h=640,w=480):                                                           # panjur cam: yatay kanatlar, her biri göğü biraz başka açıyla yansıtır; arkada perde
    t=np.zeros((h,w,3),'f');xx=np.linspace(0,1,w)[None];pe=np.float32((150,170,176))[None,None]*(.42+.24*np.abs(np.sin(xx*40+.8*np.sin(xx*11))))[...,None];n=14;H=h/n
    for i in range(n):
        a=int(i*H);b=int((i+1)*H);k=np.linspace(0,1,b-a)[:,None,None];gok=np.float32((214,196,168))*rg.uniform(.75,1.05);t[a:b]=pe*(1-.55*(1-k))+gok*.62*(1-k)**1.2;t[b-3:b]*=.35;t[a:a+2]=(236,238,236)
    return t+g(1,1,h,w)[...,None]*1.5
kp('jaluzi',jaluzi(300,480),0,2330,60)
kp('perde',np.float32((196,214,224))*(.80+.20*np.abs(np.sin(np.linspace(0,26,480)))[None,:,None])*np.ones((300,1,1)),484,2330,230)
F1='/home/claude/aether9/Content/Slate/Fonts/BarlowCondensed-Medium.ttf'
def yazi(w,h,L,zem,s=0): m=Image.new('RGB',(w,h),zem);d=ImageDraw.Draw(m);[d.text((w/2,y),t,font=ImageFont.truetype(F1,b),fill=c,anchor='mm') for t,y,b,c in L];return np.asarray(m)[:,:,::-1].astype('f')*(1+.02*g(4,4,h,w))[...,None]
kp('tabela',yazi(640,400,(('FUTURE CITY',74,104,(20,92,104)),('A NEW TOWN FOR THE SPACE AGE',146,40,(60,60,62)),('MODEL HOME No 1',228,64,(206,82,58)),('THE ORBIT',300,88,(20,92,104)),('3 BEDROOMS   CARPORT   FROM $11,900',364,34,(60,60,62))),(238,232,212)),968,2330,225)
kp('no',yazi(200,100,(('1961',52,92,(38,40,42)),),(150,196,186)),1612,2330);kp('tablo',np.dstack([cv2.resize(rg.uniform(60,220,(4,5)).astype('f'),(300,200),interpolation=cv2.INTER_NEAREST) for _ in'abc'])*np.float32((.8,.95,1.05)),3240,1810,230)
cv2.imwrite(K+'T_FC_Ev.png',A)
MT=['FC_Ev'];a=z_.index("MT=['KB_Kose'];")+len("MT=['KB_Kose'];");b=z_.index("# ================ KAFE");exec(z_[a:b]);_b=open('/home/claude/aether9/Tools/a9_sl_alet.py',encoding='utf-8').read();exec(_b[_b.index("def tor("):_b.index("def ",_b.index("def tor(")+9)])
YE=-.15;H=2.60;D=8.0
def yuzey(ad,x0,x1,z0,z1,y=0.,b=2.6,yon=1):                                         # ön (yon=1, -Y'ye bakar) ya da arka yüz
    if x1-x0>1e-3 and z1-z0>1e-3: dose(ad,(x0,y,z0) if yon>0 else (x1,y,z0),(yon,0,0),(0,0,1),x1-x0,z1-z0,b,b)
def yanyuz(ad,x,y0,y1,z0,z1,yon,b=2.6): dose(ad,(x,y1,z0) if yon<0 else (x,y0,z0),(0,-1,0) if yon<0 else (0,1,0),(0,0,1),y1-y0,z1-z0,b,b)      # yon=+1: +X'e bakar
def duvar(ad,x0,x1,z0,z1,y,D_=()):                                                  # delikli ön duvar: açıklıkların çevresi ve 14 cm derin söve
    X=sorted({x0,x1,*[v for d in D_ for v in d[:2]]});Z=sorted({z0,z1,*[v for d in D_ for v in d[2:]]})
    for xa,xb in zip(X,X[1:]):
        for za,zb in zip(Z,Z[1:]):
            m=((xa+xb)/2,(za+zb)/2)
            if any(d[0]<m[0]<d[1] and d[2]<m[1]<d[3] for d in D_): continue
            q([(xa,y,za),(xb,y,za),(xb,y,zb),(xa,y,zb)],[bol(ad,((u-x0)/2.6)%1.0001 if 0 else (u-x0)/(x1-x0),1-(v-z0)/(z1-z0)) for u,v in((xa,za),(xb,za),(xb,zb),(xa,zb))])
    for a,b_,c,d in D_:
        e=.14
        for P in([(a,y,c),(a,y+e,c),(a,y+e,d),(a,y,d)][::1],[(b_,y+e,c),(b_,y,c),(b_,y,d),(b_,y+e,d)],[(a,y+e,d),(b_,y+e,d),(b_,y,d),(a,y,d)][::-1],[(a,y,c),(b_,y,c),(b_,y+e,c),(a,y+e,c)]): q(P,[bol(ad,*w) for w in((.2,.6),(.3,.6),(.3,.3),(.2,.3))])
def cerc(x0,x1,z0,z1,y,ad='alu',n=1,k=.045,d=.06):                                   # çerçeve ve dikmeler
    for x in np.linspace(x0,x1,n+1): ku((min(max(x,x0+k/2),x1-k/2),y,(z0+z1)/2),(k,d,z1-z0),ad)
    for z in(z0+k/2,z1-k/2): ku(((x0+x1)/2,y,z),(x1-x0,d,k),ad)
def denizlik(x0,x1,z,y=0.): ku(((x0+x1)/2,y-.045,z-.03),(x1-x0+.16,.17,.06),'beyaz')
# ---- gövde
PEN=[(-6.15,-3.95,.95,2.12),(-.25,2.95,.42,2.26)];GX=(-2.55,-.85)                      # yatak odası, oturma odası; giriş nişi
duvar('siva',-7.,GX[0],0,H,0.,PEN[:1]);duvar('siva',GX[1],3.5,0,H,0.,PEN[1:])
yanyuz('siva',GX[0],0,1.2,0,H,1);yanyuz('siva',GX[1],0,1.2,0,H,-1);yuzey('lambri',GX[0],GX[1],0,H,1.2,2.2)
yanyuz('siva',-7.,0,D,0,H,-1);yanyuz('siva',3.5,0,D,0,H,1);yuzey('siva',-7.,3.5,0,H,D,2.6,-1)
for x0,x1,y0,y1 in((-7.03,GX[0],-.03,0),(GX[1],3.53,-.03,0)): ku(((x0+x1)/2,-.015,-.07),(x1-x0,.05,.17),'gri')
for s,x in((-1,-7.),(1,3.5)): ku((x+s*.015,D/2,-.07),(.05,D,.17),'gri');P=[(x,D,H),(x,0,H),(x,D/2,H+D/2*.22)];P=P if s<0 else [P[1],P[0],P[2]];q(P,[bol('sacak',*w) for w in((0,1),(1,1),(.5,0))])
# ---- çatı: 1:4,5 eğim, geniş saçak, açık kiriş uçları, beyaz alın tahtası, oluk
EG=.22;x0,x1=-7.75,8.35;S=1.05
for sg in(-1,1):
    y0=D/2;z0=H+D/2*EG+.16;L=D/2+S;n=np.array((0,sg,-EG));n=n/np.linalg.norm(n);Lm=L*math.hypot(1,EG);o_=(x0,y0+sg*L,z0-L*EG) if sg<0 else (x1,y0+sg*L,z0-L*EG);dose('cati',o_,(1 if sg<0 else -1,0,0),tuple(-n),x1-x0,Lm,3.2,3.2)
    e=.14;o2=(x1,y0+sg*L,z0-L*EG-e) if sg<0 else (x0,y0+sg*L,z0-L*EG-e);dose('sacak',o2,(-1 if sg<0 else 1,0,0),tuple(-n),x1-x0,Lm,2.4,1.2)
    ku(((x0+x1)/2,y0+sg*(L+.012),z0-L*EG-.06),(x1-x0,.035,.20),'beyaz')
    tor((x0,y0+sg*(L+.085),z0-L*EG-.055),(1,0,0),((0,.062),(x1-x0,.062)),'beyaz',10)
    for x in(x0+.012,x1-.012): P=[(x,y0+sg*L,z0-L*EG-.17),(x,y0,z0-.17),(x,y0,z0+.03),(x,y0+sg*L,z0-L*EG+.03)];f=(x>0)==(sg>0);q(P[::-1] if f else P,[bol('beyaz',*w) for w in((0,1),(1,1),(1,0),(0,0))])
    for x in np.arange(-7.,8.2,1.22): a__=np.array((x,y0+sg*(D/2-.1),z0-(D/2-.1)*EG-.23));b__=np.array((x,y0+sg*(L-.10),z0-(L-.10)*EG-.23));c_=(a__+b__)/2;v=b__-a__;l=np.linalg.norm(v);v/=l;u=np.cross((1,0,0),v);ku(c_,(.09,l,.16),'ahsapk',{},np.array([(1,0,0),v,u]).T)
tor((x0,D/2,H+D/2*EG+.17),(1,0,0),((0,.05),(x1-x0,.05)),'beyaz',8)
# ---- yatak odası: üç bölmeli panjur cam, üstünde alüminyum tente
a,b,c,d=PEN[0];cerc(a,b,c,d,.09,n=3);w=(b-a)/3
for i in range(3): yuzey_=[(a+i*w,.12,c),(a+(i+1)*w,.12,c),(a+(i+1)*w,.12,d),(a+i*w,.12,d)];q(yuzey_,[bol('jaluzi',*z) for z in((0,1),(1,1),(1,0),(0,0))])
denizlik(a,b,c)
for i in range(12): xa=a-.12+i*(b-a+.24)/12;xb=a-.12+(i+1)*(b-a+.24)/12;ad='beyaz' if i%2 else 'mercan';P=[(xa,-.62,d-.18),(xb,-.62,d-.18),(xb,-.01,d+.22),(xa,-.01,d+.22)];q(P,[bol(ad,*z) for z in((0,1),(1,1),(1,0),(0,0))]);q([(p[0],p[1],p[2]-.006) for p in P[::-1]],[bol(ad,*z) for z in((0,0),(1,0),(1,1),(0,1))]);q([(xa,-.625,d-.30),(xb,-.625,d-.30),(xb,-.62,d-.18),(xa,-.62,d-.18)],[bol(ad,*z) for z in((0,1),(1,1),(1,0),(0,0))])
for x in(a-.08,b+.08): bo((x,-.60,d-.19),(x,-.01,c+.62),.010,'alu',6)
# ---- oturma odası: resim penceresi ve arkasında gerçek oda
a,b,c,d=PEN[1];k=.62;cerc(a,b,c,d,.09,d=.08);[ku((x,.09,(c+d)/2),(.045,.08,d-c),'alu') for x in(a+k,b-k)];denizlik(a,b,c)
for xa,xb in((a,a+k),(b-k,b)): q([(xa,.12,c),(xb,.12,c),(xb,.12,d),(xa,.12,d)],[bol('jaluzi',*z) for z in((0,1),(1,1),(1,0),(0,0))])
rx0,rx1,ry=-.80,3.44,4.6
dose('mese',(rx0,.15,.01),(1,0,0),(0,1,0),rx1-rx0,ry-.15,2.,2.);yuzey('lambri',rx0,rx1,0,2.5,ry,2.4);yanyuz('ic',rx0,.15,ry,0,2.5,1);yanyuz('ic',rx1,.15,ry,0,2.5,-1);q([(rx0,ry,2.5),(rx1,ry,2.5),(rx1,.15,2.5),(rx0,.15,2.5)],[bol('ic',*z) for z in((0,1),(1,1),(1,0),(0,0))])
for s in(0,1): xa=a+k-.02 if s==0 else b-k-.40;q([(xa,.22,.12),(xa+.42,.22,.12),(xa+.42,.22,2.42),(xa,.22,2.42)],[bol('perde',*z) for z in((0,1),(.9,1),(.9,0),(0,0))])
ku((1.35,ry-.62,.40),(2.05,.80,.20),'kumas');ku((1.35,ry-.28,.68),(2.05,.20,.52),'kumas');[ku((1.35+s*1.0,ry-.62,.55),(.13,.80,.24),'kumas') for s in(-1,1)];[bo((1.35+sx*.9,ry-.62+sy*.32,0),(1.35+sx*.88,ry-.62+sy*.30,.30),.020,'ahsapk',7) for sx in(-1,1) for sy in(-1,1)]
for x_,ad in((.72,'sari'),(1.95,'siva')): ku((x_,ry-.46,.68),(.40,.14,.36),ad)
ku((1.35,2.45,.40),(1.15,.52,.04),'ahsapk');[bo((1.35+sx*.48,2.45+sy*.19,0),(1.35+sx*.42,2.45+sy*.16,.38),.016,'ahsapk',7) for sx in(-1,1) for sy in(-1,1)]
tor((2.95,3.95,0),(0,0,1),((0,.15),(.02,.15),(.03,.014),(1.32,.014),(1.33,.20,'ampul'),(1.62,.13,'ampul')),'pirinc',16);tor((-.42,3.9,0),(0,0,1),((0,.13),(.36,.17),(.37,.15,'toprak')),'mercan',16)
for j in range(16): t=j*2.39;l=.55+.25*math.sin(j*1.7);p0=np.array((-.42,3.9,.36));p1=p0+np.array((math.cos(t)*l*.35,math.sin(t)*l*.35,l*.8));p2=p0+np.array((math.cos(t)*l*.75,math.sin(t)*l*.75,l*.72));n=np.array((-math.sin(t),math.cos(t),0))*.055;q([tuple(p0),tuple(p1-n),tuple(p2),tuple(p1+n)],[bol('yesil',*z) for z in((0,.5),(.5,1),(1,.5),(.5,0))]);q([tuple(p1+n),tuple(p2),tuple(p1-n),tuple(p0)],[bol('yesil',*z) for z in((.5,0),(1,.5),(.5,1),(0,.5))])
ku((1.35,ry-.02,1.72),(1.05,.03,.70),'ahsapk',{3:'tablo'})
# ---- giriş: mercan kapı, üç elmas pencere, yan cam; delikli blok perde; uydu lambası, numara
ku((-1.42,1.14,1.05),(.94,.05,2.08),'mercan');cerc(-1.93,-.91,0,2.13,1.13,'beyaz',1,.055,.10)
for i in range(3): z=1.32+i*.26;P=[(-1.42,1.108,z-.10),(-1.32,1.108,z),(-1.42,1.108,z+.10),(-1.52,1.108,z)];q(P,[bol('ampul',.5,.5)]*4);[bo(P[j],P[(j+1)%4],.010,'pirinc',5) for j in range(4)]
tor((-1.80,1.10,1.02),(0,-1,0),((0,.045),(.012,.045),(.03,.016),(.055,.030),(.075,.026),(.085,0.)),'pirinc',14,False);q([(-2.42,1.18,.35),(-2.02,1.18,.35),(-2.02,1.18,2.08),(-2.42,1.18,2.08)],[bol('jaluzi',*z) for z in((0,1),(.8,1),(.8,0),(0,0))]);cerc(-2.44,-2.0,.33,2.10,1.15)
B=.30;px=-3.28                                                                        # delikli bloklar: daire içinde çapraz
for i in range(3):
    for j in range(8):
        cx,cz=px+(i-1)*B,.15+j*B;y=-.42
        for s in(-1,1): ku((cx+s*(B/2-.014),y,cz),(.028,.14,B),'beyaz');ku((cx,y,cz+s*(B/2-.014)),(B-.056,.14,.028),'beyaz')
        for m in range(12): t0,t1=2*math.pi*m/12,2*math.pi*(m+1)/12;f=lambda t,r,yy:(cx+r*math.cos(t),yy,cz+r*math.sin(t));q([f(t0,.128,y-.055),f(t1,.128,y-.055),f(t1,.100,y-.055),f(t0,.100,y-.055)][::-1],[bol('krem',*z) for z in((0,1),(.1,1),(.1,0),(0,0))]);q([f(t0,.100,y-.055),f(t1,.100,y-.055),f(t1,.100,y+.055),f(t0,.100,y+.055)][::-1],[bol('krem',*z) for z in((0,1),(.1,1),(.1,0),(0,0))])
ku((px,-.42,2.43),(3*B+.04,.18,.06),'beyaz')
ku((-1.7,.55,-.02),(1.78,1.4,.05),'terrazzo',{4:'terrazzo'});ku((-1.7,-.55,-.075),(1.78,1.10,.15),'gri',{4:'terrazzo'})
c=np.array((-1.7,.35,2.28));bo((-1.7,.35,2.28),(-1.7,.35,2.75),.008,'pirinc',6);tor(tuple(c-np.array((0,0,.07))),(0,0,1),((0,0.),(.02,.05),(.07,.07),(.12,.05),(.14,0.)),'pirinc',14,False)
for j in range(14): fi=math.acos(1-2*(j+.5)/14);t=j*2.39996;v=np.array((math.sin(fi)*math.cos(t),math.sin(fi)*math.sin(t),math.cos(fi)));bo(tuple(c),tuple(c+v*.24),.0045,'pirinc',5);tor(tuple(c+v*.235),tuple(v),((0,.012),(.02,.021),(.045,.0)),'ampul',7,False)
q([(-.72,-.006,1.62),(-.36,-.006,1.62),(-.36,-.006,1.80),(-.72,-.006,1.80)],[bol('no',*z) for z in((0,1),(1,1),(1,0),(0,0))])
# ---- tuğla çiçeklik
for (xa,xb,ya,yb) in((-.35,3.05,-.78,-.66),):
    dose('tugla',(xa,ya,YE),(1,0,0),(0,0,1),xb-xa,.50,1.6,1.6);dose('tugla',(xb,ya,YE),(0,1,0),(0,0,1),-ya,.50,1.6,1.6);dose('tugla',(xa,0,YE),(0,-1,0),(0,0,1),-ya,.50,1.6,1.6);ku(((xa+xb)/2,ya+.06,.365),(xb-xa+.05,.17,.05),'beton');[ku((x,ya/2,.365),(.14,-ya,.05),'beton') for x in(xa+.05,xb-.05)];dose('toprak',(xa+.1,ya+.12,.30),(1,0,0),(0,1,0),xb-xa-.2,-ya-.12,1.2,1.2)
# ---- araba sundurması: ikişer çelik direk, depo, beton zemin, yağ izi
dose('beton2',(3.5,-1.2,-.10),(1,0,0),(0,1,0),4.4,D+1.2,3.,3.)
for y in(-.75,3.6,D-.2):
    for dx in(-.10,.10): bo((7.75+dx,y,-.10),(7.75+dx,y,H-.02-0*y+ (.0 if y<0 else .0)),.027,'beyaz',9)
    [ku((7.75,y,z),(.18,.03,.03),'beyaz') for z in(.5,1.1,1.7,2.2)];ku((7.75,y,-.085),(.36,.20,.03),'gri')
ku((7.75,D/2-.3,H+.06),(.12,D+1.0,.20),'ahsapk');duvar('siva',4.2,7.9,-.1,H,D-1.9,[(5.1,6.0,-.05,2.05)]);ku((5.55,D-1.80,1.0),(.88,.05,2.05),'krem');yanyuz('siva',4.2,D-1.9,D,-.1,H,-1);yanyuz('siva',7.9,D-1.9,D,-.1,H,1);yuzey('siva',4.2,7.9,-.1,H,D,2.6,-1)
# pencere kliması (1960'lar), hortum makarası, elektrik sayacı
ku((-7.17,3.2,1.35),(.34,.62,.42),'krem',{1:'koyu'});tor((3.52,1.0,.75),(1,0,0),((0,.06),(.05,.06),(.05,.21),(.07,.21),(.07,.13,'yesil'),(.17,.13,'yesil'),(.17,.21),(.19,.21),(.19,.0)),'gri',18,False);ku((3.58,2.3,1.5),(.14,.24,.34),'gri');tor((3.65,2.3,1.56),(1,0,0),((0,.085),(.06,.085),(.10,.05),(.11,0)),'alu',12,False);bo((3.55,2.3,1.67),(3.55,2.3,H),.018,'gri',6)
print('ev',say());yaz_('SM_FC_Ev')
# ================ BAHÇE YOLU, KALDIRIM, SOKAK: 24 m, ev ekseninde (x -12..12). Bahçe -0,15; kaldırım y -8,1..-6,6; çim şeridi; bordür -9,4; asfalt -9,7..-16,7
def tas(x0,x1,y0,y1,z,cat=None,h=.10):
    t='kald1' if (rg.random()<.16 if cat is None else cat) else 'kald0';e=.007;dz=rg.uniform(-.006,.006);a,b,c_,d_=x0+e,x1-e,y0+e,y1-e;U_=[(0,1),(1,1),(1,0),(0,0)];r_=int(rg.integers(4));U_=U_[r_:]+U_[:r_];T_=[rg.uniform(-.004,.004) for _ in range(4)]
    P=[(a,c_,z+dz+T_[0]),(b,c_,z+dz+T_[1]),(b,d_,z+dz+T_[2]),(a,d_,z+dz+T_[3])];q(P,[bol(t,*w) for w in U_]);[q([(P[i][0],P[i][1],z-h),(P[(i+1)%4][0],P[(i+1)%4][1],z-h),P[(i+1)%4],P[i]],[bol('gri',*w) for w in((0,1),(1,1),(1,0),(0,0))]) for i in range(4)]
KZ=-.11
for i in range(16): tas(-12+i*1.5,-10.5+i*1.5,-8.1,-6.6,KZ)
for i in range(5): tas(-2.35,-1.05,-1.12-(i+1)*1.096,-1.12-i*1.096,KZ+.005,0)      # evin yolu
for i in range(4):                                                                 # araba yolu: iki beton şerit
    for x in(4.55,6.35): tas(x-.38,x+.38,-1.2-(i+1)*1.35,-1.2-i*1.35,KZ+.003,0)
for x in(4.55,6.35): tas(x-.75,x+.75,-9.4,-8.1,KZ-.02,0)
def bord(x0,x1,z,yol=False):
    n=max(1,round((x1-x0)/3.))
    for i in range(n):
        a,b=x0+(x1-x0)*i/n+.004,x0+(x1-x0)*(i+1)/n-.004;zt=z;R=[(-9.40,zt),(-9.55,zt),(-9.60,zt-.03),(-9.64,-.29),(-10.10,-.27)]
        for (ya,za),(yb,zb) in zip(R,R[1:]): q([(a,yb,zb),(b,yb,zb),(b,ya,za),(a,ya,za)],[bol('beton',*w) for w in((0,1),(1,1),(1,.7),(0,.7))])
bord(-12,3.6,KZ);bord(3.6,7.3,-.25);bord(7.3,12,KZ)
n=12
for i in range(n):                                                                 # asfalt: ortası bombeli
    for j in range(4): ya,yb=-10.10-j*1.65,-10.10-(j+1)*1.65;zz=lambda y:-.275+.07*(1-((y+13.4)/3.3)**2);a,b=-12+i*2,-10+i*2;r_=(i*7+j*3)%4;U_=[(0,1),(1,1),(1,0),(0,0)];q([(a,yb,zz(yb)),(b,yb,zz(yb)),(b,ya,zz(ya)),(a,ya,zz(ya))],[bol('asfalt',*w) for w in U_[r_:]+U_[:r_]])
# posta kutusu, tanıtım levhası, sokak ızgarası
bo((3.35,-8.75,-.2),(3.35,-8.75,.95),.045,'beyaz',4);ku((3.35,-8.78,1.02),(.17,.44,.13),'siva');tor((3.35,-9.0,1.085),(0,1,0),((0,.085),(.44,.085)),'siva',14);ku((3.445,-8.9,1.14),(.012,.03,.15),'mercan')
print('sokak',say());yaz_('SM_FC_Yol')
# tanıtım levhası yalnız mahallenin başında durur: ayrı model
V.clear();F.clear();U.clear();M.clear()
for x in(-10.6,-8.6): bo((x,-5.2,-.2),(x,-5.2,1.95),.04,'beyaz',8)
ku((-9.6,-5.24,1.30),(2.0,.035,1.25),'beyaz',{3:'tabela',2:'tabela'})
print('levha',say());yaz_('SM_FC_Levha')
