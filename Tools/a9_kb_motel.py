# PORT HALCYON MOTELİ, ikinci sürüm (sahibin motel yolu resmi, 26 Aralık 17:00): iki katlı, nane yeşili ve pembe sıva, delikli tuğla pano, dış merdiven, turkuaz kemerli duvarın ardında havuz; yıldızlı ve kırık oklu tabela. İlk motel git'te durur.
# -> Paket/Kasaba/SM_KB_Motel.fbx (24 x 7 m, ön yüz y=0) + SM_KB_Havuz.fbx + SM_KB_MotelTabela.fbx + T_KB_Motel.png.   python3 Tools/a9_kb_motel.py [doku|bak]
import sys
c_=open('/home/claude/aether9/Tools/a9_kb_carsi.py',encoding='utf-8').read();arg=sys.argv[:];exec(c_[c_.index("import bpy"):c_.index("# ---- boyalı tuğla")]);NX,NY=2048,2048;A=np.zeros((NY,NX,4),'uint8');A[:]=(120,126,126,200)
def siva(ad,c,x,y):                                                                  # ince taneli boyalı sıva, 3,2 x 2,8 m = 512 x 448
    h,w=448,512;t=np.float32(c[::-1])*(1+.028*g(h,w,1.)+.022*g(h,w,3)+.030*g(h,w,60))[...,None]*np.ones((h,w,3),'f');yy=np.linspace(0,1,h)[:,None];ak=np.clip(g(h,w,5,80)*.6-.35,0,1);t=t*(1-.13*(ak*(1-yy*.5))[...,None]*np.float32((1.25,1.,.8)));al=np.clip((yy-.90)*7+.25*g(h,w,9),0,1)[...,None]*.20;t=t*(1-al)+np.float32((92,112,124))*al;kp(ad,t,x,y)
siva('nane',(168,204,180),0,0);siva('pembe',(222,150,136),516,0);siva('krems',(232,212,150),1032,0);siva('turk',(104,184,176),1548-12,0)
def jaluzi(x,y):                                                                     # cam kanatlı pencere, arkada perde
    h,w=300,340;t=np.zeros((h,w,3),'f');xx=np.linspace(0,1,w)[None];pe=.55+.30*np.abs(np.sin(xx*34+.7*np.sin(xx*9)));t[:]=np.float32((186,200,208))[None,None]*pe[...,None]*.78;al=np.full((h,w),44)
    for i in range(9): a=12+i*31;t[a:a+27]=t[a:a+27]*np.linspace(1.22,.62,27)[:,None,None]+np.float32((46,40,34));t[a+27:a+31]=(70,74,76)
    for a,b,c,d in((0,0,w,12),(0,h-12,w,h),(0,0,12,h),(w-12,0,w,h),(w//2-6,0,w//2+6,h)): t[b:d,a:c]=(196,200,200);al[b:d,a:c]=130
    kp('jaluzi',t+g(h,w,1.)[...,None]*2,x,y);A[y:y+h,x:x+w,3]=al
jaluzi(0,452)
def kapi(ad,no,x,y):
    h,w=420,190;t=np.float32((156,158,62))*(1+.025*g(h,w,1.4)+.03*g(h,w,40))[...,None]*np.ones((h,w,3),'f');[cv2.rectangle(t,(22,a),(w-22,b),(128,130,48),4) for a,b in((26,190),(214,394))];cv2.circle(t,(w-20,218),8,(120,180,196),-1,cv2.LINE_AA);t[:8]*=.6;t[:,:7]=(206,214,216);t[:,-7:]=(206,214,216)
    I=Image.fromarray(np.clip(t,0,255).astype('uint8')[:,:,::-1]);ImageDraw.Draw(I).text((95,60),no,font=ImageFont.truetype(FB,40),fill=(240,234,214),anchor='mm');kp(ad,np.asarray(I)[:,:,::-1].astype('f'),x,y)
for i,n in enumerate(('101','102','103','104')): kapi('kapi%d'%i,n,344+i*194,452)
def delikli(x,y):                                                                    # delikli beton pano: yonca kesim
    n,s=6,80;h=w=n*s;yy,xx=np.mgrid[0:h,0:w].astype('f');u=(xx%s)/s-.5;v=(yy%s)/s-.5;d=np.minimum.reduce([np.hypot(u-a,v-b) for a,b in((.21,0),(-.21,0),(0,.21),(0,-.21))]);de=np.clip((.165-d)*26,0,1);ke=np.clip((np.maximum(np.abs(u),np.abs(v))-.47)*60,0,1);t=np.float32((206,220,226))*(1+.03*g(h,w,1.2))[...,None]*(1-.35*ke[...,None]);go=np.clip((.215-d)*22,0,1)*(1-de);t=t*(1-.45*go[...,None]*np.clip(.6-v,0,1)[...,None]);ic=np.float32((60,58,50))*(1.1-.5*(v+.5))[...,None];kp('delik',t*(1-de[...,None])+ic*de[...,None],x,y)
delikli(1124,1070)
def su(x,y): h,w=300,420;a=np.abs(g(h,w,16))+.5*np.abs(g(h,w,7));t=np.float32((206,190,92))*(1.02-.10*np.linspace(0,1,h)[:,None,None])+np.float32((44,52,84))*np.clip(.42-a,0,1)[...,None]*2.0;t[::30]*=.95;t[:,::30]*=.95;kp('su',t,x,y,30+40)
su(1608,452)
def pan(ad,w,h,x,y,zem,L,al=150):
    I=Image.new('RGB',(w*2,h*2),zem);d=ImageDraw.Draw(I)
    for s,cx,cy,bo,re in L: d.text((cx*w*2,cy*h*2),s,font=ImageFont.truetype(FB,bo*2),fill=re,anchor='mm',stroke_width=4,stroke_fill=tuple(int(v*.45) for v in zem))
    t=np.asarray(I.resize((w,h),Image.LANCZOS))[:,:,::-1].astype('f')*(.95+.03*g(h,w,1.2)+.05*g(h,w,40))[...,None];yy,xx=np.mgrid[0:h,0:w];ke=np.minimum(np.minimum(xx,w-xx),np.minimum(yy,h-yy));ps=np.clip((g(h,w,4)*.6+g(h,w,12)*.6-1.7+np.clip(1-ke/14.,0,1)*1.1)*1.6,0,.85)[...,None];kp(ad,t*(1-ps)+np.float32((46,72,112))*ps,x,y,al)
KR=(244,238,218);pan('t0',560,150,0,880,(24,110,120),(('TIDEWATER',.5,.52,118,KR),));pan('t1',520,190,564,880,(168,36,30),(('MOTEL',.5,.52,170,KR),));pan('t2',360,100,1088,880,(230,226,212),(('-  POOL  -',.5,.52,72,(26,66,104)),));pan('t3',360,90,1088,984,(230,226,212),(('TV  -  AIR COND',.5,.52,54,(26,66,104)),));pan('t4',360,80,1452,880,(168,36,30),(('VACANCY',.5,.52,58,KR),),30);pan('t5',360,90,1452,964,(232,212,150),(('OFFICE',.5,.52,62,(40,74,70)),))
def cizgi(ad,a,b,x,y): h,w=160,320;xx=np.arange(w);c=((xx//40)%2==0)[None,:,None];t=np.where(c,np.float32(a[::-1]),np.float32(b[::-1]))*np.linspace(1.06,.86,h)[:,None,None]*(1+.03*g(h,w,1.5))[...,None];kp(ad,t,x,y)
cizgi('sem0',(236,190,96),(240,234,214),0,1084);cizgi('sem1',(48,146,128),(240,234,214),324,1084)
for i,(ad,c,a) in enumerate((('beyaz',(232,230,220),190),('celik',(168,172,172),120),('beton',(176,170,156),220),('zift',(172,170,162),230),('turkuaz',(48,140,142),170),('altin',(206,158,52),140),('kirmizi',(170,36,30),150),('koyu',(46,48,48),160),('lamba',(255,220,160),30),('turuncu',(222,132,60),190),('havlu',(90,150,196),220))): x,y=(i%10)*112,1300+(i//10)*112;A[y:y+108,x:x+108,:3]=(np.float32(c[::-1])*(1+.04*g(108,108,2)+.04*g(108,108,16))[...,None]).clip(0,255);A[y:y+108,x:x+108,3]=a;Y[ad]=(x,y,108,108)
cv2.imwrite(K+'T_KB_Motel.png',A)
if 'doku' in arg: cv2.imwrite('/tmp/x/mo_d.jpg',cv2.resize(A[:1530,:,:3],(1400,1046),interpolation=cv2.INTER_AREA));sys.exit()
m_=c_[c_.index("MT=['KB_Carsi']"):c_.index("def dukkan(")].replace('KB_Carsi','KB_Motel').replace("BX,BZ=3.2,1.8","BX,BZ=3.2,2.8");exec(m_);exec(c_[c_.index("exec(open('/home/claude/aether9/Tools/a9_sl_alet.py'"):c_.index("def panel(")]);say=lambda:sum(len(f)-2 for f in F)
D4=((0,1),(1,1),(1,0),(0,0));yuz=lambda ad,x0,x1,z0,z1,y:q([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],[bol(ad,*t) for t in D4])
W=12.;D_=7.;KZ=2.85;ZT=5.75;XM=-6.4                                                  # XM: soldaki nane blok ile pembe kanadın sınırı
# ---- nane blok (sokağa doğru çıkık): pencereler ve delikli pano
o0=[(-10.6,-8.9,.95,2.15),(-10.6,-8.9,3.80,5.0)];duvar('nane',-W,XM,0,ZT,o0,-2.2)
for d in o0: yuz('jaluzi',*d,-2.08);oy=[ku(((d[0]+d[1])/2,-2.22,d[2]-.05),(d[1]-d[0]+.2,.16,.09),'beyaz')];[ku((d[0]-.24 if s<0 else d[1]+.24,-2.23,(d[2]+d[3])/2),(.36,.04,1.26),'beyaz') for s in(-1,1)]
for z0 in(.25,3.05): yuz('delik',-8.25,-6.75,z0,z0+2.3,-2.215)
dose('nane',(-W,D_,0),(0,-1,0),(0,0,1),D_+2.2,ZT,BX,BZ);dose('nane',(XM,-2.2,0),(0,1,0),(0,0,1),2.2,ZT,BX,BZ);dose('nane',(W,D_,0),(-1,0,0),(0,0,1),2*W,ZT,BX,BZ);dose('pembe',(W,0,0),(0,1,0),(0,0,1),D_,ZT,BX,BZ)
# ---- pembe kanat: her katta dört oda
OD=[];
for k in range(4):
    c=-4.2+4.35*k
    for zz in(0,KZ): OD+=[('kapi%d'%k,c-1.35,c-.45,zz+.02,zz+2.12),('jaluzi',c+.05,c+1.45,zz+.95,zz+2.12)]
duvar('pembe',XM,W,0,ZT,[d[1:] for d in OD])
for ad,*d in OD: yuz(ad,*d,.09);oyuk(d,.09,'beyaz');ad=='jaluzi' and ku(((d[0]+d[1])/2,-.04,d[2]-.05),(d[1]-d[0]+.16,.14,.08),'beyaz')
for k in range(4):
    for zz in(0,KZ): ku((-5.72+4.35*k,-.05,zz+1.95),(.12,.10,.18),'koyu');ku((-5.72+4.35*k,-.10,zz+1.93),(.08,.02,.10),'lamba')
# ---- üst yürüyüş yolu, korkuluk, direkler, düz geniş saçak
ku(((XM+W)/2,-.75,KZ-.10),(W-XM,1.5,.18),'beyaz');q([(XM,-1.5,KZ-.008),(W,-1.5,KZ-.008),(W,0,KZ-.008),(XM,0,KZ-.008)],[bol('beton',*t) for t in D4])
x0k=XM+2.5                                                                            # merdiven boşluğu solda
for z in(KZ+.12,KZ+1.0): boru([(x0k,-1.46,z),(W-.04,-1.46,z),(W-.04,0,z)],.022,'turkuaz',5)
for i in range(int((W-x0k)/.24)): x=x0k+.12+i*.24;q([(x-.009,-1.46,KZ+.12),(x+.009,-1.46,KZ+.12),(x+.009,-1.46,KZ+1.0),(x-.009,-1.46,KZ+1.0)],[bol('turkuaz',*t) for t in D4])
for x in(-1.9,2.4,6.8,W-.08): tor((x,-1.42,0),(0,0,1),[(0,.05),(ZT-.1,.05)],'beyaz',8)
ku((0,2.0,ZT+.09),(2*W+1.2,D_+4.5+.8,.22),'beyaz');q([(-W-.6,-1.05-1.6,ZT+.205),(W+.6,-1.05-1.6,ZT+.205),(W+.6,D_+.6,ZT+.205),(-W-.6,D_+.6,ZT+.205)],[bol('zift',*t) for t in D4])
[ku((x,3.6,ZT+.5),(1.1,.9,.6),'celik') for x in(-3.,5.)]
for i in range(15): t=(i+.5)/15;ku((XM+.25+2.2*t,-2.05,KZ*(i+1)/15-.03),(.30,1.0,.05),'beton')      # dış merdiven, sokağa paralel
for y in(-2.55,-1.56): boru([(XM+.2,y,.02),(XM+2.5,y,KZ-.05)],.035,'turkuaz',5);boru([(XM+.15,y,.95),(XM+2.5,y,KZ+.95)],.020,'turkuaz',5);[boru([(XM+.3+.32*i,y,.05+KZ*(.32*i+.05)/2.3),(XM+.3+.32*i,y,.98+KZ*(.32*i+.05)/2.3)],.010,'turkuaz',4) for i in range(7)]
kap=lambda x0,x1,y0,y1,z,ad:q([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[bol(ad,*t) for t in D4])
ku((0,-1.5,.04),(2*W,3.0,.10),'beton');duztab_=lambda ad,x,z,w,h,y:yuz(ad,x-w/2,x+w/2,z,z+h,y);duztab_('t5',-9.7,2.45,1.3,.34,-2.225)
print('motel',say());yaz_('SM_KB_Motel')
# ================ HAVUZ VE KEMERLİ DUVAR: 11 x 6,4 m, kasabaya bakan yüz y=0 (motelin sağ önü)
def kemer(x0,x1,H,ys,d=.28):                                                         # iki kemerli sıva duvar
    n=14;C=[]
    for k in range(3): a=x0+.45+k*(x1-x0-.3)/3;b=a+(x1-x0-.3)/3-.45;C.append((a,b))
    for s,y in((-1,ys),(1,ys+d)):
        def Q(P): q(P if s<0 else P[::-1],[bol('turk',(p[0]-x0)/(x1-x0)*1.0,1-p[2]/H) for p in(P if s<0 else P[::-1])])
        ks=[x0]+[v for c in C for v in c]+[x1]
        for i in range(0,len(ks),2): Q([(ks[i],y,0),(ks[i+1],y,0),(ks[i+1],y,H),(ks[i],y,H)])
        for a,b in C:
            r=(b-a)/2;m=(a+b)/2;zk=H-.45-r*.62
            for i in range(n): t0,t1=math.pi*(1-i/n),math.pi*(1-(i+1)/n);p0,p1=(m+r*math.cos(t0),zk+r*.62*math.sin(t0)),(m+r*math.cos(t1),zk+r*.62*math.sin(t1));Q([(p0[0],y,p0[1]),(p1[0],y,p1[1]),(p1[0],y,H),(p0[0],y,H)])
    for a,b in C:
        r=(b-a)/2;m=(a+b)/2;zk=H-.45-r*.62;P=[(a,0)]+[(m+r*math.cos(math.pi*(1-i/n)),zk+r*.62*math.sin(math.pi*(1-i/n))) for i in range(n+1)]+[(b,0)]
        for (u,v),(w,z) in zip(P,P[1:]): q([(u,ys,v),(u,ys+d,v),(w,ys+d,z),(w,ys,z)],[bol('turk',*t) for t in((0,1),(.1,1),(.1,.8),(0,.8))])
    ku(((x0+x1)/2,ys+d/2,H+.03),(x1-x0+.1,d+.12,.09),'beyaz')
kemer(-5.5,5.5,2.65,0.);q([(-5.5,.28,.02),(5.5,.28,.02),(5.5,6.4,.02),(-5.5,6.4,.02)],[bol('beton',*t) for t in D4])
hx=[(3.6*math.copysign(abs(math.cos(a))**.7,math.cos(a)),3.5+1.75*math.copysign(abs(math.sin(a))**.7,math.sin(a))) for a in np.linspace(0,2*math.pi,33)[:-1]];q([(x,y,.045) for x,y in hx],[bol('su',.5+x/7.4,.5-(y-3.5)/3.7) for x,y in hx])
for (a,b),(c,d) in zip(hx,hx[1:]+hx[:1]): k=lambda x,y:(x*1.08,3.5+(y-3.5)*1.14);e,f=k(a,b),k(c,d);q([(a,b,.05),(c,d,.05),(f[0],f[1],.085),(e[0],e[1],.085)][::-1],[bol('beyaz',*t) for t in D4])
def semsiye(x,y,ad):
    tor((x,y,0),(0,0,1),[(0,.22),(.05,.22),(.06,.02),(2.2,.02)],'beyaz',8);n=8
    for i in range(n): a,b=2*math.pi*i/n,2*math.pi*(i+1)/n;P=[(x+1.25*math.cos(a),y+1.25*math.sin(a),1.95),(x+1.25*math.cos(b),y+1.25*math.sin(b),1.95),(x,y,2.42)];u=[bol(ad,(i%4)*.25+.01,.9),bol(ad,(i%4)*.25+.24,.9),bol(ad,(i%4)*.25+.12,.05)];q(P,u);q(P[::-1],u[::-1]);q([(P[0][0],P[0][1],1.80),(P[1][0],P[1][1],1.80),P[1],P[0]],[bol(ad,(i%4)*.25+.01,1),bol(ad,(i%4)*.25+.24,1),bol(ad,(i%4)*.25+.24,.85),bol(ad,(i%4)*.25+.01,.85)])
    tor((x,y,.70),(0,0,1),[(0,.42),(.03,.44),(.04,0)],'beyaz',14)
semsiye(-4.3,1.7,'sem0');semsiye(4.4,1.8,'sem1')
def sezlong(x,y,a,ad):
    n=len(V)
    for s in(-.28,.28): boru([(s,-.9,.32),(s,.35,.32),(s,.85,.78)],.014,'beyaz',5);[boru([(s,t,.32),(s,t,.03)],.012,'beyaz',4) for t in(-.75,.3)]
    for A_,B_ in(((-.9,.34),(.35,.34)),((.35,.34),(.85,.80))): P=[(-.27,A_[0],A_[1]),(.27,A_[0],A_[1]),(.27,B_[0],B_[1]),(-.27,B_[0],B_[1])];q(P,[bol(ad,*t) for t in D4]);P=[(a,b,c-.012) for a,b,c in P];q(P[::-1],[bol(ad,*t) for t in D4])
    c,s=math.cos(a),math.sin(a);V[n:]=[(x+p[0]*c-p[1]*s,y+p[0]*s+p[1]*c,p[2]) for p in V[n:]]
sezlong(-2.6,1.05,.2,'turuncu');sezlong(-1.5,1.05,-.1,'turuncu');sezlong(2.3,1.05,.1,'havlu');sezlong(4.9,4.6,1.7,'turuncu');sezlong(-4.9,4.9,-1.6,'havlu')
for s in(-.25,.25): boru([(3.75,3.5+s,.02),(3.75,3.5+s,.85),(3.45,3.5+s,.95),(3.2,3.5+s,.5),(3.2,3.5+s,.05)],.02,'celik',6)
print('havuz',say());yaz_('SM_KB_Havuz')
# ================ TABELA: kırık turkuaz ok, altın yıldız, dört pano (yola dik, iki yüzü de okunur; x boyunca panolar y'de)
def pano(ad,w,h,yc,z,kal=.18):
    for s in(-1,1): P=[(s*kal,yc-s*w/2*-1.*-1.,z),(s*kal,yc+s*w/2,z),(s*kal,yc+s*w/2,z+h),(s*kal,yc-s*w/2,z+h)];q(P,[bol(ad,*t) for t in D4])
    ku((0,yc,z+h/2),(kal*2-.01,w+.05,h+.05),'celik')
def ok(P,k=.17):                                                                     # kalın kırık çerçeve, kenarında ampuller
    for (a,b),(c,d) in zip(P,P[1:]+P[:1]):
        L=math.hypot(c-a,d-b);n=len(V);ku((0,L/2,0),(.30,L+.30,.34),'turkuaz');t=math.atan2(d-b,c-a);V[n:]=[(p[0],a+p[1]*math.cos(t)-p[2]*math.sin(t),b+p[1]*math.sin(t)+p[2]*math.cos(t)) for p in V[n:]]
        for i in range(int(L/.26)): u=(i+.5)/int(L/.26);[tor((s*.15,a+(c-a)*u,b+(d-b)*u),(s,0,0),[(0,.035),(.03,.036),(.055,0)],'lamba',5) for s in(-1,1)]
ok([(-1.35,8.6),(1.15,7.15),(.35,3.3)]);
for y in(-.15,.35): tor((0,y,0),(0,0,1),[(0,.11),(7.2,.085)],'beyaz',8)
pano('t0',3.0,.80,-.05,6.05);pano('t1',2.6,.95,-.05,5.02);pano('t2',1.7,.47,-.05,4.42);pano('t3',1.7,.42,-.05,3.92);pano('t4',1.5,.34,-.05,3.52)
boru([(0,.95,7.3),(0,.95,8.5)],.03,'celik',6)
for i in range(8):                                                                   # sekiz kollu yıldız
    a=math.pi*i/4;r=(.62,.40)[i%2];c,s=math.cos(a),math.sin(a);e=(-s*.07,c*.07)
    for x in(-1,1): P=[(x*.09,.95,8.75),(0,.95+c*.12+e[0],8.75+s*.12+e[1]),(0,.95+c*r,8.75+s*r)],[(x*.09,.95,8.75),(0,.95+c*r,8.75+s*r),(0,.95+c*.12-e[0],8.75+s*.12-e[1])];[q(p if x>0 else p[::-1],[bol('altin',.5,.5)]*3) for p in P]
print('tabela',say());yaz_('SM_KB_MotelTabela')
if 'bak' in arg:
    b_=c_[c_.index("    sc=bpy.context.scene;m=bpy"):c_.index("    for i,(P,yaw,pi_)")].replace("T_KB_Carsi","T_KB_Motel").replace("(('CarsiA',0),('CarsiB',19.05),('CarsiC',32.4))","(('Motel',0),('Havuz',0),('MotelTabela',0))").replace("o.location.x=px","o.location=dict(Motel=(0,0,0),Havuz=(6.2,-8.4,0),MotelTabela=(-.6,-8.2,0))[ad]");import textwrap;exec(textwrap.dedent(b_))
    for i,(P,yaw,pi_) in enumerate((((-13.,-19.,1.7),-32,6),((6.,-14.5,1.7),4,2))): q_.location=P;q_.rotation_euler=(math.radians(90+pi_),0,math.radians(yaw));sc.render.filepath='/tmp/x/mo%d.png'%i;bpy.ops.render.render(write_still=True);J.append(cv2.imread('/tmp/x/mo%d.png'%i))
    cv2.imwrite('/tmp/x/mo.jpg',np.vstack(J))
