# Thomas'ın yeşil traktörü, sahibin resimlerinden: Paketler_2612/traktor/asil/01..06 (ölçüt) ve dört yönlü çizim dort_yon/asil/04_traktor.jpg (boy, oran, kaput ve jant yüzü).
# -> Paket/Dis/SM_DV_{Traktor,Kabin5,Direksiyon5,Vites5}.fbx + T_DV_Traktor.png (4096x2048).   python3 Tools/a9_ev_traktor.py [bak]
# Ölçü: çizimde 1 piksel 8 mm (arka teker 1,42 m). +X ön, +Y sol, metre; arka dingil x=0, yer z=0 (çıktıda ön dingil x=0'a kaydırılır: sürülen araçların ortak ekseni). Ön dingil geniştir (01, 02). Marka yok.
import bpy,bmesh,math,sys,numpy as np,cv2
R='/home/claude/aether9/';K=R+'Kaynak_Varliklar/Paket/Ev/';KD=R+'Kaynak_Varliklar/Paket/Dis/';rg=np.random.default_rng(1962);S_=.0080
I=cv2.imread(R+'Kaynak_Varliklar/Paketler_2612/dort_yon/asil/4k/04_turnaround_vintage_tractor_4k.png').astype('f');k4=I.shape[1]/1344
def zemin_sil(I):
    u=I.astype('uint8');bg=((u.min(2)>188)&((u.max(2).astype(int)-u.min(2))<12)).astype('uint8');k,lb,st,_=cv2.connectedComponentsWithStats(bg);bg=np.isin(lb,[j for j in range(1,k) if st[j,4]>300]).astype('uint8');bg=cv2.dilate(bg,np.ones((3,3),'uint8'),iterations=5)
    _,lb=cv2.distanceTransformWithLabels(bg,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);yy,xx=np.where(bg==0);m=np.zeros(lb.max()+1,int);m[lb[yy,xx]]=np.arange(len(yy));i_=m[lb];return I[yy[i_],xx[i_]]
A=np.zeros((2048,4096,4),'uint8');A[:]=(60,96,60,150);Y={};P4={}
def al(ad,x0,y0,x1,y1,X,Yy,w,h,a=110,don_=False):
    t=zemin_sil(I[int(y0*k4):int(y1*k4),int(x0*k4):int(x1*k4)]);t=cv2.resize(t,(w,h),interpolation=cv2.INTER_AREA);A[Yy:Yy+h,X:X+w,:3]=np.clip(t+(t-cv2.GaussianBlur(t,(0,0),1.4))*.6,0,255);pas=np.clip((t[...,2]-t[...,1])/40,0,1);A[Yy:Yy+h,X:X+w,3]=np.clip(a+100*pas,0,255);Y[ad]=(X,Yy,w,h);P4[ad]=(x0,y0,x1,y1)
al('yan',360,232,734,480,0,0,1340,888);al('ust',1120,186,1236,600,1344,0,380,1356);al('on',100,322,238,450,1344,1360,500,464);al('arka',834,322,936,520,0,892,400,776);al('jarka',362,397,488,521,404,892,440,434,120);al('jon',641,474,729,533,404,1330,300,200,120)
al('oturak',1138,458,1216,520,848,892,300,238,60)
c0=(424,459);t=cv2.warpAffine(I,np.float32([[1,0,0],[0,1,0]]),(I.shape[1],I.shape[0]))
def disk(ad,cx,cy,r,X,Yy,w,a): al(ad,cx-r,cy-r,cx+r,cy+r,X,Yy,w,w,a)
disk('jarka',424,459,61,404,892,440,120);disk('jon',685,502,28,404,1336,260,120)
g=lambda h,w,s:(lambda a:a/a.std())(cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s))
for i,(ad,c,al_) in enumerate((('lastik',(38,40,42),232),('yesil',(64,104,58),110),('koyuyesil',(40,64,38),170),('dokum',(48,54,56),200),('pas',(46,60,92),215),('sari',(40,160,196),120),('siyah',(24,25,26),190),('krom',(150,154,156),70),('far',(196,204,206),30))):
    t=np.float32(c)[None,None]*(1+.08*g(90,180,9)+.05*g(90,180,1.4))[...,None];p=np.clip((g(90,180,2.5)-(2.2 if ad not in('dokum','pas') else 1.1))*1.4,0,.75)[...,None];t=t*(1-p)+np.float32((50,72,104))*p;X,Yy=404+(i%5)*186,1610+(i//5)*96;A[Yy:Yy+90,X:X+180,:3]=np.clip(t,0,255);A[Yy:Yy+90,X:X+180,3]=al_;Y[ad]=(X,Yy,180,90)
from PIL import Image,ImageDraw,ImageFont
Fn=lambda z,ad='Medium':ImageFont.truetype(R+'Content/Slate/Fonts/BarlowCondensed-Medium.ttf',int(z));TR=R+'Kaynak_Varliklar/Paketler_2612/traktor/asil/';oku=lambda n:cv2.imread(TR+n+'.jpg').astype('f');T1,T2,T3,T4,T6=[oku(n) for n in('01_surucu','02_pano','03_koltuk_kol','04_motor','06_yuzeyler_2x2')]
def koy2(ad,t,X,Yy,w,h,a=120):
    t=cv2.resize(t,(w,h),interpolation=cv2.INTER_CUBIC if w>t.shape[1] else cv2.INTER_AREA);t=t+(t-cv2.GaussianBlur(t,(0,0),1.3))*.5;pas=np.clip((t[...,2]-t[...,1])/40,0,1)*(1 if ad in('y2','mot','pano') else 0);A[Yy:Yy+h,X:X+w,:3]=np.clip(t,0,255);A[Yy:Yy+h,X:X+w,3]=np.clip(a+90*pas,0,255);Y[ad]=(X,Yy,w,h)
koy2('y2',T6[4:372,4:666],2048,0,1004,560,112);bg=(T4.min(2)>190)&(T4.max(2)-T4.min(2)<26);m4=T4.copy();m4[cv2.dilate(bg.astype('uint8'),np.ones((5,5),'uint8'))>0]=(16,18,18);koy2('mot',m4[40:745,0:1262],3056,0,1036,698,150)
koy2('egz',T4[58:204,536:582],3500,1084,110,330,225);koy2('lug',T6[384:752,4:666],2048,704,670,375,228);koy2('demir',T6[4:372,680:1340],2722,704,670,375,190);koy2('sari2',T6[400:560,930:1130],3396,704,400,320,125)
T5=oku('05_teker_aski')
def yuz(ad,cx,cy,rx,ry,don,X_,Y_,w):      # yarım dönük jantı karşıdan görünüşe çevirir (elips -> daire)
    t=math.radians(don);u=np.array((rx*math.cos(t),rx*math.sin(t)));v=np.array((-ry*math.sin(t),ry*math.cos(t)));M=np.float32([[2*u[0]/w,2*v[0]/w,cx-u[0]-v[0]],[2*u[1]/w,2*v[1]/w,cy-u[1]-v[1]]]);t=cv2.warpAffine(T5,M,(w,w),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP);t=t+(t-cv2.GaussianBlur(t,(0,0),1.5))*.5;A[Y_:Y_+w,X_:X_+w,:3]=np.clip(t,0,255);A[Y_:Y_+w,X_:X_+w,3]=125
yuz('jarka',912,380,96,150,-4,404,892,440);yuz('jon',577,568,59,91,-3,404,1336,260)
koy2('vinil',T3[232:284,205:350],3056,1084,300,150,120);koy2('pedal',T3[506:552,870:942],3056,1240,150,110,120);koy2('sac',T3[95:210,175:225],3360,1084,120,200,110)
# gösterge yüzü: sahibin 02 resmindeki yerleşim (sol üst 345,185; 655 x 505 piksel, piksel 0,87 mm). Direksiyonun örttüğü yerler aynı boyayla kapanır; kadran çerçevesi, anahtar, dişli gaz kolu yuvası resimden kesilir. İbre oyunda döner.
QX,QY,QS=345,185,2;pn=cv2.resize(T6[4:372,4:666],(1310,1010),interpolation=cv2.INTER_CUBIC);pn=pn*(T2[225:262,430:500].mean((0,1))/pn.mean((0,1)))*.98
gl=cv2.GaussianBlur(T2[185:690,345:1000].mean(2),(0,0),30);pn*=np.clip(cv2.resize(gl/np.median(gl),(1310,1010)),.75,1.2)[...,None]**.5
def yama(x0,y0,x1,y1,yuv=None,hx=None,hy=None):
    global pn
    t=cv2.resize(T2[y0:y1,x0:x1],None,fx=QS,fy=QS,interpolation=cv2.INTER_CUBIC);h,w=t.shape[:2];hx=hx or (x0+x1)/2;hy=hy or (y0+y1)/2;X_,Y_=int((hx-QX)*QS-w/2),int((hy-QY)*QS-h/2);yy,xx=np.mgrid[0:h,0:w]
    m=np.clip((yuv*QS-np.hypot(xx-w/2,yy-h/2))/3,0,1) if yuv else np.clip(np.minimum(np.minimum(xx,w-xx),np.minimum(yy,h-yy))/5.,0,1);pn[Y_:Y_+h,X_:X_+w]=pn[Y_:Y_+h,X_:X_+w]*(1-m[...,None])+t*m[...,None]
yama(377,440,460,524,38);yama(474,440,532,560);yama(782,406,868,553);yama(908,438,958,498);[yama(*k) for k in((523,342,562,384,None),(782,342,820,384,None),(488,232,510,254,10),(834,232,856,254,10),(572,526,602,558,14),(743,526,774,558,14))]
yama(395,582,452,662);yama(795,582,855,650);yama(488,582,525,610,None)
KDR=((673,277,66,'RPM',['0','5','10','15','20','25','30'],-135,135,30),(456,342,44,'FUEL',['E','1/2','F'],-60,60,8),(546,284,41,'TEMP',['100','180','260'],-60,60,8),(887,342,44,'OIL',['0','30','60'],-60,60,8),(800,284,41,'AMP',['30','0','30'],-60,60,8))
kr=T2[290:392,405:507]                                                            # çerçeve: soldaki kadranın kendi halkası
for cx,cy,rr,ad,L,a0,a1,n in KDR:
    w=int(rr*2*QS*1.14);t=cv2.resize(kr,(w,w),interpolation=cv2.INTER_CUBIC);yy,xx=np.mgrid[0:w,0:w];rd=np.hypot(xx-w/2,yy-w/2)/(w/2);m=np.clip((.985-rd)*w/6,0,1)[...,None];ic=np.clip((.815-rd)*w/5,0,1)[...,None]
    I_=Image.new('RGB',(w*2,w*2),(30,31,30));dr=ImageDraw.Draw(I_);c=w;q=w*.80
    for i in range(n+1):
        a=math.radians(a0+(a1-a0)*i/n);b_=i%(n//(len(L)-1))==0;u=(math.sin(a),-math.cos(a));k_=.80 if b_ else .88;dr.line([c+u[0]*q*.97,c+u[1]*q*.97,c+u[0]*q*k_,c+u[1]*q*k_],fill=(214,206,184),width=max(2,int(q*(.032 if b_ else .018))))
    if ad!='RPM': dr.arc([c-q*.97,c-q*.97,c+q*.97,c+q*.97],a0-90,a1-90,fill=(214,206,184),width=max(2,int(q*.03)))
    for i,t_ in enumerate(L): a=math.radians(a0+(a1-a0)*i/(len(L)-1));dr.text((c+math.sin(a)*q*.62,c-math.cos(a)*q*.62),t_,font=Fn(q*(.24 if ad=='RPM' else .27)),fill=(214,206,184),anchor='mm')
    dr.text((c,c+q*(.36 if ad=='RPM' else .48)),ad,font=Fn(q*.24),fill=(196,188,166),anchor='mm')
    if ad=='RPM': dr.text((c,c-q*.30),'x100',font=Fn(q*.15),fill=(196,188,166),anchor='mm');dr.rectangle([c-q*.36,c+q*.58,c+q*.36,c+q*.78],fill=(12,12,12),outline=(120,116,104));[dr.text((c-q*.27+q*.135*i,c+q*.68),x_,font=Fn(q*.19),fill=(226,220,204) if i<4 else (30,30,30),anchor='mm') for i,x_ in enumerate('0294')];dr.rectangle([c+q*.21,c+q*.60,c+q*.34,c+q*.76],fill=(222,216,200));dr.text((c+q*.275,c+q*.68),'6',font=Fn(q*.19),fill=(20,20,20),anchor='mm')
    yz=cv2.resize(np.asarray(I_)[:,:,::-1].astype('f'),(w,w),interpolation=cv2.INTER_AREA);toz=np.clip(cv2.GaussianBlur(rg.normal(0,1,(w,w)).astype('f'),(0,0),w/14)*w/14*1.6+.4,0,1)[...,None];yz=yz*(1-.10*toz)+np.float32((120,136,140))*.10*toz
    t=t*(1-ic)+yz*ic;X_,Y_=int((cx-QX)*QS-w/2),int((cy-QY)*QS-w/2);g_=np.clip(1.10-np.hypot(xx-w/2-6,yy-w/2-8)/(w/2),0,1);pn[Y_:Y_+w,X_:X_+w]*=(1-.35*np.clip(g_*6,0,1)*(1-m[...,0]))[...,None];pn[Y_:Y_+w,X_:X_+w]=pn[Y_:Y_+w,X_:X_+w]*(1-m)+t*m
koy2('pano',np.clip(pn,0,255),2048,1084,1000,772,115)
cv2.imwrite(KD+'T_DV_Traktor.png',A)
bol=lambda ad,a_,b_:(lambda x,y,w,h:((x+2+min(max(a_,0),1)*(w-4))/4096,1-(y+2+min(max(b_,0),1)*(h-4))/2048))(*Y[ad])
s=open(R+'Tools/a9_dv_kamyonet.py',encoding='utf-8').read();bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;PAR=[]
exec(s[s.index("def nes(ad,V,F,m):"):s.index("def kesit(ST,ad")]);exec(s[s.index("def yol(P,r_,ad"):s.index("for s in(-1,1):\n    for x in(0,-DB): yol([")])
X=lambda p:(p-424)*S_;Z=lambda p:(546-p)*S_
def govde(p0,p1,hw,us,al_,ad='boya',p=.02): return kutu(((X(p0)+X(p1))/2,0,(Z(us)+Z(al_))/2),(X(p1)-X(p0),2*hw,Z(us)-Z(al_)),ad,p)
# kaput: burnu yuvarlak, arkaya hafif alçalır; altında ızgara kutusu, motor, şasi rayı, şanzıman
def kap(st,ad):
    V=[];F=[];m=10
    for px_,hw,us,al_,r in st:
        x=X(px_);zu,za=Z(us),Z(al_);L=[(hw,za),(hw,zu-r),(hw-r*.3,zu-r*.3),(hw-r,zu),(hw*.35,zu+.006)];V+=[(x,y,z) for y,z in L]+[(x,-y,z) for y,z in L[::-1]]
    for i in range(len(st)-1): F+=[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for j in range(m)]
    F+=[tuple(range(m)),tuple(range((len(st)-1)*m,len(st)*m))];return nes('g',V,F,ad)
kap([(512,.262,330,372,.085),(524,.272,336,372,.085),(560,.277,340.5,366,.085),(572,.279,340.6,352,.085),(640,.285,341,351,.085),(680,.29,342,352,.09),(684,.29,342,377,.09),(708,.28,344,377,.10),(717,.25,350,377,.10)],'boya')
kap([(684,.27,372,432,.02),(706,.275,372,433,.02),(714,.25,374,431,.02)],'boya')
# motorun yanı: 04 resmi yandan izdüşüm; parçalar aynı izdüşümle gerçek hacim alır (sağ yan aynadır)
MX4=lambda u:2.344-(u-5)*.001427
MZ4=lambda v:1.648-(v-45)*.001478
def mk(u0,v0,u1,v1,hw,p=.012): return kutu(((MX4(u0)+MX4(u1))/2,0,(MZ4(v0)+MZ4(v1))/2),(abs(MX4(u0)-MX4(u1)),2*hw,abs(MZ4(v0)-MZ4(v1))),'mot',p)
mk(446,236,868,655,.165);mk(458,172,652,238,.115,.03);mk(662,172,855,238,.115,.03);mk(224,92,300,536,.235);mk(38,552,466,636,.262,.01);mk(466,625,900,650,.19,.006);mk(610,650,852,736,.13,.04);mk(890,470,1262,742,.16,.02);mk(1052,226,1252,456,.155,.012);mk(866,92,1050,234,.175,.05)
don((0,0,MZ4(545)),'x',[(.13,MX4(1010)),(.20,MX4(985)),(.215,MX4(960)),(.215,MX4(895)),(.17,MX4(885))],'mot',28)
don((0,0,MZ4(310)),'x',[(.10,MX4(340)),(.225,MX4(338)),(.235,MX4(300))],'mot',28)
for s_ in(1,-1):
    yy=lambda y:s_*y
    if s_<0: MZ4_=MZ4
    don((0,yy(.225),MZ4(453)),'x',[(.030,MX4(378)),(.072,MX4(384)),(.078,MX4(402)),(.074,MX4(420)),(.074,MX4(540)),(.058,MX4(556)),(.02,MX4(562))],'mot',22)          # dinamo
    don((0,yy(.215),MZ4(543)),'x',[(.04,MX4(702)),(.069,MX4(708)),(.069,MX4(845)),(.055,MX4(850)),(.055,MX4(892))],'mot',20);don((0,yy(.235),MZ4(466)),'x',[(.03,MX4(752)),(.038,MX4(758)),(.038,MX4(836)),(.028,MX4(874))],'mot',16)
    don((MX4(622),yy(.215),0),'z',[(.012,MZ4(498)),(.040,MZ4(480)),(.056,MZ4(462)),(.056,MZ4(392)),(.050,MZ4(376)),(.060,MZ4(372)),(.060,MZ4(364)),(.02,MZ4(356))],'mot',20)          # yakıt süzgeci
    yol([(MX4(u),yy(y),MZ4(v)) for u,v,y in((560,72,.15),(560,120,.18),(560,205,.205),(570,245,.215),(605,283,.225),(650,290,.225))],.038,'mot',False,12);don((MX4(560),yy(.205),MZ4(214)),'z',[(.058,-.012),(.058,.012)],'mot',14)
    yol([(MX4(u),yy(y),MZ4(v)) for u,v,y in((470,312,.165),(490,280,.205),(530,262,.215),(640,285,.215),(700,268,.215),(790,268,.215),(826,290,.205),(838,325,.165))],.030,'mot',False,10)
    yol([(MX4(u),yy(y),MZ4(v)) for u,v,y in((298,132,.10),(360,130,.14),(405,150,.155),(420,190,.155),(418,235,.14))],.029,'mot',False,10);yol([(MX4(u),yy(y),MZ4(v)) for u,v,y in((300,512,.10),(350,512,.14),(382,480,.15))],.024,'mot',False,8)
    yol([(MX4(u),yy(y),MZ4(v)) for u,v,y in((500,185,.12),(520,172,.15),(700,212,.19),(800,232,.20),(870,320,.20),(890,365,.19))],.006,'demir',False,5);yol([(MX4(u),yy(y),MZ4(v)) for u,v,y in((690,372,.215),(800,380,.23),(890,360,.20),(1020,262,.17))],.007,'demir',False,5);yol([(MX4(u),yy(y),MZ4(v)) for u,v,y in((715,432,.20),(1195,240,.20))],.008,'y2',False,6)
    yol([(MX4(u),yy(y),MZ4(v)) for u,v,y in((375,290,.17),(382,420,.21),(372,470,.225))],.012,'siyah',False,6);don((MX4(495),yy(.19),0),'z',[(.012,MZ4(650)),(.018,MZ4(600)),(.018,MZ4(560)),(.01,MZ4(540))],'mot',10)
    don((MX4(1046),yy(.16),MZ4(655)),'y',[(.055,-.01*s_),(.055,.03*s_),(.03,.05*s_)],'mot',16);don((MX4(1042),yy(.165),0),'z',[(.034,MZ4(530)),(.034,MZ4(425)),(.02,MZ4(415))],'mot',14)
# geniş ön dingil: kiriş, aks başları, rot
kutu((X(685),0,.72),(.20,.24,.16),'y2',.02);don((X(685),0,.60),'x',[(.05,-.16),(.05,.16)],'demir',14);kutu((X(685),0,.565),(.085,1.06,.085),'y2',.008);yol([(X(685)-.13,-.60,.50),(X(685)-.13,.60,.50)],.014,'y2',False,8);kutu((X(685)-.10,0,.50),(.10,.06,.03),'demir',.004)
for s_ in(1,-1):
    kutu((X(685),s_*.555,.565),(.105,.16,.105),'y2',.01);don((X(685),s_*.62,0),'z',[(.030,.33),(.038,.36),(.038,.66),(.026,.675),(.026,.70)],'y2',14);don((X(685),s_*.62,.356),'y',[(.045,0),(.035,s_*.08)],'demir',12);kutu((X(685)-.07,s_*.60,.50),(.15,.045,.03),'y2',.005);[don((X(685)+a_,s_*.56,.619),'z',[(.012,0),(.012,.014)],'demir',6) for a_ in(-.03,.03)]
# arka dingil kovanı, çamurluk, basamak
don((0,0,.71),'y',[(.10,-.70),(.10,-.42),(.19,-.26),(.21,-.20),(.21,.20),(.19,.26),(.10,.42),(.10,.70)],'y2',22);kutu((.10,0,.86),(.62,.34,.34),'y2',.03);kutu((.10,0,1.045),(.50,.30,.03),'demir',.008);kutu((-.24,0,.80),(.16,.36,.42),'y2',.03);kutu((-.33,0,.62),(.05,.20,.20),'demir',.01);don((0,0,.66),'x',[(.022,-.44),(.022,-.32)],'krom',10)
for a_ in range(10): a=a_*math.pi/5;[don((.13*math.cos(a)*1.25,s_*.262,.71+.13*math.sin(a)*1.25),'y',[(.013,-.01),(.013,.012)],'demir',6) for s_ in(1,-1)]
for s_ in(1,-1):
    PRO=((.415,-.115),(.418,-.055),(.440,-.018),(.480,0),(.60,.006),(.735,0),(.765,-.012),(.772,-.040));V=[];n=26;R0=.80;mm_=len(PRO)
    for i in range(n):
        a=math.radians(160-i*(160-34)/(n-1));e=1-.05*max(0,1-i/2.)-.05*max(0,1-(n-1-i)/2.)
        for y,dr in PRO: V.append(((R0+dr)*e*math.cos(a),s_*y,.71+(R0+dr)*e*math.sin(a)))
    F=[(i*mm_+j,i*mm_+j+1,(i+1)*mm_+j+1,(i+1)*mm_+j) for i in range(n-1) for j in range(mm_-1)];o=nes('c',V,F,'y2');m=o.modifiers.new('s','SOLIDIFY');m.thickness=.012;uyg(o);yol([(.80*math.cos(t)*(1 if .7<t<2.7 else .99),s_*.76,.71+.80*math.sin(t)-.05) for t in np.linspace(math.radians(158),math.radians(38),16)],0.011,'y2',False,6)
    kutu((.10,s_*.47,1.02),(.10,.03,.66),'y2',.006);kutu((.05,s_*.36,.80),(.12,.26,.05),'y2',.008);kutu((.52,s_*.335,.62),(.62,.30,.020),'demir',.005);[kutu((.25+.045*i,s_*.335,.636),(.018,.27,.012),'demir',0) for i in range(13)];yol([(.80,s_*.20,.70),(.66,s_*.33,.60)],.014,'y2',False,6)
    # far: kaputun arkasında, iki yanda (01)
    yol([(.86,s_*.27,1.56),(.86,s_*.31,1.57),(.86,s_*.34,1.61)],.012,'y2',False);don((.86,s_*.345,1.665),'x',[(.010,-.058),(.034,-.050),(.052,-.024),(.058,.010),(.058,.024),(.053,.027)],'y2',22);don((.86,s_*.345,1.665),'x',[(.052,.025),(.034,.035),(.005,.040)],'far',22)
# direksiyon, kolon, gösterge, kollar, oturak, egzoz, çeki
q0=np.array((X(470),0,Z(322)));e1=np.array((.55,0,.83));e2=np.array((0,1.,0));RD=.225
def simit(P0,E1,E2,tk):
    n0=len(PAR);en=np.cross(E1,E2);C=lambda t,r,k=0:tuple(P0+r*(math.cos(t)*E1+math.sin(t)*E2)+en*k)
    yol([C(t,RD+.0012*math.cos(t*60)) for t in np.linspace(0,2*math.pi,73)[:-1]],.0135,'siyah',True,10)
    for t in(math.pi/2+.62,-math.pi/2-.62+2*math.pi,0.) if 0 else(math.radians(62),math.radians(-62),math.pi): yol([C(t,.03,.030),C(t,.10,.022),C(t,RD-.03,.006),C(t,RD,0)],.0115,'siyah',False,8)
    V=[];F=[];n=26;PR=((.036,-.05),(.046,-.02),(.050,.018),(.050,.036),(.043,.046),(.040,.0465),(.036,.050),(.012,.054))
    for r_,k in PR: V+=[C(2*math.pi*j/n,r_,k) for j in range(n)]
    F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(PR)-1) for j in range(n)]+[tuple(range(n)),tuple(range((len(PR)-1)*n,len(PR)*n))];nes('g',V,F,'gobek')
    for o in PAR[n0:]: o['tek']=tk
simit(q0,e1,-e2,1);simit(np.zeros(3),np.array((0,0,1.)),-e2,2)                                    # dışarıdan görünen; sürerken dönen (kendi ekseninde)
yol([tuple(q0+np.array((.83,0,-.55))*.04),(.60,0,Z(322)-.154)],.030,'y2',False,14)
# gösterge yüzü: eğik üst yarı, dik alt kutu; PN(u,v): 02 resminin pikselinden yere
PT,PB=np.array((.700,1.692)),np.array((.540,1.385));PD=(PB-PT)/np.linalg.norm(PB-PT);PL=np.linalg.norm(PB-PT);PE=math.degrees(math.atan2(-PD[0],-PD[1]));MM=.00087
def PN(u,v,dis=0.):
    t=(v-QY)*MM;y=(673-u)*MM
    if t<=PL: q_=PT+PD*t+np.array((PD[1],-PD[0]))*dis
    else: q_=PB+np.array((0,-(t-PL)))+np.array((-dis,0))
    return (float(q_[0]),y,float(q_[1]))
print('PANO eğim %.2f'%PE,'kadranlar',[tuple(round(c_-(X(685) if i==0 else 0),4) for i,c_ in enumerate(PN(k[0],k[1],.012))) for k in KDR])
VK=QY+PL/MM;KN=((400,215),(470,197),(600,186),(746,186),(876,197),(946,215),(975,330),(990,430),(1000,VK),(1000,690),(346,690),(346,VK),(356,430),(371,330));V=[PN(u,v) for u,v in KN];n=len(V);iu=[KN.index(k) for k in((1000,VK),(346,VK))]
V+=[(.78,y,z) for _,y,z in V];F=[tuple(list(range(0,iu[0]+1))+list(range(iu[1],n))),(iu[0],iu[0]+1,iu[0]+2,iu[1])]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)];nes('p',V,F,'pano')
yol([PN(u,v,.004) for u,v in KN[:9]]+[PN(1000,690,.004),PN(346,690,.004)]+[PN(u,v,.004) for u,v in KN[11:]],.007,'y2',True,6)
def pdon(u,v,P,ad,n=20,kp=True):                                                          # pano yüzüne dik dönel parça
    c=np.array(PN(u,v));nn=np.array(PN(u,v,1.))-c;a_=np.array((0,1.,0));b_=np.cross(nn,a_);V=[tuple(c+nn*k+r_*(math.cos(2*math.pi*j/n)*a_+math.sin(2*math.pi*j/n)*b_)) for r_,k in P for j in range(n)];m=(len(P)-1)*n
    return nes('d',V,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(P)-1) for j in range(n)]+([tuple(range(m,m+n))] if kp else []),ad)
for cx,cy,rr,*_ in KDR: k=rr*1.12*MM;pdon(cx,cy,((k,0),(k,.014),(k*.90,.016),(k*.86,.007),(k*.88,.0)),'krom',28,False)
for u,v in((543,363),(800,363),(933,460)): pdon(u,v,((.007,0),(.007,.012),(.016,.013),(.016,.026),(.010,.030)),'siyah',16)
pdon(418,480,((.030,0),(.030,.006),(.010,.008)),'siyah',18);c=np.array(PN(418,484,.014));kutu(tuple(c),(.018,.012,.055),'siyah',.004)
[pdon(u,v,((.010,0),(.010,.008),(.006,.010)),'demir',6) for u,v in((587,542),(757,542),(755,414),(807,420),(808,537))];kutu(PN(668,590,.02),(.05,.20,.24),'y2',.02);pdon(824,612,((.026,0),(.026,.012),(.010,.016),(.010,.040)),'krom',14);pdon(430,642,((.014,0),(.014,.010)),'krom',12)
yol([PN(868,462,.010),PN(930,405,.040),PN(985,350,.055),PN(1036,312,.060)],.0075,'krom',False,8);c=PN(1048,306,.062);don(c,'x',[(.008,-.022),(.019,-.012),(.022,0),(.019,.012),(.008,.022)],'siyah',14)      # el gazı
yol([PN(545,425,.050),PN(470,418,.055),PN(440,417,.056)],.006,'krom',False,8);yol([PN(445,417,.056),PN(380,414,.058)],.010,'siyah',False,8)
# yer kolları: siyah topuz, lastik körük
KL=(.30,.105,1.06)
def kol(P0,yn,tk):
    n0=len(PAR);P=lambda *a:tuple(np.array(a)*(1,yn,1)+P0);yol([P(0,0,0),P(-.005,.012,.10),P(.03,.070,.25),P(.06,.115,.36),P(.065,.125,.42)],.011,'y2',False,8);don(P(.065,.126,.44),'z',[(.008,-.026),(.022,-.016),(.027,0),(.022,.016),(.008,.026)],'siyah',16)
    for o in PAR[n0:]: o['tek']=tk
kol(np.array(KL),1,1);kol(np.zeros(3),1,3);kol(np.array(KL)*(1,-1,1),-1,0)
for s_ in(1,-1): don((KL[0],s_*KL[1],KL[2]),'z',[(.060,-.004),(.060,.008),(.046,.012),(.052,.020),(.038,.030),(.043,.038),(.030,.048),(.034,.056),(.020,.066),(.013,.074)],'siyah',18);kutu((KL[0],s_*KL[1],KL[2]),(.14,.13,.012),'y2',.003)
# pedallar: solda debriyaj, sağda iki fren; sağ yanda ayak gazı
def ped(x,y,z,w=.085,h=.055): D=np.array([[.80,0,.60],[0,1,0],[-.60,0,.80]]);kutu((x,y,z),(h*1.3,w,.016),'pedal',.004,D);yol([(x+.01,y,z-.01),(x+.06,y,z-.10),(x+.10,y*.92,z-.26)],.011,'y2',False,6)
ped(.52,.30,.90);ped(.52,-.28,.90);ped(.52,-.385,.90);ped(.62,-.44,.70,.055,.12)
# hidrolik kolları: oturağın sağında dişli kadran
for y_ in(-.30,-.345): yol([(.02+.10*math.cos(t),y_,1.10+.10*math.sin(t)) for t in np.linspace(.15,math.pi-.15,12)],.010,'y2',False,6)
kutu((.02,-.322,1.085),(.24,.08,.05),'y2',.008);yol([(.02,-.31,1.10),(.10,-.31,1.29)],.008,'krom',False,6);yol([(.10,-.31,1.29),(.13,-.31,1.36)],.013,'siyah',False,8);yol([(.02,-.335,1.10),(-.06,-.335,1.27)],.008,'krom',False,6);yol([(-.06,-.335,1.27),(-.09,-.335,1.34)],.013,'siyah',False,8)
don((.62,0,.98),'y',[(.105,-.29),(.112,-.30),(.112,-.42),(.105,-.43),(.03,-.435)],'y2',22)      # kayış kasnağı
# oturak: preslenmiş sac tekne, çatlak vinil minder, C yayı (03)
OX,OZ=X(398)+.03,Z(357);KS=((.225,.035,.165),(.20,.012,.205),(.12,-.018,.235),(0,-.028,.245),(-.10,-.012,.25),(-.165,.035,.25),(-.200,.11,.245),(-.222,.20,.225),(-.236,.275,.185),(-.240,.300,.13));m=17;V=[];F=[]
for i,(x_,z_,w_) in enumerate(KS):
    ar=min(1,max(0,(i-4)/2.))
    for j in range(m): u=-1+2*j/(m-1);k=abs(u)**3;V.append((OX+x_+ar*.085*k+(1-ar)*.0,u*w_,OZ+z_+(1-ar)*(.085*k if i>0 else .045*k)-(.018*(1-u*u) if i==0 else 0)))
F=[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(len(KS)-1) for j in range(m-1)];o=nes('o',V,F,'oturak');mo=o.modifiers.new('s','SOLIDIFY');mo.thickness=.010;uyg(o)
kn=[V[j] for j in range(m)]+[V[i*m+m-1] for i in range(1,len(KS))]+[V[(len(KS)-1)*m+j] for j in range(m-2,-1,-1)]+[V[i*m] for i in range(len(KS)-2,0,-1)];yol(kn,.009,'y2',True,8)
V=[];n=28;PR=((1.,-.012),(1.03,.006),(.98,.022),(.80,.034),(.45,.034),(.05,.030))
for r_,z_ in PR: V+=[(OX+.035+r_*.165*(abs(math.cos(2*math.pi*j/n))**.8)*(1 if math.cos(2*math.pi*j/n)>0 else -1),r_*.195*(abs(math.sin(2*math.pi*j/n))**.8)*(1 if math.sin(2*math.pi*j/n)>0 else -1),OZ-.005+z_+.05*(r_*math.sin(2*math.pi*j/n))**4) for j in range(n)]
nes('m',V,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(PR)-1) for j in range(n)]+[tuple(range((len(PR)-1)*n,len(PR)*n))],'vinil')
cs=[(OX+.10,OZ-.045),(OX-.02,OZ-.045),(OX+.13,OZ-.050),(OX+.185,OZ-.085),(OX+.195,OZ-.13),(OX+.17,OZ-.175),(OX+.10,OZ-.205),(OX-.04,OZ-.215),(OX-.12,OZ-.200)][1:]
for a,b in zip(cs,cs[1:]): a,b=np.array(a),np.array(b);dd=b-a;L=np.linalg.norm(dd);t=math.atan2(dd[1],dd[0]);kutu(((a[0]+b[0])/2,0,(a[1]+b[1])/2),(L+.006,.075,.012),'y2',0,np.array([[math.cos(t),0,-math.sin(t)],[0,1,0],[math.sin(t),0,math.cos(t)]]))
kutu((OX+.02,0,OZ-.235),(.20,.10,.03),'demir',.006);kutu((OX+.02,0,(OZ-.24+1.0)/2),(.12,.16,OZ-.24-1.0),'y2',.02)
don((X(617),0,0),'z',[(.034,Z(345)),(.034,Z(334)),(.074,Z(332)),(.076,Z(284)),(.040,Z(280)),(.034,Z(278)),(.034,Z(248)),(.026,Z(248))],'egz',20);kutu((X(612),0,Z(245)),(.10,.07,.008),'egz',.003,np.array([[.96,0,-.28],[0,1,0],[.28,0,.96]]));don((X(655),0,Z(341)),'z',[(.05,0),(.05,.03),(.03,.04)],'egz',18)
kutu((X(345),0,Z(497)),(.70,.07,.035),'dokum',.006);kutu((X(322),0,Z(490)),(.10,.09,.10),'dokum',.01);
for s_ in(1,-1):      # üç nokta askı (05)
    a,b=np.array((-.18,s_*.24,.50)),np.array((-.80,s_*.36,.42));kutu(tuple((a+b)/2),(float(np.linalg.norm(b-a)),.022,.075),'y2',.006,np.array([[.985,-s_*-.17*-1,0],[s_*-.17,.985,0],[0,0,1]]));don(tuple(b),'y',[(.045,-.02),(.045,.02)],'demir',16);yol([(-.10,s_*.22,1.02),(-.34,s_*.26,1.06)],.024,'y2',False,8);yol([(-.34,s_*.26,1.06),(-.40,s_*.285,.80)],.014,'demir',False,8);yol([(-.40,s_*.285,.80),(-.44,s_*.29,.50)],.021,'y2',False,8);yol([(-.12,s_*.14,.52),(-.25,s_*.20,.44),(-.42,s_*.27,.48)],.008,'demir',False,5)
don((-.13,0,1.03),'y',[(.045,-.26),(.045,.26)],'y2',14);yol([(-.32,0,.98),(-.44,0,1.12)],.020,'y2',False,8);yol([(-.44,0,1.12),(-.52,0,1.22)],.012,'krom',False,8);don((-.54,0,1.24),'y',[(.034,-.02),(.034,.02)],'demir',14)
# tekerler: arka lastikte ok biçimli dişler; jant yüzü çizimden
def teker(x,y,s_,r,w,rj,jad,dis):
    z=r;h=w/2;don((x,y,z),'y',[(rj,-h*.86),(r*.83,-h),(r*.93,-h*.94),(r*.955,-h*.6),(r*.96,0),(r*.955,h*.6),(r*.93,h*.94),(r*.83,h),(rj,h*.86)],'lastik',48,True);b=y+s_*h*.42
    n=40;V=[(x,b+s_*.03,z)]+[(x+rj*1.01*math.cos(2*math.pi*i/n),b+s_*(0 if 1 else 0),z+rj*1.01*math.sin(2*math.pi*i/n)) for i in range(n)]+[(x+rj*.80*math.cos(2*math.pi*i/n),b-s_*.03,z+rj*.80*math.sin(2*math.pi*i/n)) for i in range(n)];nes('j',V,[(1+i,1+(i+1)%n,1+n+(i+1)%n,1+n+i) for i in range(n)]+[(0,1+n+i,1+n+(i+1)%n) for i in range(n)],jad+('|%.4f|%.4f|%.4f'%(x,z,rj)))
    don((x,b,z),'y',[(rj*1.02,-.02*s_),(rj*1.03,.05*s_),(rj*.97,.055*s_),(rj*.95,0)],'sari',40,True);don((x,b,z),'y',[(rj*.13,-.02*s_),(rj*.13,.055*s_),(rj*.09,.065*s_)],'demir',16)
    if dis:
        for i in range(dis):
            for q_ in(1,-1):
                a0=2*math.pi*(i+(.5 if q_<0 else 0))/dis;V=[];
                for u in(0,.5,1.):
                    a=a0+u*.24;yy=q_*(h*.04+u*h*.92);rr=r*(1.0-.045*u*u);c_=np.array((math.cos(a),0,math.sin(a)));tn=np.array((-math.sin(a),0,math.cos(a)))
                    for dr,dt in((-.055,-.046),(0,-.028),(0,.028),(-.055,.046)): V.append(tuple(np.array((x,y+yy,z))+c_*(rr+dr)+tn*dt))
                nes('d',V,[(i_*4+j,i_*4+j+1,(i_+1)*4+j+1,(i_+1)*4+j) for i_ in(0,1) for j in range(3)]+[(0,1,2,3),(8,9,10,11)],'dis|%d'%(i*2+(q_<0)))
    else: [don((x,y+d_,z),'y',[(r*.95,-.012),(r,-.009),(r,.009),(r*.95,.012)],'lastik',40,True) for d_ in(-h*.55,0,h*.55)]
for s_ in(1,-1): teker(0,s_*.84,s_,.71,.36,.475,'jarka',20);nt_=len(PAR);teker(X(685),s_*.76,s_,.356,.15,.215,'jon',0);[o.__setitem__('tek',4 if s_>0 else 5) for o in PAR[nt_:]];[don((.385*math.cos(k),s_*(.84+.07),.71+.385*math.sin(k)),'y',[(.020,-.03),(.020,.022),(.014,.026)],'demir',6) for k in np.linspace(0,2*math.pi,9)[:-1]];kutu((X(685),s_*.52,.40),(.01,.01,.01),'demir',0) if 0 else None
# ---- UV
MT=bpy.data.materials.new('DV_Traktor')
def pw(c):
    t=(c.z-PT[1])/PD[1] if c.z>=PB[1]-1e-4 else PL+PB[1]-c.z
    return bol('pano',(673-c.y/MM-QX)/655,t/MM/505)
def iz(ad,a_,b_): x0,y0,x1,y1=P4[ad];return bol(ad,(a_-x0)/(x1-x0),(b_-y0)/(y1-y0))
for o in PAR:
    me=o.data;l=me.uv_layers.new(name='UV0');r_=o['renk'];jt=r_.split('|');bb=[min(v.co[i] for v in me.vertices) for i in range(3)],[max(v.co[i] for v in me.vertices) for i in range(3)]
    for f in me.polygons:
        n=f.normal
        for i in f.loop_indices:
            c=me.vertices[me.loops[i].vertex_index].co
            if r_=='mot': w=bol('mot',((2.344-c.x)/.001427+5)/1262,((1.648-c.z)/.001478+5)/705)
            elif jt[0]=='dis': k=int(jt[1]);d_=[max(bb[1][q_]-bb[0][q_],1e-4) for q_ in range(3)];w=bol('lug',(.02 if k%2 else .52)+.42*(c.y-bb[0][1])/d_[1],.05+.25*(k//2%4)+.16*((math.atan2(c.z-.71,c.x)*9)%1.))
            elif r_ in('y2','demir'):
                d_=[max(bb[1][k]-bb[0][k],1e-4) for k in range(3)];h_=(hash((round(bb[0][0],3),round(bb[0][2],3)))%97)/97.;ks=(1.1,.62) if r_=='y2' else (.6,.34);ea,eb=((1,2) if abs(n.x)>.62 else (0,1) if abs(n.z)>.62 else (0,2));wa,wb=min(1,d_[ea]/ks[0]),min(.92,d_[eb]/ks[1]);w=bol(r_,h_*(1-wa)+wa*(c[ea]-bb[0][ea])/d_[ea],.04+(1-h_)*(.92-wb)+wb*(1-(c[eb]-bb[0][eb])/d_[eb]))
            elif r_=='boya': w=iz('yan',424+c.x/S_,546-c.z/S_) if abs(n.y)>.45 else iz('ust',1178-c.y/S_,(204+(718-(424+c.x/S_))*(400-204)/(718-494))) if n.z>.45 else iz('on',166+c.y/S_*(1 if 1 else -1),546-c.z/S_) if n.x>.4 else bol('koyuyesil',.5+c.y,.5+c.z*.3)
            elif r_=='gobek': w=bol('siyah',.2+.5*(i%7)/7,.5)
            elif r_=='vinil': w=bol('vinil',.5-c.y/.42,.5-(c.x-OX-.035)/.36)
            elif len(jt)>1: q_=[float(t) for t in jt[1:]];w=bol(jt[0],.5+(c.x-q_[0])/q_[2]/2*.99,.5-(c.z-q_[1])/q_[2]/2*.99)
            elif r_=='pano': w=pw(c) if n.x<-.5 else bol('y2',.1+(c.x-.5)*.8,.1+(1.75-c.z)*.8)
            elif r_=='oturak': w=bol('y2',.05+(c.y+.27)*.85,.35-(c.x-OX)*.6-(c.z-OZ)*.8+.12)
            else: d_=[max(bb[1][k]-bb[0][k],1e-4) for k in range(3)];a_=[(c[k]-bb[0][k])/d_[k] for k in range(3)];w=bol(r_,a_[0] if abs(n.x)<.7 else a_[1],a_[2] if abs(n.z)<.7 else a_[1])
            l.data[i].uv=w
    me.materials.clear();me.materials.append(MT)
from mathutils import Matrix as MX,Vector
def birlestir(L,ad,kay,golge=False,yz=(0,0)):
    C=[]
    for o in L: k=o.copy();k.data=o.data.copy();sc.collection.objects.link(k);C.append(k)
    if golge:
        gp=bpy.data.meshes.new('gp');gp.from_pydata([(-1.0,-1.2,.012),(2.8,-1.2,.012),(2.8,1.2,.012),(-1.0,1.2,.012)],[],[(0,1,2,3)]);l=gp.uv_layers.new(name='UV0');[setattr(l.data[i],'uv',t) for i,t in enumerate(((0,0),(1,0),(1,1),(0,1)))];gp.materials.append(bpy.data.materials.get('TN_Golge') or bpy.data.materials.new('TN_Golge'));go_=bpy.data.objects.new('gp',gp);sc.collection.objects.link(go_);C.append(go_)
    bpy.ops.object.select_all(action='DESELECT');[k.select_set(True) for k in C];bpy.context.view_layer.objects.active=C[0];bpy.ops.object.join();o=bpy.context.object;o.name=o.data.name=ad
    for f in o.data.polygons: f.use_smooth=True
    b=bmesh.new();b.from_mesh(o.data);[e.__setattr__('smooth',e.calc_face_angle(0)<.62) for e in b.edges];b.to_mesh(o.data);b.free();o.data.transform(MX.Scale(100,4)@MX.Translation((kay,*yz)));bpy.ops.object.select_all(action='DESELECT');o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=KD+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print(ad,'üçgen',sum(len(p.vertices)-2 for p in o.data.polygons),flush=True);return o
OD=-X(685);tk=lambda *k:[o for o in PAR if o.get('tek',0) in k]
D_=birlestir(tk(0,1),'SM_DV_Traktor',OD,True);K_=birlestir(tk(0),'SM_DV_Kabin5',OD);W_=birlestir(tk(2),'SM_DV_Direksiyon5',0);L_=birlestir(tk(3),'SM_DV_Vites5',0);T_=birlestir(tk(4),'SM_DV_OnTeker5',OD,False,(-.76,-.356))      # ön teker: döner ve direksiyonla kırılır; sağdaki aynısının 180 derece dönmüşü
if 'bak' in sys.argv:
    for o in PAR: o.hide_render=True
    im=bpy.data.images.load(KD+'T_DV_Traktor.png');im.alpha_mode='CHANNEL_PACKED';MT.use_nodes=True;t=MT.node_tree;p=t.nodes['Principled BSDF'];x=t.nodes.new('ShaderNodeTexImage');x.image=im;t.links.new(x.outputs[0],p.inputs[0]);t.links.new(x.outputs[1],p.inputs['Roughness'])
    D_.hide_render=True;T_.hide_render=True;[setattr(o,'scale',(.01,.01,.01)) for o in(K_,W_,L_)];W_.rotation_euler=(0,math.radians(33.5),0);W_.location=(-1.72,0,1.792);L_.location=(-1.91,-.16,1.17)
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.82,.95,1);w.node_tree.nodes['Background'].inputs[1].default_value=.7;l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN'));l.data.energy=3.2;l.rotation_euler=(.8,.35,.6);sc.collection.objects.link(l)
    c=bpy.data.cameras.new('c');q=bpy.data.objects.new('c',c);sc.collection.objects.link(q);sc.camera=q;sc.render.engine='CYCLES';sc.cycles.samples=12;sc.render.resolution_x=900;sc.render.resolution_y=560;sc.render.image_settings.file_format='JPEG'
    sc.cycles.samples=24;c.clip_start=.03;gz=bpy.data.meshes.new('z');gz.from_pydata([(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],[],[(0,1,2,3)]);gm=bpy.data.materials.new('z');gm.use_nodes=True;gm.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.20,.15,.10,1);gz.materials.append(gm);sc.collection.objects.link(bpy.data.objects.new('z',gz))
    LV=(KL[0]-X(685),KL[1],KL[2]);L_.location=LV;print('KOL',LV,'DIREKSIYON',(X(470)-X(685),0,Z(322)))
    for ad,yer,bak_,ac in(('traktor_surucu',(-2.20,0,2.30),(-1.25,0,1.50),82),('traktor_sol',(1.6,3.6,1.7),(-1.05,0,.85),46),('traktor_arka',(-4.6,-2.6,1.9),(-1.2,0,.9),46)):
        c.angle=math.radians(ac);q.location=yer;q.rotation_euler=(Vector(bak_)-q.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath='/tmp/x/'+ad+'.jpg';bpy.ops.render.render(write_still=True)
