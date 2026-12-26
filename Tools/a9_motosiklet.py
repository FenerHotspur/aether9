# 1968 motosikleti, sahibin resimlerinden (Paketler_2612/motosiklet/asil/01..08 ve zip/ içindeki 4K dört yönlü çizim) -> Paket/Dis/SM_MT_*.fbx + T_MT_Moto.png.   python3 Tools/a9_motosiklet.py [bak]
# Eksen: ön dingilin yere değdiği nokta sıfır, +X ön, +Y sol, metre. Ölçü yan çizimden: 1 piksel 1,502 mm (dingil arası 1,63 m, teker yarıçapı .336). Hareketli parçalar ayrı:
# Govde, Catal (gidonla döner), Kizak (çatal ekseninde kayar: kızaklar, ön çamurluk), OnTeker, ArkaTeker, Salincak, Mars (marş pedalı), Ayak (yan ayak). Köşe rengi R: metal payı. Marka yok.
import bpy,bmesh,math,sys,numpy as np,cv2
R='/home/claude/aether9/';KD=R+'Kaynak_Varliklar/Paket/Dis/';MR=R+'Kaynak_Varliklar/Paketler_2612/motosiklet/asil/zip/';rg=np.random.default_rng(1968)
oku=lambda n:cv2.imread(MR+n).astype('f')
P1=oku('01_motorcycle_hero_render_4k.png');P2=oku('02_motorcycle_turnaround_4k.png');P3=oku('03_motorcycle_rider_view_cockpit_4k.png');P5=oku('05_motorcycle_seat_controls_parts_kit_4k.png');P6=oku('06_motorcycle_engine_exhaust_closeup_4k.png');P7=oku('07_motorcycle_wheels_suspension_kit_4k.png');P8=oku('08_motorcycle_materials_2x2_4k.png')
S4=3840/1344.;SM=.0015023
X=lambda u:(u-1410)*SM                                                          # yan çizimin 720,720'den kesilmiş hali
Z=lambda v:(917-v)*SM
W_,H_=4096,2048;A=np.zeros((H_,W_,4),'uint8');A[:]=(60,60,60,150);Y={}
def koy(ad,t,x,y,w,h,a=120,kes=1.2):
    t=cv2.resize(t,(w,h),interpolation=cv2.INTER_AREA if w<t.shape[1] else cv2.INTER_CUBIC);t=t+(t-cv2.GaussianBlur(t,(0,0),kes))*.45;A[y:y+h,x:x+w,:3]=np.clip(t,0,255);A[y:y+h,x:x+w,3]=a if np.isscalar(a) else np.clip(cv2.resize(a.astype('f'),(w,h)),0,255);Y[ad]=(x,y,w,h)
kes=lambda P,x0,y0,x1,y1,k=S4:P[int(y0*k):int(y1*k),int(x0*k):int(x1*k)]
g=lambda h,w,s:(lambda a:a/a.std())(cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s))
# yan çizimden depo (krem ve bordo), arka plan komşu renkle dolar
def doldur(I,esik=196):
    u=I.astype('uint8');bg=((u.min(2)>esik)&((u.max(2).astype(int)-u.min(2))<14)).astype('uint8');bg=cv2.dilate(bg,np.ones((3,3),'uint8'),iterations=3);_,lb=cv2.distanceTransformWithLabels(bg,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);yy,xx=np.where(bg==0);m=np.zeros(lb.max()+1,int);m[lb[yy,xx]]=np.arange(len(yy));i=m[lb];return I[yy[i],xx[i]]
C2=P2[720:1700,720:2400]
koy('yan',doldur(C2),0,0,1680,980,120)                                            # bütün yan görünüş (kutu, vites kapağı gibi parçalar buradan)
koy('mot',doldur(kes(P6,180,95,1070,745)),1684,0,1300,950,125)                    # motorun yakın resmi
def daire(P,cx,cy,rx,ry,w,k=S4): M=np.float32([[2*rx*k/w,0,(cx-rx)*k],[0,2*ry*k/w,(cy-ry)*k]]);return cv2.warpAffine(P,M,(w,w),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP)
koy('teker',daire(P7,272,388,201,199,700),2988,0,700,700,170);koy('far',daire(P5,655,495,57,57,256),3692,0,256,256,40);koy('suzgec',daire(P6,739,229,74,74,256),3692,260,256,256,85)
ay=daire(P3,184,220,61,57,256);koy('ayna',ay,3692,520,200,200,25)
koy('bordo',kes(P8,60,150,330,262),2988,704,700,290,70);koy('deri',kes(P8,60,400,560,740),0,984,760,516,150);koy('mavi',kes(P8,700,80,1300,340),764,984,900,390,60);koy('canta',doldur(kes(P5,790,436,1000,632),180),1668,984,560,524,165)
koy('dis',np.tile(kes(P7,533,200,606,560),(1,1,1)),2232,984,200,980,205);koy('konsol',kes(P3,603,478,742,655),2436,984,400,510,90);koy('kanat',kes(P8,690,385,1330,745),2840,998,700,394,150);koy('stop',kes(P2,930,430,962,456),3544,998,150,120,60)
koy('kapak',daire(P3,791,498,34,27,200),3544,1122,200,200,60)
D_=dict(krom=((206,208,206),38),krom2=((168,172,172),78),alu=((150,154,154),112),siyah=((26,26,27),95),lastik=((30,31,33),215),kablo=((20,20,21),140),demir=((78,82,86),160),turuncu=((30,96,214),50),bordo2=((40,24,88),70),krem=((150,196,214),85))
for i,(ad,(c,al)) in enumerate(D_.items()):
    h,w=150,240;t=np.float32(c)[None,None]*(1+.035*g(h,w,12)+.025*g(h,w,1.2))[...,None];pt=np.clip((g(h,w,1.8)-2.3)*1.4,0,.7)[...,None]*(1 if ad in('krom','krom2','alu','demir') else .2);t=t*(1-pt)+np.float32((46,60,84))*pt;x,y=(i%7)*246,1512+(i//7)*156;A[y:y+h,x:x+w,:3]=np.clip(t,0,255);A[y:y+h,x:x+w,3]=np.clip(al+70*pt[...,0]+6*g(h,w,5),20,255);Y[ad]=(x,y,w,h)
METAL=dict(krom=1.,krom2=1.,alu=.92,demir=.8,mavi=.95,suzgec=.95,mot=.38,yan=.15,kapak=.9,konsol=.75,ayna=0.,kanat=.7,teker=.0)
# hız göstergesinin yüzü: 03'teki düzen (0-120 mil), ibre oyunda döner
from PIL import Image,ImageDraw,ImageFont
Fn=lambda z:ImageFont.truetype(R+'Content/Slate/Fonts/BarlowCondensed-Medium.ttf',int(z));n=1024;I_=Image.new('RGB',(n,n),(40,42,40));dr=ImageDraw.Draw(I_);c=n/2
dr.ellipse([c-270,c-270,c+270,c+270],fill=(206,186,136),outline=(120,104,70),width=6)
for i in range(61):
    a=math.radians(-135+270*i/60);u=(math.sin(a),-math.cos(a));b=i%5==0;k=.80 if b else .87;dr.line([c+u[0]*c*.93,c+u[1]*c*.93,c+u[0]*c*k,c+u[1]*c*k],fill=(222,214,186),width=9 if b else 4)
for i in range(13): a=math.radians(-135+270*i/12);dr.text((c+math.sin(a)*c*.665,c-math.cos(a)*c*.665),str(i*10),font=Fn(82),fill=(226,218,190),anchor='mm')
for y0,t in((c-130,'002943'),(c+90,'0116')): dr.rectangle([c-112,y0-30,c+112,y0+30],fill=(16,16,16));[dr.text((c-92+37*i,y0),q,font=Fn(56),fill=(232,226,206) if i<5 else (214,70,50),anchor='mm') for i,q in enumerate(t.rjust(6))]
dr.text((c,c+190),'MILES',font=Fn(44),fill=(70,60,40),anchor='mm');t=np.asarray(I_)[:,:,::-1].astype('f');t*=(1+.05*g(n,n,30)+.02*g(n,n,2))[...,None];koy('kadran',t,2436,1498,380,380,75)
cv2.imwrite(KD+'T_MT_Moto.png',A)
bol=lambda ad,a_,b_:(lambda x,y,w,h:((x+2+min(max(a_,0),1)*(w-4))/W_,1-(y+2+min(max(b_,0),1)*(h-4))/H_))(*Y[ad])
s=open(R+'Tools/a9_dv_kamyonet.py',encoding='utf-8').read();bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;PAR=[]
exec(s[s.index("def nes(ad,V,F,m):"):s.index("def kesit(ST,ad")]);exec(s[s.index("def yol(P,r_,ad"):s.index("for s in(-1,1):\n    for x in(0,-DB): yol([")])
GR='Govde'
def grup(ad): global GR;GR=ad
_nes=nes
def nes(ad,V,F,m): o=_nes(ad,V,F,m);o['grup']=GR;return o
def egri(P,n=6):                                                                  # Catmull-Rom: az noktadan yumuşak yol
    P=[np.array(p,float) for p in P];Q=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]];o=[]
    for i in range(1,len(Q)-2):
        for k in range(n): t=k/n;o.append(tuple(.5*((2*Q[i])+(Q[i+1]-Q[i-1])*t+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*t*t+(3*Q[i]-Q[i-1]-3*Q[i+1]+Q[i+2])*t**3)))
    return o+[tuple(P[-1])]
def boru(P,r,ad,n=10,k=5,rr=None):                                                # yarıçapı değişebilen eğri boru; UV: boy ve çevre
    P=[np.array(p) for p in (egri(P,k) if k>1 else P)];m=len(P);V=[];F=[];rr=rr or (lambda t:r);u=None
    for i,p in enumerate(P):
        t=P[min(i+1,m-1)]-P[max(i-1,0)];t/=np.linalg.norm(t);u=np.cross(t,(0,0,1.) if abs(t[2])<.95 else (1.,0,0)) if u is None else u-t*(u@t);u/=np.linalg.norm(u);w=np.cross(t,u);q=rr(i/(m-1));V+=[tuple(p+q*(math.cos(2*math.pi*j/n)*u+math.sin(2*math.pi*j/n)*w)) for j in range(n)]
    F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m-1) for j in range(n)]+[tuple(range(n)),tuple(range((m-1)*n,m*n))];o=nes('b',V,F,ad);o['boru']=1;return o
def eks(c,yon,P,ad,n=24):                                                         # keyfi eksende dönel parça; P: (r, eksende yer)
    c=np.array(c,float);t=np.array(yon,float);t/=np.linalg.norm(t);u=np.cross(t,(0,1.,0) if abs(t[1])<.9 else (1.,0,0));u/=np.linalg.norm(u);w=np.cross(t,u);V=[tuple(c+t*k+r*(math.cos(2*math.pi*j/n)*u+math.sin(2*math.pi*j/n)*w)) for r,k in P for j in range(n)];m=(len(P)-1)*n
    return nes('e',V,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(P)-1) for j in range(n)]+[tuple(range(n)),tuple(range(m,m+n))],ad)
T3=lambda u,v,y:(X(u),y,Z(v))
# ================= DEPO: gözyaşı biçimi; iki yanı kendi resminden
UST=((785,412),(800,397),(830,376),(870,351),(930,322),(1000,302),(1050,293),(1085,299),(1108,322),(1119,352));ALT=((785,418),(800,427),(830,434),(870,438),(930,440),(1000,443),(1050,444),(1085,438),(1108,420),(1119,388));GEN=(.030,.056,.092,.130,.170,.196,.200,.186,.150,.085)
us=lambda u:np.interp(u,[p[0] for p in UST],[p[1] for p in UST]);al=lambda u:np.interp(u,[p[0] for p in ALT],[p[1] for p in ALT]);ge=lambda u:np.interp(u,[p[0] for p in UST],GEN)
V=[];F=[];n=28;UU=[785+(1119-785)*(.5-.5*math.cos(math.pi*i/26)) for i in range(27)];DU=[]
for u in UU:
    zu,za,w=Z(us(u)),Z(al(u)),ge(u);zm=za+(zu-za)*.42
    for j in range(n):
        a=2*math.pi*j/n;cy,sz=math.cos(a),math.sin(a);y=w*math.copysign(abs(cy)**.80,cy);z=zm+((zu-zm) if sz>0 else (zm-za))*math.copysign(abs(sz)**(.90 if sz>0 else .62),sz);V.append((X(u),y,z));DU.append((u,1-(z-za)/max(zu-za,1e-4)))
F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(UU)-1) for j in range(n)]+[tuple(range(n)),tuple(range((len(UU)-1)*n,len(UU)*n))];o=nes('depo',V,F,'depo')
# konsol: deponun ortasında krom köprü, üstünde hız göstergesi (03)
KP=((900,328),(935,312),(985,280),(1030,250),(1058,234),(1072,238),(1086,268),(1094,300));V=[];F=[]
for u,v in KP:
    w=.056 if u<1000 else .066
    for y,dz in((-w,-.050),(-w,-.006),(-w+.008,0),(w-.008,0),(w,-.006),(w,-.050)): V.append((X(u),y,Z(v)+dz))
F=[(i*6+j,i*6+j+1,(i+1)*6+j+1,(i+1)*6+j) for i in range(len(KP)-1) for j in range(5)]+[tuple(range(6)),tuple(range(42,48))];nes('kons',V,F,'krom2')
KB=np.array((X(1008),0,Z(265)));KN=np.array((X(985)-X(1058),0,Z(280)-Z(234)));KN/=np.linalg.norm(KN);KD_=np.array((-(-KN[2]),0,-KN[0]));KD_=np.array((KN[2],0,-KN[0]));KD_=KD_ if KD_[2]>0 else -KD_      # yüzün dışa bakan dikmesi
HZ=KB-KN*.004+KD_*.020;eks(HZ-KD_*.030,KD_,[(.064,-.02),(.064,.022),(.063,.032),(.0585,.034),(.056,.026),(.056,.010)],'krom',40);o=eks(HZ,KD_,[(.056,-.012),(.056,-.004)],'kadran',40)
IB=HZ+KD_*.002
an=KB+KN*.100+KD_*.004;q_=np.array((0,1.,0));V=[tuple(an+KN*a+q_*b) for a,b in((-.040,.046),(-.040,-.046),(.062,-.044),(.062,.044))];V+=[tuple(np.array(v)-KD_*.03) for v in V];nes('an',V,[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'konsol')
eks(an+KN*.004,KD_,[(.017,-.002),(.017,.006),(.013,.009),(.004,.010)],'krom',18);kutu(tuple(an+KD_*.020),(.003,.016,.026),'alu',.001)      # kontak ve anahtar
for s_ in(1,-1): eks((X(1035),s_*.108,Z(304)),(0,s_*.30,1),[(.036,-.012),(.036,.010),(.033,.018),(.022,.022)],'kapak' if s_<0 else 'krom',26)
# ================= SELE (05): iri yarım sele, kenarı dikişli, iki yay
SE=((776,392,.024),(756,391,.034),(725,398,.044),(690,407,.058),(655,409,.080),(620,402,.112),(585,391,.146),(550,381,.160),(520,377,.150),(500,378,.120),(489,384,.070));V=[];F=[];m=17
for u,v,w in SE:
    for j in range(m): k=-1+2*j/(m-1);V.append((X(u)-.02*abs(k)**2*(1 if u<560 else 0),k*w,Z(v)-.034*abs(k)**2.6+.006*math.cos(k*3)-(.010*(1-abs(k))**2 if 560<u<690 else 0)))
F=[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(len(SE)-1) for j in range(m-1)];o=nes('sele',V,F,'sele');mo=o.modifiers.new('s','SOLIDIFY');mo.thickness=.030;mo.offset=-1;uyg(o);mo=o.modifiers.new('u','SUBSURF');mo.levels=1;uyg(o)
kn=[V[j] for j in range(m)]+[V[i*m+m-1] for i in range(1,len(SE))]+[V[(len(SE)-1)*m+j] for j in range(m-2,-1,-1)]+[V[i*m] for i in range(len(SE)-2,0,-1)];yol([(x,y,z-.006) for x,y,z in kn],.0065,'siyah',True,6)
for s_ in(1,-1): boru([(X(568)+.021*math.cos(t),s_*.075+.021*math.sin(t),Z(492)+(Z(428)-Z(492))*t/(12*math.pi)) for t in np.linspace(0,12*math.pi,84)],.0040,'krom',5,1);eks((X(568),s_*.075,Z(496)),(0,0,1),[(.027,-.004),(.027,.004)],'krom2',14)
boru([T3(745,408,0),T3(700,440,0),T3(705,470,0)],.012,'siyah',8,4)
# ================= ŞASİ: siyah boru
for s_ in(1,-1):
    boru([T3(1140,330,s_*.03),T3(1120,420,s_*.075),T3(1090,600,s_*.115),T3(1072,730,s_*.125),T3(1030,800,s_*.13),T3(960,822,s_*.13),T3(760,824,s_*.13),T3(610,818,s_*.13),T3(575,760,s_*.13),T3(560,640,s_*.13),T3(548,520,s_*.13),T3(545,492,s_*.13)],.016,'siyah',12,5)
    boru([T3(1120,350,s_*.02),T3(960,420,s_*.03),T3(800,440,s_*.04),T3(700,465,s_*.075),T3(560,508,s_*.13),T3(470,512,s_*.135),T3(330,515,s_*.135)],.014,'siyah',10,5)
    kutu(T3(500,505,s_*.148),(.12,.016,.034),'krom2',.004);eks(T3(536,502,s_*.15),(0,s_,0),[(.024,-.02),(.024,.014),(.012,.020)],'krom',16)
boru([T3(1118,360,0),T3(960,428,0),T3(790,436,0),T3(700,462,0)],.021,'siyah',12,4);eks(T3(1150,300,0),(-.42,0,.907),[(.034,-.105),(.034,.10)],'siyah',18);kutu(T3(700,822,0),(.03,.26,.03),'siyah',.004);kutu(T3(1060,770,0),(.03,.25,.03),'siyah',.004)
# ================= MOTOR: 45 derece V, kanatlı silindirler; sağ yüzü 06 resminden izdüşüm
XM=lambda u:-.736+(u-750)*.000907
ZM=lambda v:.330+(556-v)*.000907
KR=np.array((XM(735),0,ZM(560)))
for sg in(-1,1):
    e=np.array((sg*math.sin(math.radians(22.5)),0,math.cos(math.radians(22.5))));p_=np.array((e[2],0,-e[0]));yw=np.array((0,1.,0))
    for i in range(13):                                                          # kanatlar: köşesi yuvarlak kare levhalar
        h=.150+.0145*i;b=.062+.012*min(1,i/4.);V=[]
        for dz in(-.0022,.0022): V+=[tuple(KR+e*(h+dz)+p_*(b*math.copysign(abs(math.cos(a))**.55,math.cos(a)))+yw*(.074*math.copysign(abs(math.sin(a))**.55,math.sin(a)))) for a in np.linspace(0,2*math.pi,21)[:-1]]
        nes('kn',V,[(j,(j+1)%20,20+(j+1)%20,20+j) for j in range(20)]+[tuple(range(20)),tuple(range(20,40))],'motk')
    eks(KR,e,[(.060,.09),(.060,.135),(.052,.14),(.052,.335)],'demir',20)
    V=[];top=((-.105,.338),(-.105,.352),(-.088,.392),(-.04,.408),(.05,.402),(.092,.375),(.105,.350),(.105,.338)) if sg<0 else ((-.105,.338),(-.105,.350),(-.092,.375),(-.05,.402),(.04,.408),(.088,.392),(.105,.352),(.105,.338))
    for y in(-.066,.066): V+=[tuple(KR+p_*a+e*h+yw*y) for a,h in top]
    n=len(top);o=nes('kul',V,[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]+[tuple(range(n)),tuple(range(n,2*n))],'mot');pah(o,.010,3,.5)
    for a in(-.05,.055): c_=KR+p_*a+e*.375+yw*-.066;eks(c_,(0,-1,0),[(.013,0),(.013,.004),(.007,.006)],'krom',12);eks(c_*(1,-1,1),(0,1,0),[(.013,0),(.013,.004)],'krom',12)
for u0,v0,u1,v1 in((545,190,672,428),(607,185,700,420),(880,190,795,420),(945,215,815,430)):      # iterler: krom kılıf
    a,b=np.array((XM(u0),-.092,ZM(v0))),np.array((XM(u1),-.108,ZM(v1)));d=b-a;L=np.linalg.norm(d);eks(a,d,[(.0085,0),(.0085,L*.50),(.0125,L*.505),(.0125,L*.60),(.0115,L*.61),(.0115,L*.97),(.018,L*.975),(.018,L)],'krom',14)
def lev(P,y0,y1,ad,p=.008):                                                       # 06 pikselinden düz levha
    V=[(XM(u),y,ZM(v)) for y in(y0,y1) for u,v in P];n=len(P);o=nes('lv',V,[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]+[tuple(range(n)),tuple(range(n,2*n))],ad);return pah(o,p,3,.5) if p else o
lev(((655,470),(740,440),(835,470),(880,560),(845,625),(760,655),(650,655)),-.135,-.03,'mot',.018);eks((XM(728),-.135,ZM(556)),(0,-1,0),[(.050,-.004),(.050,.008),(.045,.013),(.02,.014)],'mot',30)
lev(((600,470),(885,470),(905,600),(860,690),(620,690)),-.075,.105,'mot',.02);lev(((585,490),(650,490),(650,650),(585,650)),-.125,-.02,'mot',.008);lev(((285,515),(350,455),(470,470),(510,540),(490,620),(420,650),(320,640),(285,590)),-.125,.09,'mot',.016)
lev(((228,450),(290,450),(290,512),(228,512)),-.09,.03,'mot',.02);o=lev(((180,262),(368,198),(410,215),(410,400),(215,437)),-.140,.02,'mot',.012)
boru([(XM(395),-.13,ZM(215)),(XM(425),-.135,ZM(225)),(XM(425),-.135,ZM(330)),(XM(440),-.13,ZM(440)),(XM(480),-.12,ZM(488)),(XM(640),-.11,ZM(497))],.008,'kablo',8,5);boru([(XM(425),-.13,ZM(208)),(XM(448),-.135,ZM(222)),(XM(445),-.13,ZM(330)),(XM(470),-.12,ZM(430)),(XM(560),-.10,ZM(480))],.007,'kablo',8,5)
# hava süzgeci ve karbüratör
eks((XM(739),-.105,ZM(229)),(0,-1,0),[(.030,-.03),(.040,.0),(.076,.004),(.082,.012),(.082,.040),(.076,.050),(.052,.055),(.050,.052),(.020,.050),(.008,.053)],'suzgec',40);eks((XM(742),-.09,ZM(318)),(0,0,-1),[(.024,-.03),(.030,-.01),(.030,.012),(.012,.020),(.008,.034)],'alu',16);boru([(XM(742),-.03,ZM(250)),(XM(742),-.09,ZM(245))],.024,'alu',12,2)
# sol yan: birincil zincir kapağı, alternatör kubbesi, vites kolu
V=[];n=36;c0,c1=(XM(735),ZM(575)),(XM(400),ZM(560))
for y,k in((.085,1.),(.135,1.),(.150,.93),(.155,.80)): V+=[((c0 if math.cos(a)>0 else c1)[0]+k*(.105 if math.cos(a)>0 else .095)*math.cos(a),y,(c0 if math.cos(a)>0 else c1)[1]+k*(.105 if math.cos(a)>0 else .095)*math.sin(a)) for a in [2*math.pi*(j+.5)/n for j in range(n)]]
nes('bir',V,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(3) for j in range(n)]+[tuple(range(n)),tuple(range(3*n,4*n))],'alu')
for c_,q in((c0,.055),(c1,.062)): eks((c_[0],.153,c_[1]),(0,1,0),[(q,0),(q,.006),(q*.86,.013),(q*.3,.016)],'krom2',30)
[eks((c0[0]+(c1[0]-c0[0])*t,.150,(c0[1]+(c1[1]-c0[1])*t)+s_*.088),(0,1,0),[(.007,0),(.007,.010)],'krom',8) for t in(0,.33,.66,1) for s_ in(1,-1)]
boru([(XM(900),.16,ZM(640)),(XM(985),.175,ZM(600)),(XM(1030),.19,ZM(560))],.008,'krom',8,3);eks((XM(1030),.16,ZM(558)),(0,1,0),[(.013,0),(.013,.075)],'lastik',12)
# ================= EGZOZ: ısıdan morarmış borular, iki susturucu (sağda)
boru([T3(1040,556,-.055),T3(1062,566,-.085),T3(1072,590,-.115),T3(1062,640,-.150),T3(1020,700,-.170),T3(960,755,-.172),T3(905,783,-.172),T3(860,787,-.172)],.0235,'mavi',16,6);boru([T3(798,546,-.055),T3(778,554,-.085),T3(766,575,-.120),T3(735,622,-.165),T3(670,668,-.185),T3(600,715,-.192),T3(560,732,-.192),T3(520,735,-.192)],.0235,'mavi',16,6)
sus=lambda t:float(np.interp(t,(0,.03,.08,.88,.94,1),(.026,.031,.043,.043,.036,.034)))
boru([T3(872,787,-.172),T3(700,788,-.172),T3(520,788,-.172)],0,'krom',22,10,sus);boru([T3(530,735,-.192),T3(340,736,-.192),T3(152,737,-.192)],0,'krom',22,10,sus)
for u,v,y in((520,788,-.172),(152,737,-.192)): eks(T3(u+2,v,y),(-1,0,0),[(.028,-.02),(.028,.004)],'siyah',18)
for u,v,y in((862,787,-.172),(525,735,-.192)): eks(T3(u,v,y),(1,0,0),[(.036,-.012),(.036,.012)],'krom2',18)
# ================= basamaklar, fren pedalı, çantalar, arka çamurluk, lambalar
for s_ in(1,-1):
    kutu(T3(1010,778,s_*.225),(.30,.105,.014),'krom',.006);kutu(T3(1010,770,s_*.225),(.285,.092,.012),'lastik',.004);[kutu((X(1010)-.12+.027*i,s_*.225,Z(770)+.007),(.010,.088,.005),'lastik',0) for i in range(10)];boru([T3(1080,745,s_*.13),T3(1075,772,s_*.17),T3(1060,785,s_*.21)],.011,'krom2',8,3)
boru([T3(1030,785,-.17),T3(1060,740,-.20),T3(1092,712,-.215)],.009,'krom',8,4);kutu(T3(1098,706,-.225),(.070,.050,.014),'lastik',.004,np.array([[.86,0,-.5],[0,1,0],[.5,0,.86]]))
def camur(cu,cv,PR,hw,ad,der=.055,kal=.004):
    V=[];F=[];K=((-1,-1.),(-1.,-.45),(-.93,-.12),(-.72,0),(0,.06),(.72,0),(.93,-.12),(1.,-.45),(1,-1.));m=len(K);an=np.linspace(0,1,34);AA=[p[0] for p in PR];RR=[p[1] for p in PR];t_=np.linspace(0,1,len(PR))
    for q in an:
        a=math.radians(np.interp(q,t_,AA));r=np.interp(q,t_,RR)*SM;w=hw*(1-.16*max(0,1-q/.08)-.10*max(0,1-(1-q)/.06))
        for y,d in K: V.append((X(cu)+(r+d*der)*math.cos(a),y*w,Z(cv)+(r+d*der)*math.sin(a)))
    F=[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(len(an)-1) for j in range(m-1)];o=nes('cam',V,F,ad);mo=o.modifiers.new('s','SOLIDIFY');mo.thickness=kal;uyg(o)
    for y in(0,m-1): yol([V[i*m+y] for i in range(len(an))],.0045,ad,False,6)
    for s_ in(1,-1): yol([(V[i*m+(2 if s_<0 else 6)][0],V[i*m+(2 if s_<0 else 6)][1]+s_*.0015,V[i*m+(2 if s_<0 else 6)][2]) for i in range(1,len(an)-1)],.0014,'krem',False,4)
camur(325,702,((174,282),(150,290),(120,296),(90,297),(60,292),(35,270),(12,240)),.098,'bordo')
for s_ in(1,-1):
    V=[];n=36;c_=(X(318),Z(556));q=.034
    BC=[(-.205,.150),(.205,.150),(.212,.060),(.200,-.060),(.150,-.135),(.03,-.146),(-.09,-.140),(-.185,-.110),(-.205,-.02)];P=egri([(a,0,b) for a,b in BC]+[(BC[0][0],0,BC[0][1])],4)[:-1];n=len(P)
    for y,k in((.135,.97),(.150,1.),(.245,1.),(.262,.965),(.268,.90)): V+=[(c_[0]+a*k,s_*y,c_[1]+b*k) for a,_,b in P]
    nes('cn',V,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(4) for j in range(n)]+[tuple(range(n)),tuple(range(4*n,5*n))],'canta')
    for a in(-.085,.090): boru([(c_[0]+a,s_*.262,c_[1]+.145),(c_[0]+a,s_*.274,c_[1]+.09),(c_[0]+a,s_*.274,c_[1]-.06)],.0,'deri',4,4,lambda t:.011) if 0 else None;kutu((c_[0]+a,s_*.272,c_[1]+.035),(.030,.010,.22),'canta',.003);kutu((c_[0]+a,s_*.279,c_[1]-.02),(.040,.006,.034),'krom2',.003)
    boru([T3(440,520,s_*.13),T3(300,480,s_*.128),T3(200,520,s_*.125)],.008,'krom',8,4);boru([T3(140,502,s_*.06),T3(150,502,s_*.13)],.007,'krom',6,2);eks(T3(150,502,s_*.15),(1,0,0),[(.012,.035),(.026,.022),(.028,-.012)],'krom',18);eks(T3(150,502,s_*.15),(-1,0,0),[(.026,.010),(.024,.022),(.012,.032)],'turuncu',18)
    # arka amortisör: krom gövde ve yay
    a,b=np.array(T3(530,508,s_*.150)),np.array(T3(428,688,s_*.150));d=b-a;L=np.linalg.norm(d);d/=L;eks(a,d,[(.014,-.01),(.030,.01),(.031,.10),(.026,.105),(.012,.108),(.012,L-.05),(.020,L-.045),(.020,L-.01),(.012,L+.01)],'krom',16);u=np.cross(d,(0,1.,0));boru([tuple(a+d*(.10+(L-.155)*t/(16*math.pi))+.024*(math.cos(t)*u+math.sin(t)*np.array((0,1.,0)))) for t in np.linspace(0,16*math.pi,100)],.0042,'krom2',5,1)
eks(T3(92,538,0),(1,0,0),[(.030,.05),(.045,.03),(.048,-.02)],'krom',26);eks(T3(92,538,0),(-1,0,0),[(.044,.018),(.044,.030),(.030,.034)],'stop',26);kutu(T3(126,460,0),(.006,.17,.095),'krom2',.004)
# ================= SALINCAK
grup('Salincak')
for s_ in(1,-1): boru([T3(560,692,s_*.10),T3(450,694,s_*.105),T3(300,700,s_*.105)],.017,'siyah',10,3);kutu(T3(318,702,s_*.105),(.085,.012,.050),'krom2',.004);eks(T3(325,702,s_*.10),(0,s_,0),[(.016,0),(.016,.028),(.009,.032)],'krom',8)
boru([T3(560,692,-.11),T3(560,692,.11)],.020,'siyah',12,1)
boru([T3(705,668,.075),T3(500,672,.075),T3(330,660,.075)],.0065,'demir',6,2);boru([T3(705,752,.075),T3(500,748,.075),T3(330,744,.075)],.0065,'demir',6,2)      # zincirin iki kolu (solda)
# ================= ÇATAL: gidonla döner
grup('Catal')
CE=np.array((X(1160)-X(1410),0,Z(250)-Z(693)));CE/=np.linalg.norm(CE);CB=np.array(T3(1410,693,0))       # çatal ekseni: dingilden yukarı
for s_ in(1,-1):
    a=CB+CE*.40+np.array((0,s_*.108,0));eks(a,CE,[(.0205,-.12),(.0205,.16)],'krom',18);eks(a,CE,[(.031,.05),(.033,.055),(.033,.30),(.030,.315),(.018,.318)],'krom2',18)
for h,b in((.60,.150),(.735,.140)): c_=CB+CE*h;kutu(tuple(c_+np.array((-.025,0,0))),(.080,b*2-.01,.024),'alu',.008,np.array([[CE[2],0,CE[0]],[0,1,0],[-CE[0],0,CE[2]]]).T)
for s_ in(1,-1): eks(CB+CE*.745+np.array((0,s_*.108,0)),CE,[(.024,-.01),(.024,.008),(.019,.013)],'krom',6)
eks(CB+CE*.745+np.array((-.05,0,0)),CE,[(.022,-.01),(.022,.010),(.012,.014)],'krom',6)
G0=CB+CE*.80+np.array((-.012,0,0))
for s_ in(1,-1): eks(CB+CE*.735+np.array((-.012,s_*.040,0)),CE,[(.016,0),(.016,.075)],'krom',14)
kutu(tuple(G0+CE*.016),(.050,.135,.018),'krom',.006,np.array([[CE[2],0,CE[0]],[0,1,0],[-CE[0],0,CE[2]]]).T)
GP=[(0,0,0),(.002,.09,.004),(.000,.17,.045),(-.018,.245,.082),(-.060,.325,.078),(-.120,.400,.050),(-.180,.468,.020)]      # yarım gidon: x, y, z (G0'a göre)
def gd(k): return tuple(G0+np.array(GP[k]))
boru([(gd(i)[0],-gd(i)[1],gd(i)[2]) for i in range(6,0,-1)]+[gd(0)]+[gd(i) for i in range(1,7)],.0128,'krom',14,7)
TT=[]
for s_ in(1,-1):
    a,b=np.array(gd(5))*(1,s_,1),np.array(gd(6))*(1,s_,1);d=b-a;L=np.linalg.norm(d);d/=L;eks(a+d*(L-.128),d,[(.0225,-.004),(.0225,.002),(.0185,.004)]+[q for i in range(14) for q in((.0190,.008+i*.0085),(.0172,.0122+i*.0085))]+[(.0215,.128),(.0205,.137),(.012,.140)],'lastik',18);TT.append(a+d*(L-.062))
    c_=a+d*(L-.158);eks(c_,d,[(.021,-.026),(.023,-.020),(.023,.022),(.020,.026)],'alu',16);kutu(tuple(c_+np.array((.02,0,.004))),(.040,.030,.030),'krom2',.006)
    lk=c_+np.array((.036,0,-.002));boru([tuple(lk),tuple(lk+d*.05+np.array((.026,0,-.004))),tuple(lk+d*.12+np.array((.022,0,-.010))),tuple(lk+d*.185+np.array((.004,0,-.012)))],.0058,'krom2',8,5);eks(lk+d*.188+np.array((.003,0,-.012)),d,[(.004,-.008),(.009,-.004),(.009,.004),(.004,.008)],'krom2',10)
    m0=c_+np.array((0,0,.02));m1=np.array((G0[0]-.055,s_*.445,G0[2]+.215));boru([tuple(m0),tuple(m0+np.array((.012,s_*.015,.05))),tuple((m0+m1)/2+np.array((.02,s_*.01,.03))),tuple(m1+np.array((.02,0,-.01)))],.0052,'krom',8,5);yn=np.array((-1,-s_*.16,.10));eks(m1,-yn,[(.055,-.004),(.058,.002),(.050,.016),(.022,.026)],'krom',28);eks(m1,yn,[(.0545,.0),(.0545,.005)],'ayna',28)
    boru([tuple(c_+np.array((.03,-s_*.02,.01))),tuple(G0+np.array((.045,s_*.20,.13))),tuple(G0+np.array((.055,s_*.08,.02))),tuple(CB+CE*.62+np.array((.02,s_*.05,0)))],.0048,'kablo',6,7)
    c_=CB+CE*.47+np.array((.005,s_*.150,0));boru([tuple(CB+CE*.47+np.array((0,s_*.12,0))),tuple(c_)],.008,'krom',8,1);eks(c_+np.array((0,s_*.012,0)),(1,0,0),[(.012,-.035),(.026,-.02),(.028,.008)],'krom',18);eks(c_+np.array((0,s_*.012,0)),(1,0,0),[(.026,.009),(.023,.022),(.010,.028)],'turuncu',18)
FA=np.array(T3(1258,286,0));eks(FA,(1,0,0),[(.012,-.095),(.045,-.082),(.075,-.050),(.092,-.005),(.098,.030),(.100,.046),(.096,.052),(.089,.050)],'krom',40);eks(FA,(1,0,0),[(.089,.046),(.080,.054),(.050,.063),(.010,.067)],'far',40);kutu(tuple(CB+CE*.60+np.array((.060,0,.0))),(.10,.10,.030),'krom2',.008);kutu(tuple(CB+CE*.655+np.array((.022,0,0))),(.016,.205,.150),'krom2',.006,np.array([[CE[2],0,CE[0]],[0,1,0],[-CE[0],0,CE[2]]]).T)
# ================= KIZAK: alt borular, ön çamurluk, fren
grup('Kizak')
for s_ in(1,-1): a=CB+np.array((0,s_*.108,0));eks(a,CE,[(.016,-.035),(.026,-.025),(.026,.03),(.024,.05),(.027,.24),(.030,.27),(.030,.292),(.024,.300),(.0215,.305)],'alu',18);eks(a+np.array((0,s_*-.02,0)),(0,s_,0),[(.014,-.01),(.014,.052),(.009,.056)],'krom',8);kutu(tuple(a+CE*.235+np.array((.0,-s_*.018,0))),(.05,.012,.05),'bordo',.004)
camur(1410,693,((190,247),(165,247),(140,249),(115,250),(92,250),(72,247),(60,242)),.080,'bordo',.050);o=0
# ================= TEKERLER: beyaz yanak, 40 tel
def teker(ad,w,drum):
    grup(ad);c=(0,0,0);r=.336;h=w/2;PR=[(.222,-h*.66),(.232,-h*.80),(.262,-h*.99),(.292,-h),(.312,-h*.90),(.326,-h*.66),(.334,-h*.34),(.336,0)];PR+=[(q,-k) for q,k in PR[-2::-1]];n=64;V=[];F=[]
    for q,k in PR: V+=[(q*math.cos(2*math.pi*j/n),k,q*math.sin(2*math.pi*j/n)) for j in range(n)]
    m=len(PR);F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m-1) for j in range(n)];o=nes('ls',V,F,'lst');o['h']=h
    don(c,'y',[(.196,-h*.52),(.200,-h*.60),(.222,-h*.70),(.226,-h*.66),(.224,-h*.55),(.204,-h*.40),(.196,-h*.15),(.196,h*.15),(.204,h*.40),(.224,h*.55),(.226,h*.66),(.222,h*.70),(.200,h*.60),(.196,h*.52)],'krom',56,True)
    don(c,'y',[(.020,-.070),(.030,-.060),(.045,-.056),(.045,-.050),(.026,-.045),(.026,.045),(.045,.050),(.045,.056),(.030,.060),(.020,.070)],'krom2',20)
    s0=drum;don(c,'y',[(.030,s0*.030),(.094,s0*.034),(.098,s0*.040),(.098,s0*.062),(.090,s0*.070),(.03,s0*.074)],'alu',36);eks((0,s0*.0745,0),(0,s0,0),[(.0885,-.004),(.0885,.0)],'kampana',36)
    if ad=='ArkaTeker': don(c,'y',[(.04,.071),(.128,.072),(.133,.0735),(.133,.0765),(.128,.078),(.04,.079)],'demir',42)
    for i in range(40):
        s_=1 if i%2 else -1;a0=2*math.pi*i/40;yn=1 if (i//2)%2 else -1;a1=a0+yn*.62;p0=np.array((.043*math.cos(a1),s_*.053,.043*math.sin(a1)));p1=np.array((.199*math.cos(a0),s_*.010,.199*math.sin(a0)));boru([tuple(p0),tuple(p1)],.0019,'krom',4,1)
teker('OnTeker',.118,1);teker('ArkaTeker',.128,-1)
# ================= MARŞ PEDALI ve YAN AYAK (kendi mafsallarında)
grup('Mars');ku_=np.array((XM(400),-.135,ZM(592)));boru([(0,-.01,0),(0,-.030,.06),(-.012,-.040,.16),(-.018,-.045,.212)],.0085,'krom2',8,4);eks((0,0,0),(0,-1,0),[(.022,-.01),(.022,.018),(.012,.022)],'krom2',16);eks((-.018,-.030,.214),(0,-1,0),[(.021,0),(.021,.085),(.012,.090)],'lastik',14)
grup('Ayak');boru([(0,0,0),(.02,.03,-.10),(.01,.07,-.20),(-.02,.10,-.255)],.010,'krom',10,5);kutu((-.045,.115,-.262),(.075,.040,.008),'krom',.003);AY=np.array(T3(985,800,.13))
# ================= UV ve metal payı
MT=bpy.data.materials.new('MT_Moto')
for o in PAR:
    me=o.data;l=me.uv_layers.new(name='UV0');r=o['renk'];co=[v.co for v in me.vertices];bb=[[f_(v[i] for v in co) for i in range(3)] for f_ in(min,max)];d_=[max(bb[1][k]-bb[0][k],1e-4) for k in range(3)];hs=(hash((round(bb[0][0],3),round(bb[0][2],3)))%89)/89.;ct=[(bb[0][k]+bb[1][k])/2 for k in range(3)]
    vc=me.color_attributes.new('Col','BYTE_COLOR','CORNER');mt=METAL.get({'motk':'demir','depo':'bordo','lst':'lastik','kampana':'alu'}.get(r,r),0.)
    for f in me.polygons:
        nn=f.normal;tt=[]
        for i in f.loop_indices:
            c=co[me.loops[i].vertex_index];mm=mt
            if r=='depo' and nn.z>.70 and f.center.z>Z(us(f.center.x/SM+1410))-.050: w=bol('bordo',.05+.9*(c.x-bb[0][0])/d_[0],.5+c.y/.42*.85)
            elif r=='depo': u=c.x/SM+1410;zu,za=Z(us(u)),Z(al(u));q=1-(c.z-za)/max(zu-za,1e-4);w=bol('yan',np.clip(u,792,1112)/1680,(us(u)+(al(u)-us(u))*(.05+.90*np.clip(q,0,1)))/980)
            elif r=='mot': w=bol('mot',((c.x+.736)/.000907+750-180)/890,((.330-c.z)/.000907+556-95)/650) if abs(nn.y)>.35 else bol('alu',.1+.8*(c.x-bb[0][0])/d_[0],.1+.8*(c.z-bb[0][2])/d_[2]);mm=.38 if abs(nn.y)>.35 else .85
            elif r=='motk': w=bol('kanat',.03+.94*(c.x-bb[0][0])/d_[0],hs*.8+.1+.02*(c.y-ct[1])/d_[1])
            elif r in('far','suzgec','kadran','ayna','kapak','stop','kampana'):
                if r=='kadran': k=np.array(c)-HZ;w=bol(r,.5-k[1]/.1125,.5+float(k@KN)/.1125)
                elif r=='kampana': w=bol('teker',.5+c.x/.0885*.165,.5-c.z/.0885*.165)
                elif r in('far','stop'): w=bol(r,.5+(c.y-ct[1])/d_[1],.5-(c.z-ct[2])/d_[2])
                elif r=='suzgec': w=bol(r,.5+(c.x-ct[0])/d_[0],.5-(c.z-ct[2])/d_[2])
                elif r=='ayna': w=bol(r,.5-(c.y-ct[1])/d_[1],.5-(c.z-ct[2])/d_[2])
                else: w=bol(r,.5-(c.y-ct[1])/d_[1],.5-(c.x-ct[0])/d_[0])
            elif r=='konsol': w=bol(r,.5-c.y/.092,float((np.array(c)-an)@KN+.040)/.102)
            elif r=='lst':
                q=math.hypot(c.x,c.z);a=math.atan2(c.z,c.x)
                if abs(c.y)<o['h']*.92 and q>.300: k=(math.atan2(f.center.z,f.center.x)/(2*math.pi)*6)%1.;da=(a-math.atan2(f.center.z,f.center.x)+math.pi)%(2*math.pi)-math.pi;w=bol('dis',.5+c.y/o['h']*.5,np.clip(k*.86+.07+da/(2*math.pi)*6*.86,.005,.995))
                else: k=q/.336*.985;w=bol('teker',.5+k*.5*math.cos(a),.5-k*.5*math.sin(a))
            elif r=='canta': w=bol('canta',.02+.96*(c.x-(X(318)-.21))/.42,.02+.96*(1-(c.z-(Z(556)-.146))/.296)) if abs(nn.y)>.4 else bol('canta',.30+.35*(c.x-bb[0][0])/d_[0],.62+.3*(c.y-bb[0][1])/d_[1])
            elif r=='sele': w=bol('deri',.5+c.y/.36,.04+.92*(bb[1][0]-c.x)/d_[0])
            elif r=='bordo': w=bol('bordo',.04+.92*(((c.x-bb[0][0])/d_[0]*.8+hs*.2)),.06+.88*(.5+(c.y)/max(d_[1],1e-3)*.9)) if d_[0]>.2 else bol('bordo',.3,.4)
            elif o.get('boru'):
                k=me.loops[i].vertex_index;n_=8;tt.append(k);w=None
            else: ea,eb=((1,2) if abs(nn.x)>.62 else (0,1) if abs(nn.z)>.62 else (0,2));w=bol(r,.05+.9*(c[ea]-bb[0][ea])/d_[ea],.05+.9*(c[eb]-bb[0][eb])/d_[eb])
            if w: l.data[i].uv=w
            vc.data[i].color=(mm,mm,mm,1)
        if tt:                                                                    # boru: boy u, çevre v
            nv=len(co);n_=o.get('nb') or next(k for k in range(3,60) if nv%k==0 and len(me.polygons)-2==(nv//k-1)*k);o['nb']=n_;m_=nv//n_;J=[k%n_ for k in tt];wr=max(J)-min(J)>n_/2
            for i,k,j in zip(f.loop_indices,tt,J): jj=j+n_ if wr and j<n_/2 else j;l.data[i].uv=bol(r,.02+.96*(k//n_)/(m_-1),.05+.9*jj/n_)
    me.materials.clear();me.materials.append(MT)
from mathutils import Matrix as MX,Vector
GL={}
for o in PAR: GL.setdefault(o['grup'],[]).append(o)
MF=dict(Govde=(0,0,0),Catal=tuple(CB+CE*.60),Kizak=(0,0,0),OnTeker=(0,0,0),ArkaTeker=(0,0,0),Salincak=T3(560,692,0),Mars=(0,0,0),Ayak=(0,0,0));CK={}
for ad,mf in MF.items():
    L=GL[ad]
    if ad=='Kizak': mf=tuple(CB)
    bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in L];bpy.context.view_layer.objects.active=L[0];bpy.ops.object.join();o=bpy.context.object;o.name=o.data.name='SM_MT_'+ad;CK[ad]=o
    for f in o.data.polygons: f.use_smooth=True
    b=bmesh.new();b.from_mesh(o.data);[e.__setattr__('smooth',len(e.link_faces)<2 or e.calc_face_angle(0)<.66) for e in b.edges];b.to_mesh(o.data);b.free()
    o.data.transform(MX.Scale(100,4)@MX.Translation(-Vector(mf)));bpy.ops.object.select_all(action='DESELECT');o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=KD+o.name+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP',colors_type='LINEAR');print(ad,'üçgen',sum(len(p.vertices)-2 for p in o.data.polygons),flush=True)
f3=lambda v:tuple(round(float(q),4) for q in v)
print('MAFSAL catal',f3(CB+CE*.60),'eksen',f3(CE),'dingil on',f3(CB),'arka',f3(T3(325,702,0)),'salincak',f3(T3(560,692,0)),'mars',f3(ku_),'ayak',f3(AY),'ibre',f3(IB),'dikme',f3(KD_),'tutamak',[f3(t) for t in TT],'far',f3(FA))
if 'bak' in sys.argv:
    im=bpy.data.images.load(KD+'T_MT_Moto.png');im.alpha_mode='CHANNEL_PACKED';MT.use_nodes=True;t=MT.node_tree;p=t.nodes['Principled BSDF'];x=t.nodes.new('ShaderNodeTexImage');x.image=im;t.links.new(x.outputs[0],p.inputs[0]);t.links.new(x.outputs[1],p.inputs['Roughness']);v=t.nodes.new('ShaderNodeVertexColor');v.layer_name='Col';sp=t.nodes.new('ShaderNodeSeparateColor');t.links.new(v.outputs[0],sp.inputs[0]);t.links.new(sp.outputs[0],p.inputs['Metallic'])
    for ad,o in CK.items():
        o.scale=(.01,)*3;o.location={'Catal':MF['Catal'],'Kizak':tuple(CB),'OnTeker':tuple(CB),'ArkaTeker':T3(325,702,0),'Salincak':MF['Salincak'],'Mars':tuple(ku_),'Ayak':tuple(AY)}.get(ad,(0,0,0))
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background'];tc=nt.nodes.new('ShaderNodeTexCoord');gr=nt.nodes.new('ShaderNodeTexGradient');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,math.radians(90),0);cr=nt.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].color=(.10,.09,.08,1);cr.color_ramp.elements[1].color=(.85,.9,1,1);cr.color_ramp.elements[0].position=.44;cr.color_ramp.elements[1].position=.56
    sx=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(tc.outputs['Generated'],sx.inputs[0]);ma=nt.nodes.new('ShaderNodeMath');ma.operation='MULTIPLY_ADD';ma.inputs[1].default_value=.5;ma.inputs[2].default_value=.5;nt.links.new(sx.outputs[2],ma.inputs[0]);nt.links.new(ma.outputs[0],cr.inputs[0]);nt.links.new(cr.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.9
    l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN'));l.data.energy=2.6;l.data.angle=.05;l.rotation_euler=(.75,-.25,.5);sc.collection.objects.link(l);gz=bpy.data.meshes.new('z');gz.from_pydata([(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],[],[(0,1,2,3)]);gm=bpy.data.materials.new('z');gm.use_nodes=True;gm.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.32,.32,.31,1);gz.materials.append(gm);sc.collection.objects.link(bpy.data.objects.new('z',gz))
    c=bpy.data.cameras.new('c');q=bpy.data.objects.new('c',c);sc.collection.objects.link(q);sc.camera=q;sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.use_denoising=False;sc.render.resolution_x=960;sc.render.resolution_y=600;sc.render.image_settings.file_format='JPEG';c.clip_start=.03
    for ad,yer,bak_,ac in(('ana',(2.0,-3.0,1.35),(-.78,0,.52),38),('surucu',(-1.42,0,1.52),(-.1,0,.80),84),('sol',(.9,3.4,1.1),(-.80,0,.50),38),('yan',(-.8,-4.6,.62),(-.8,0,.58),32)):
        if len(sys.argv)>2 and ad not in sys.argv[2]: continue
        c.angle=math.radians(ac);q.location=yer;q.rotation_euler=(Vector(bak_)-q.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath='/tmp/x/moto_'+ad+'.jpg';bpy.ops.render.render(write_still=True)
