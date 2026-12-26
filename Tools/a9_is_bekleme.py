# BEKLEME SALONU, Port Halcyon istasyonu (sahibin paftası demiryolu/03): gişe, terrazzo, çift yönlü sıra, vantilatör, sarkıt lamba, harita, askı, su çeşmesi -> Paket/Istasyon/T_IS_Esya.png + /tmp/t/is.blend; kanat ayrı: SM_IS_Kanat
#   python3 Tools/a9_is_bekleme.py;  python3 Tools/a9_oda_pisir.py is pisir
# Oda 12,0 x 7,4 x 4,0 m; x hat boyunca, -y peron, +y sokak. Pencere ve kapı camları gerçek açıklıktır: dışarıda peron ve tren görünür.
import sys,os,json;sys.argv=['x','hic']
kit_=open('/home/claude/aether9/Tools/a9_dm_e8.py',encoding='utf-8').read();exec(kit_[:kit_.index("S=cv2.resize(")])
import bpy,bmesh
P3=cv2.imread(D_+'03_bekleme_ici.jpg');KI='/home/claude/aether9/Kaynak_Varliklar/Paket/Istasyon/';os.makedirs(KI,exist_ok=True);os.makedirs('/tmp/t',exist_ok=True)
def duz(Q,w,h): return cv2.warpPerspective(P3,cv2.getPerspectiveTransform(np.float32(Q),np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_CUBIC)
qa=lambda *P:[(x/2.4,y/2.4+60) for x,y in P];qb=lambda *P:[(x/2+500,y/2+420) for x,y in P];q5=lambda *P:[(x*.896,y*.896) for x,y in P]
F2=[f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'DejaVuSansCondensed-Bold.' in f or 'DejaVuSerif-Bold.' in f];FC=[f for f in F2 if 'Serif' not in f][0];FS=[f for f in F2 if 'DejaVuSerif-Bold' in f][0]
def yazi(t,s_,x,y,b,renk,font=FC):
    im=Image.fromarray(np.zeros(t.shape[:2],np.uint8));ImageDraw.Draw(im).text((x,y),s_,font=ImageFont.truetype(font,b),fill=255,anchor='mm');m=np.array(im).astype('f')[...,None]/255.;t[:]=np.clip(t*(1-m)+np.float32(renk)*m,0,255)
s=bas('IS',4096);[s.renk(*z) for z in(('demir',(44,40,38),130),('pirinc',(150,116,58),90),('koyu',(70,40,26),110),('siva',(206,196,172),235),('tavan',(222,214,194),240),('porselen',(222,216,200),60),('isik',(255,232,190),20),('kapi',(52,74,64),130),('supur',(64,38,26),130))]
gi=duz(qa((300,80),(828,100),(832,640),(300,692)),1500,1580).astype('f');yazi(gi,'',10,10,20,(0,0,0));s.koy('gise',np.clip(gi*np.float32((.90,.97,1.03)),0,255),0,0,110)
te=duz(q5((750,143),(977,222),(750,342),(523,222)),1000,1000).astype('f');dus=cv2.GaussianBlur(te,(0,0),120);te=te/dus*dus.mean((0,1));s.koy('zemin',np.clip(te,0,255),1504,0,70)
pan=duz(qa((356,503),(462,501),(463,606),(356,612)),420,560);s.koy('lambri',pan,2508,0,115)
s.koy('tahta',duz(q5((1106,170),(1366,148),(1366,160),(1106,184)),1200,90),2508,564,120);s.koy('oturak',duz(q5((1150,280),(1420,235),(1424,241),(1152,290)),1200,90),2508,658,120)
h_=duz(qb((68,35),(620,70),(620,503),(68,537)),1500,1200).astype('f')
kag=cv2.GaussianBlur(h_[520:560,250:700],(0,0),9).mean((0,1));bo=h_[455:700,230:740]*0+kag+rg.normal(0,2.5,(245,510,3));m_=cv2.GaussianBlur(np.pad(np.ones((205,470),np.float32),((20,20),(20,20))),(0,0),8)[...,None];h_[455:700,230:740]=h_[455:700,230:740]*(1-m_)+bo*m_
yazi(h_,'HALCYON EAST COAST',485,520,40,(44,40,38));yazi(h_,'RAILWAY',485,570,40,(44,40,38));yazi(h_,'PORT HALCYON AND CONNECTIONS',485,622,21,(44,40,38));yazi(h_,'1968',485,656,21,(44,40,38));s.koy('harita',np.clip(h_,0,255),0,1584,90)
sv=np.float32((172,196,206))*(1+.018*cv2.resize(rg.normal(0,1,(9,9)).astype('f'),(900,900),interpolation=cv2.INTER_CUBIC)+.012*cv2.GaussianBlur(rg.normal(0,1,(900,900)).astype('f'),(0,0),2)*6)[...,None];s.koy('duvar',sv,1504,1004,235)
s.koy('levha',np.full((160,900,3),(40,44,40),'f'),2508,752,120)
for i,(t_,ad_) in enumerate((('TO TRAINS','l_tren'),('STREET','l_sokak'))): t=np.full((170,760,3),(44,56,46),np.float32)+rg.normal(0,1.5,(170,760,3));cv2.rectangle(t,(8,8),(752,162),(110,160,176),4);yazi(t,t_,380,88,92,(190,214,222));s.koy(ad_,np.clip(t,0,255),2508,920+174*i,110)
HX,HY,HZ=6.0,3.7,4.0;LM=1.08
def tel_(P,r,ad='demir',n=6): s.boru(P,r,ad,n)
yy=lambda ad:{q:ad for q in('x-','x+','y-','y+','z-','z+')}
# zemin: 1,2 m'lik karo; tavan ve kirişler
for i in range(10):
    for j in range(7): x,y=-HX+1.2*i,-HY+1.2*j;b=min(y+1.2,HY);v=(b-y)/1.2;s.q([(x,y,0),(x+1.2,y,0),(x+1.2,b,0),(x,b,0)],[s.u('zemin',*z) for z in((.0,1),(1,1),(1,1-v),(0,1-v))])
for i in range(6): x=-HX+2*i;s.q([(x,HY,HZ),(x+2,HY,HZ),(x+2,-HY,HZ),(x,-HY,HZ)],[s.u('tavan',*z) for z in((0,0),(1,0),(1,1),(0,1))]);kutu(s,(x-.09,-HY,HZ-.24),(x+.09,HY,HZ),{},'koyu')
def yuz(P0,ux,n,a,b,z0,z1):
    """duvar parçası: altı lambri, üstü sıva; P0(x) duvar boyunca, n içeri"""
    def d(x0,x1,z0,z1,ad,u0,v0,u1,v1): Q=[P0(x0,z0),P0(x1,z0),P0(x1,z1),P0(x0,z1)];s.q(Q[::n],[s.u(ad,*z) for z in((u0,v1),(u1,v1),(u1,v0),(u0,v0))][::n])
    if z0<LM:
        k=max(1,round((b-a)/.81));w=(b-a)/k
        for i in range(k): d(a+w*i,a+w*i+w,z0,min(z1,LM),'lambri',0,0,1,1)
    if z1>LM:
        k=max(1,math.ceil((b-a)/3));w=(b-a)/k
        for i in range(k): x=a+w*i;f=(x+HX)/3%1*0;d(x,x+w,max(z0,LM),z1,'duvar',f,1-(z1)/4.2,f+w/3.01,1-(max(z0,LM))/4.2)
def duvar(P0,n,L,ac,kal):
    """ac: (x0,x1,z0,z1); kal(x,z,d): duvarın kalınlığı içindeki nokta"""
    X=sorted({-L,L}|{v for q in ac for v in q[:2]})
    for a,b in zip(X,X[1:]):
        o=[q for q in ac if q[0]<=a+1e-6 and q[1]>=b-1e-6]
        if not o: yuz(P0,0,n,a,b,0,HZ);continue
        q=o[0]
        if q[2]>0: yuz(P0,0,n,a,b,0,q[2])
        yuz(P0,0,n,a,b,q[3],HZ)
        for x,t in((q[0],1),(q[1],-1)): Q=[kal(x,q[2],0),kal(x,q[2],.28),kal(x,q[3],.28),kal(x,q[3],0)];s.q(Q[::t*n],[s.u('siva',*z) for z in((0,1),(1,1),(1,0),(0,0))])
        Q=[kal(q[0],q[3],0),kal(q[0],q[3],.28),kal(q[1],q[3],.28),kal(q[1],q[3],0)];s.q(Q[::n],[s.u('siva',*z) for z in((0,1),(0,0),(1,0),(1,1))])
        if q[2]>0: Q=[kal(q[0],q[2],-.05),kal(q[1],q[2],-.05),kal(q[1],q[2],.28),kal(q[0],q[2],.28)];s.q(Q[::n],[s.u('koyu',*z) for z in((0,1),(1,1),(1,0),(0,0))])
def dograma(q,Y,yon,kapi_=False,levha=None):
    a,b,z0,z1=q;yk=lambda y0,y1:(min(Y+yon*y0,Y+yon*y1),max(Y+yon*y0,Y+yon*y1));ad='kapi' if kapi_ else 'koyu'
    def k(x0,x1,z_0,z_1,y0=.10,y1=.17,ad=ad): A,B=yk(y0,y1);kutu(s,(x0,A,z_0),(x1,B,z_1),{},ad)
    k(a,a+.07,z0,z1);k(b-.07,b,z0,z1);k(a,b,z1-.07,z1)
    if kapi_:
        zt=z0+2.15;k(a,b,zt,zt+.08);m=(a+b)/2;k(m-.05,m+.05,z0,zt);k(m-.02,m+.02,zt,z1)
        for x0,x1 in((a+.07,m-.05),(m+.05,b-.07)):
            k(x0,x0+.10,z0,zt);k(x1-.10,x1,z0,zt);k(x0,x1,z0,z0+.90,.12,.15);k(x0,x1,z0+.86,z0+.98);k(x0,x1,zt-.12,zt);k(x0,x1,z0,z0+.20,.085,.10,'pirinc')
        for x in(m-.10,m+.10): A=Y+yon*.06;tel_([(x,Y+yon*.10,z0+.98),(x,A,z0+1.0),(x,A,z0+1.24),(x,Y+yon*.10,z0+1.26)],.011,'pirinc')
    else:
        k(a,b,z0,z0+.07);m=(z0+z1)/2;k(a,b,m-.03,m+.03,.09,.17);[k(x-.014,x+.014,z0,z1,.12,.15) for x in(a+(b-a)/3,a+(b-a)*2/3)]
    for x0,x1,z_0,z_1 in((a-.13,a,z0,z1+.13),(b,b+.13,z0,z1+.13),(a-.17,b+.17,z1,z1+.15)): k(x0,x1,z_0,z_1,-.035,.0,'koyu')
    if levha: A,B=yk(-.05,-.01);kutu(s,((a+b)/2-.42,A,z1+.20),((a+b)/2+.42,B,z1+.39),{('y+' if yon<0 else 'y-'):levha},'koyu')
PER=[(.6,2.2,0,2.9),(-5.2,-3.6,.95,2.9),(-2.6,-1.0,.95,2.9),(3.4,5.0,.95,2.9)];SOK=[(-.8,.8,0,2.9),(-5.0,-3.4,.95,2.9),(3.4,5.0,.95,2.9)]
duvar(lambda x,z:(x,-HY,z),-1,HX,PER,lambda x,z,d:(x,-HY-d,z));duvar(lambda x,z:(x,HY,z),1,HX,SOK,lambda x,z,d:(x,HY+d,z))
duvar(lambda y,z:(-HX,y,z),1,HY,[],None);duvar(lambda y,z:(HX,y,z),-1,HY,[],None)
for i,q in enumerate(PER): dograma(q,-HY,-1,i==0,'l_tren' if i==0 else None)
for i,q in enumerate(SOK): dograma(q,HY,1,i==0,'l_sokak' if i==0 else None)
def serit(a,b,z0,z1,d,ad):                                                # süpürgelik ve lambri başlığı; kapılarda kesilir
    for Y,n,K_ in((-HY,1,[PER[0]]),(HY,-1,[SOK[0]])):
        X=[-HX]+[v+t*.13 for q in K_ for v,t in((q[0],-1),(q[1],1))]+[HX]
        for i in range(0,len(X),2): y0,y1=sorted((Y,Y+n*d));kutu(s,(X[i],y0,z0),(X[i+1],y1,z1),{},ad)
    for Xx,n in((-HX,1),(HX,-1)): x0,x1=sorted((Xx,Xx+n*d));kutu(s,(x0,-HY,z0),(x1,HY,z1),{},ad)
serit(0,0,0,.17,.03,'supur');serit(0,0,HZ-.16,HZ,.06,'koyu')
for Y,n,ac in((-HY,1,PER),(HY,-1,SOK)):
    X=[-HX]+[v for q in sorted(ac) for v in(q[0]-.17,q[1]+.17)]+[HX]
    for i in range(0,len(X),2): y0,y1=sorted((Y,Y+n*.05));kutu(s,(X[i],y0,LM-.02),(X[i+1],y1,LM+.05),{},'koyu')
for Xx,n in((-HX,1),(HX,-1)): x0,x1=sorted((Xx,Xx+n*.05));kutu(s,(x0,-HY,LM-.02),(x1,HY,LM+.05),{},'koyu')
# gişe: -x duvarında, yüzü +x
W,H=2.70,2.84;X=-HX+.34;GY=0.;s.q([(X,GY-W/2,0),(X,GY+W/2,0),(X,GY+W/2,H),(X,GY-W/2,H)],[s.u('gise',*z) for z in((0,1),(1,1),(1,0),(0,0))]) if 0 else s.q([(X,GY-W/2,0),(X,GY+W/2,0),(X,GY+W/2,H),(X,GY-W/2,H)],[s.u('gise',*z) for z in((0,1),(1,1),(1,0),(0,0))])
for y in(-W/2,W/2): kutu(s,(-HX,min(GY+y,GY+y*1.002)-.002,0),(X,max(GY+y,GY+y*1.002)+.002,H),{'y-':'lambri','y+':'lambri'},'koyu')
kutu(s,(-HX,GY-W/2-.10,H-.02),(X+.14,GY+W/2+.10,H+.10),{},'koyu');kutu(s,(-HX,GY-W/2-.05,H-.12),(X+.07,GY+W/2+.05,H-.02),{},'koyu');zb=1.055;kutu(s,(X-.01,GY-W/2-.06,zb),(X+.30,GY+W/2+.06,zb+.055),{'z+':('oturak',.02,.1,.98,.9)},'koyu')
for y in(-1.17,-.40,.40,1.17): kutu(s,(X,GY+y-.045,zb-.10),(X+.24,GY+y+.045,zb),{},'koyu');kutu(s,(X,GY+y-.045,zb-.28),(X+.09,GY+y+.045,zb-.10),{},'koyu')
for y in(-1.24,-.50,.50,1.24): kutu(s,(X,GY+y-.055,zb+.055),(X+.045,GY+y+.055,H-.50),{},'koyu')
def sira(x,y):                                                            # çift yönlü sıra, boyu y ekseninde
    L=1.18
    for t in(-1,1):
        for j in range(8):
            z=.50+j*.074;d=.10+.115*(1-j/7.);xa,xb=sorted((x+t*d,x+t*(d+.024)));kutu(s,(xa,y-L,z),(xb,y+L,z+.066),{('x+' if t>0 else 'x-'):('tahta',.02,.05,.98,.95)},'koyu')
        for j in range(5): d=.24+.088*j;xa,xb=sorted((x+t*d,x+t*(d+.080)));z=.425+.006*j;kutu(s,(xa,y-L,z),(xb,y+L,z+.028),{'z+':('oturak',.02,.05,.98,.95),('x+' if t>0 else 'x-'):'koyu'},'koyu')
        for yy_ in(-L+.05,0,L-.05):
            tel_([(x+t*.62,y+yy_,.01),(x+t*.58,y+yy_,.14),(x+t*.50,y+yy_,.30),(x+t*.60,y+yy_,.41)],.021);tel_([(x+t*.22,y+yy_,.41),(x+t*.62,y+yy_,.42)],.018);tel_([(x+t*.50,y+yy_,.30),(x+t*.30,y+yy_,.20),(x+t*.05,y+yy_,.30)],.016);kutu(s,(min(x+t*.55,x+t*.69),y+yy_-.05,0),(max(x+t*.55,x+t*.69),y+yy_+.05,.018),{},'demir')
            tel_([(x+t*.18,y+yy_,.70),(x+t*.42,y+yy_,.70),(x+t*.58,y+yy_,.665),(x+t*.63,y+yy_,.60)],.022,'koyu',8);tel_([(x+t*.56,y+yy_,.66),(x+t*.60,y+yy_,.54),(x+t*.56,y+yy_,.43)],.015)
    kutu(s,(x-.13,y-L-.02,1.085),(x+.13,y+L+.02,1.115),{'z+':('tahta',.02,.05,.98,.95)},'koyu')
    for yy_ in(-L-.012,L+.012): kutu(s,(x-.115,y+yy_-.018,.0),(x+.115,y+yy_+.018,1.09),{},'demir')
sira(-2.7,.0);sira(3.3,.0)
def dondur_(c,r,z0,ad,n=20,ek=(0,0)):
    """(r,z) profili düşey eksen çevresinde"""
    for (r0,a),(r1,b) in zip(z0,z0[1:]):
        for i in range(n): p=lambda r,z,i:(c[0]+r*math.cos(2*math.pi*i/n),c[1]+r*math.sin(2*math.pi*i/n),z);s.q([p(r0,a,i),p(r0,a,i+1),p(r1,b,i+1),p(r1,b,i)],[s.u(ad,.3,.3),s.u(ad,.7,.3),s.u(ad,.7,.7),s.u(ad,.3,.7)])
ISK=[]
for x in(-4.1,0,4.1):
    for y in(-1.9,1.9):
        dondur_((x,y),0,[(.005,HZ-.075),(.075,HZ-.055),(.085,HZ-.01),(.085,HZ)],'pirinc',14);tel_([(x,y,HZ-.05),(x,y,3.13)],.007,'pirinc',5);[kutu(s,(x-.012,y-.012,z),(x+.012,y+.012,z+.03),{},'pirinc') for z in np.arange(3.16,HZ-.1,.06)]
        dondur_((x,y),0,[(.10,3.02),(.09,3.06),(.035,3.10),(.03,3.15),(.004,3.16)],'pirinc',16);dondur_((x,y),0,[(.002,2.74),(.06,2.75),(.14,2.80),(.175,2.88),(.165,2.96),(.105,3.015),(.002,3.016)],'isik',20);ISK.append([x,y,2.70,1.0])
YER=dict(kanat=[(-2.05,0.,3.30),(2.05,0.,3.30)])
for x,y,z in YER['kanat']: dondur_((x,y),0,[(.005,HZ-.075),(.075,HZ-.055),(.085,HZ-.01),(.085,HZ)],'pirinc',14);tel_([(x,y,HZ-.05),(x,y,z+.16)],.014,'pirinc',8);dondur_((x,y),0,[(.03,z-.13),(.075,z-.10),(.08,z-.05),(.15,z-.02),(.155,z+.05),(.12,z+.12),(.02,z+.17)],'pirinc',20)
# harita, askı, çeşme: +x duvarı, yüzü -x
X=HX;Hq=lambda y0,y1,z0,z1,d,ad:s.q([(X-d,y1,z0),(X-d,y0,z0),(X-d,y0,z1),(X-d,y1,z1)],[s.u(ad,*z) for z in((0,1),(1,1),(1,0),(0,0))])
kutu(s,(X-.045,-.82,1.36),(X,.82,2.68),{},'koyu');Hq(-.82,.82,1.36,2.68,.047,'harita')
y0,y1=1.55,3.25;kutu(s,(X-.022,y0,1.52),(X,y1,1.66),{},'koyu')
for y in(y0+.02,y1-.02): kutu(s,(X-.030,y-.045,1.46),(X,y+.045,2.02),{},'koyu');tel_([(X-.03,y,1.62),(X-.10,y,1.74),(X-.20,y,1.86),(X-.30,y,1.955)],.012,'pirinc');tel_([(X-.03,y,1.955),(X-.31,y,1.965)],.012,'pirinc')
for j in range(5): tel_([(X-.06-.06*j,y0,1.965),(X-.06-.06*j,y1,1.965)],.010,'pirinc')
for i in range(5): y=y0+.17+.34*i;tel_([(X-.02,y,1.59),(X-.07,y,1.57),(X-.10,y,1.62),(X-.115,y,1.73)],.008,'pirinc');dondur_((X-.115,y),0,[(.002,1.722),(.013,1.73),(.013,1.742),(.002,1.75)],'pirinc',8)
CY=-2.45;kutu(s,(X-.05,CY-.24,.84),(X,CY+.24,1.36),{},'porselen');n=14
prof=[(.30,.90),(.31,.86),(.29,.78),(.20,.69),(.08,.65),(.01,.645)];ic=[(.30,.90),(.27,.885),(.24,.80),(.14,.735),(.02,.73)]
for pr,t in((prof,1),(ic,-1)):
    for (r0,a),(r1,b) in zip(pr,pr[1:]):
        for i in range(n): p=lambda r,z,i:(X-.03-r*1.15*math.sin(math.pi*i/n),CY+r*math.cos(math.pi*i/n)*.95,z);Q=[p(r0,a,i),p(r0,a,i+1),p(r1,b,i+1),p(r1,b,i)];s.q(Q[::t],[s.u('porselen',.5,.5)]*4)
tel_([(X-.03,CY,1.16),(X-.11,CY,1.165),(X-.13,CY,1.145),(X-.13,CY,1.115)],.012,'pirinc',8);tel_([(X-.08,CY-.035,1.205),(X-.08,CY+.035,1.205)],.007,'pirinc');tel_([(X-.08,CY,1.165),(X-.08,CY,1.21)],.007,'pirinc')
tel_([(X-.16,CY,.65),(X-.16,CY,.50),(X-.12,CY,.45),(X-.07,CY,.48),(X-.06,CY,.56),(X-.0,CY,.58)],.020,'pirinc',8);YER['cesme']=(X-.13,CY,1.115)
A=s.A.copy();cv2.imwrite(KI+'T_IS_Esya.png',A)
def blend(V,F,U,ad,yol):
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new(ad);me.from_pydata(V,[],F);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([c for u in U for a,b in u for c in(a,1-b)]));me.materials.append(bpy.data.materials.new('M_IS_Esya'));o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o)
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bm.to_mesh(me);bm.free();[setattr(p,'use_smooth',False) for p in me.polygons];return o,me
print('kose',len(s.V),'ucgen',sum(len(f)-2 for f in s.F),YER);json.dump(YER,open('/tmp/t/is_yer.json','w'));json.dump(ISK,open('/tmp/t/is_isik.json','w'))
blend(s.V,s.F,s.U,'SM_IS_Oda','');bpy.ops.wm.save_as_mainfile(filepath='/tmp/t/is.blend')
# vantilatör kanadı: ayrı parça, ekseni z
s.V,s.F,s.U=[],[],[]
for i in range(4):
    a=math.pi/2*i;c,d=math.cos(a),math.sin(a);R=lambda x,y,z:(x*c-y*d,x*d+y*c,z)
    P=[R(.24,-.055,-.012),R(.66,-.075,-.016),R(.66,.075,.016),R(.24,.055,.012)]
    A=[(x,y,z+.005) for x,y,z in P];B=[(x,y,z-.005) for x,y,z in P];T_=[s.u('tahta',*z) for z in((0,1),(1,1),(1,0),(0,0))];s.q(A,T_);s.q(B[::-1],T_[::-1])
    for j in range(4): k=(j+1)%4;s.q([B[j],B[k],A[k],A[j]],[s.u('koyu',.5,.5)]*4)
    s.boru([R(.12,0,0),R(.27,0,0)],.016,'pirinc',6)
o,me=blend(s.V,s.F,s.U,'SM_IS_Kanat','');from mathutils import Matrix;me.transform(Matrix.Scale(100,4));o.select_set(True);bpy.ops.export_scene.fbx(filepath=KI+'SM_IS_Kanat.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',add_leaf_bones=False)
