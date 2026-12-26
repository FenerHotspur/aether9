# İSMÆND: 1964 dondurma arabası. Dış: ciftlik/asil/4k/01 ana resim, yan ve ön yüz resimden düzleştirildi (tekerler daire çıkıyor: yatay .740, dikey .726 m); arka: 02; iç: Paketler_2612/dondurma/asil/01..06. -> Paket/Dis/SM_DV_{Ismaend,Kabin6,Direksiyon6,Vites6,IsKapak}.fbx + T_DV_Ismaend.png.  python3 Tools/a9_ismaend.py [bak]
# Eksen: ön dingil x=0, +X ön, +Y sol, yer z=0, metre. Çizimde 1 birim 6,48 mm (dingil arası 2,60 m, teker .363 m). Satış penceresi sağda (kaldırım yanı). Adı sahibinin: büyük İ, æ.
import bpy,bmesh,math,sys,numpy as np,cv2
from mathutils.geometry import tessellate_polygon
from mathutils import Vector,Matrix as MX
R='/home/claude/aether9/';KD=R+'Kaynak_Varliklar/Paket/Dis/';P2=R+'Kaynak_Varliklar/Paketler_2612/';rg=np.random.default_rng(1964)
I4=cv2.imread(P2+'ciftlik/asil/4k/02_ice_cream_truck_turnaround_4k.png').astype('f');k4=940*3.84/1900.;x40,y40=20*3.84,185*3.84
K1,K2,K3,K4,K5,K6=[cv2.imread(P2+'dondurma/asil/'+n+'.jpg').astype('f') for n in('01_kokpit','02_gogus','03_koltuk_vites','04_arka_bolum','05_esya','06_yuzeyler_2x2')]
SM=.00648
X=lambda u:(u-1001)*SM
Z=lambda v:(443-v)*SM
g=lambda h,w,s:(lambda a:a/a.std())(cv2.GaussianBlur(rg.normal(0,1,(h//max(1,int(s/6))+2,w//max(1,int(s/6))+2)).astype('f'),(0,0),s/max(1,int(s/6)))) if s<6 else cv2.resize((lambda a:a/a.std())(cv2.GaussianBlur(rg.normal(0,1,(h//int(s/3)+2,w//int(s/3)+2)).astype('f'),(0,0),3)),(w,h),interpolation=cv2.INTER_CUBIC)
def gg(h,w,s): a=g(h,w,s);a=a if a.shape==(h,w) else cv2.resize(a,(w,h));return a
W_,H_=4096,4096;A=np.zeros((H_,W_,4),'uint8');A[:]=(90,90,90,150);Y={}
def koy(ad,t,x,y,w,h,a=120):
    t=cv2.resize(t.astype('f'),(w,h),interpolation=cv2.INTER_AREA if w<=t.shape[1] else cv2.INTER_CUBIC);A[y:y+h,x:x+w,:3]=np.clip(t,0,255);A[y:y+h,x:x+w,3]=a if np.isscalar(a) else np.clip(cv2.resize(a.astype('f'),(w,h)),0,255);Y[ad]=(x,y,w,h)
KREM,MAVI,KIRM=np.float32((196,214,222)),np.float32((186,166,128)),np.float32((58,58,158))      # BGR
sw=K6[384:752,880:1340];sw=sw/np.maximum(cv2.GaussianBlur(sw,(0,0),40),1)                                # sac: perçinsiz bölge, yalnız çizik ve pas ayrıntısı
def sac(h,w,renk,px):                                                             # px: piksel/metre; boyalı sac: ışık lekesi, akıntı, pas çiçeği, ince çizik
    t=np.ones((h,w,3),'f')*renk;d=cv2.resize(sw,(int(1.05*px),int(.84*px)));d=np.tile(np.vstack([np.hstack([d,d[:,::-1]]),np.hstack([d[::-1],d[::-1,::-1]])]),(h//(2*d.shape[0])+1,w//(2*d.shape[1])+1,1))[:h,:w];t=t*(1+(d-1)*.75)
    t*=(1+.030*gg(h,w,px*.45)+.018*gg(h,w,px*.05)+.012*rg.normal(0,1,(h,w)))[...,None];ak=np.clip(cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=px*.004,sigmaY=px*.12)*px*.045-1.1,0,1)[...,None];return t*(1-.22*ak)+np.float32((70,96,128))*.22*ak
def pas(t,m,k=1.): m=np.clip(m,0,1)[...,None]*k;return t*(1-m)+np.float32((44,66,104))*(.75+.35*rg.random(t.shape[:2]))[...,None]*m
from PIL import Image,ImageDraw,ImageFont
import glob
FT=R+'Content/Slate/Fonts/';Fn=lambda z,ad='BarlowCondensed-Medium.ttf':ImageFont.truetype(FT+ad,int(z))
PX=470;U0,U1,V0,V1=440,1112,58,392;w,h=int((U1-U0)*SM*PX),int((V1-V0)*SM*PX);up=lambda u:(u-U0)*SM*PX;vp=lambda v:(v-V0)*SM*PX
I1=cv2.imread(P2+'ciftlik/asil/4k/01_ice_cream_truck_hero_4k.png').astype('f');RK=3840/1344.;RP=lambda *a:np.float32([[(190+x/2)*RK,(60+y/2)*RK] for x,y in a])
def duz(Q,D,w,h): return cv2.warpPerspective(I1,cv2.getPerspectiveTransform(np.float32(D),RP(*Q)),(int(w),int(h)),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
YH=cv2.getPerspectiveTransform(RP((1150,225),(1865,273.6),(1150,788),(1865,749)),np.float32([[0,1],[1,1],[0,0],[1,0]]));YN=np.float32([[-1/2.5052,0,-.42],[0,1/1.3145,-.9577/1.3145],[0,0,1]])      # yan yüz: metre -> resim
def yanres(x0,z1,px,w,h): return cv2.warpPerspective(I1,(np.linalg.inv(YH)@YN@np.float32([[1/px,0,x0],[0,-1/px,z1],[0,0,1]])).astype('f'),(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
def dolgu(t,m,ay=1.):                                                               # maskeli yeri çevrenin rengi ve boya dokusuyla kapatır
    k=8;m=cv2.dilate(m,np.ones((9,9),'uint8'));kc=cv2.resize(t,(t.shape[1]//k,t.shape[0]//k),interpolation=cv2.INTER_AREA);km=(cv2.resize(m.astype('f'),(kc.shape[1],kc.shape[0]),interpolation=cv2.INTER_AREA)>8)|(((kc[...,2]-kc[...,1])>42)|(kc[...,0]>kc[...,2]-4))&(cv2.dilate(cv2.resize(m,(kc.shape[1],kc.shape[0])),np.ones((25,25),'uint8'))>0);km=cv2.dilate(km.astype('uint8')*255,np.ones((3,3),'uint8'));f=cv2.inpaint(np.clip(kc,0,255).astype('uint8'),km,6,cv2.INPAINT_TELEA).astype('f');f=cv2.GaussianBlur(f,(0,0),3)
    b=sac(t.shape[0],t.shape[1],np.float32((200,200,200)),470)/200.;f=cv2.resize(f,(t.shape[1],t.shape[0]),interpolation=cv2.INTER_CUBIC)*(1+(b/cv2.GaussianBlur(b,(0,0),60)-1)*ay);a=cv2.GaussianBlur(m.astype('f')/255,(0,0),3)[...,None];return t*(1-a)+f*a
def yan(sag):
    t=yanres((U0-1001)*SM,(443-V0)*SM,PX,w,h);m=np.zeros((h,w),'uint8');b=lambda *a:cv2.fillPoly(m,[np.int32([[up(q),vp(r)] for q,r in a])],255)
    b((436,99),(738,99),(738,112),(732,172),(715,172),(715,276),(476,276),(476,236),(436,236));b((717,148),(833,148),(833,226),(717,226));b((924,118),(968,118),(968,236),(924,236))      # tente, raf, yazı, ayna
    kap=t.copy();t=dolgu(t,m)
    t[:int(vp(97.5))]=kap[:int(vp(97.5))];q=slice(int(up(942)),int(up(955)));t[int(vp(118)):int(vp(236)),q]=np.minimum(t[int(vp(118)):int(vp(236)),q],250)
    cv2.line(t,(int(up(951.5)),int(vp(100))),(int(up(951.5)),int(vp(300))),(112,128,134),2,cv2.LINE_AA);cv2.line(t,(int(up(843)),int(vp(125.5))),(int(up(951)),int(vp(125.5))),(112,128,134),2,cv2.LINE_AA)      # kapı çizgileri
    mm=np.zeros((h,w),'uint8');cv2.rectangle(mm,(0,0),(w,int(vp(76))),255,-1);cv2.rectangle(mm,(int(up(985)),0),(w,int(vp(100))),255,-1);t=dolgu(t,mm)
    I_=Image.new('L',(w,h),0);G_=Image.new('L',(w,h),0);d=ImageDraw.Draw(I_);d2=ImageDraw.Draw(G_)
    def yz(tx,cu,cv,gen,st,go):
        f=Fn(100);f=Fn(100*gen/f.getlength(tx));[dd.text((up(cu)+o,vp(cv)+o),tx,font=f,fill=255,anchor='mm',stroke_width=st) for dd,o in((d2,go),(d,0))]
    if sag: yz('İsmænd',776,176,.70*PX,4,7);yz('ICE CREAM',776,212,.60*PX,1,3)
    else: yz('İsmænd',646,170,1.98*PX,9,15);yz('ICE CREAM  *  CONES  *  POPS',646,250,1.70*PX,2,4)
    if not sag: I_=I_.transpose(Image.FLIP_LEFT_RIGHT);G_=G_.transpose(Image.FLIP_LEFT_RIGHT);a_=int(round(2*up(646)-w));I_=Image.fromarray(np.roll(np.asarray(I_),a_,1));G_=Image.fromarray(np.roll(np.asarray(G_),a_,1))      # soldan bakanın okuduğu yön
    yp=np.clip(1.15-.5*np.clip(gg(h,w,7)-1.1,0,1)-.25*np.clip(gg(h,w,2.)-1.6,0,1),0,1);gz=(np.asarray(G_).astype('f')/255*yp)[...,None];kz=(np.asarray(I_).astype('f')/255*yp)[...,None];is_=(t/np.maximum(cv2.GaussianBlur(t,(0,0),30),1)).mean(2,keepdims=True);t=t*(1-gz)+np.float32((188,170,138))*is_*gz;t=t*(1-kz)+KIRM*1.08*is_*(1+.05*gg(h,w,40))[...,None]*kz
    return t
# ön yüz (y ±.935, z .49-1.06), ön cam yüzü (y ±.935, v 97-233), kaput, tampon: sağ yarısı resimden, öbürü aynası
fz=lambda z:(1.06-z)*1000/.57
def ayna(q): return np.hstack([q[:,::-1],q])
ORT=284.;onq=duz(((284,838+ (864-838)*(284-110)/360.),(470,864),(284,912+(944-912)*(284-110)/358.),(468,944)),((0,fz(.85)),(.64*760/.935,fz(.85)),(0,fz(.71)),(.64*760/.935,fz(.71))),760,1000);cv2.imwrite('/tmp/x/onq.jpg',onq)
vz=lambda v:(v-97)*1000/136.;cmq=duz(((527,318),(779,307),(469,599),(722,600)),((.02*760/.935,vz(128)),(.83*760/.935,vz(128)),(.02*760/.935,vz(225)),(.83*760/.935,vz(225))),760,1000);cv2.imwrite('/tmp/x/cmq.jpg',cmq)
kpq=duz(((430,628),(700,640),(284,768),(500,778)),((0,0),(760,0),(0,500),(760,500)),760,500);tmq=duz(((285,980),(565,1003),(285,1062),(565,1090)),((0,0),(760,0),(0,220),(760,220)),760,220)
sagt=yan(True);koy('sag',sagt,0,0,w,h,105);koy('sol',yan(False)[:,::-1],0,h+4,w,h,105);YB=2*h+8
print('yan',w,h,'altı',YB)
def kes4(u0,v0,u1,v1): return I4[int(y40+v0*k4):int(y40+v1*k4),int(x40+u0*k4):int(x40+u1*k4)]
def arka_sil(t):
    u=t.astype('uint8');bg=((u.min(2)>200)&((u.max(2).astype(int)-u.min(2))<14)&(t[...,0]>=t[...,2])).astype('uint8');bg=cv2.dilate(bg,np.ones((3,3),'uint8'),iterations=3);_,lb=cv2.distanceTransformWithLabels(bg,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);yy,xx=np.where(bg==0);m=np.zeros(lb.max()+1,int);m[lb[yy,xx]]=np.arange(len(yy));i=m[lb];t=t[yy[i],xx[i]];return t+(t-cv2.GaussianBlur(t,(0,0),2.2))*.9
koy('on',ayna(onq),0,YB,1000,560,100);koy('onalin',ayna(cmq),0,YB+564,1000,500,105);
ar=arka_sil(kes4(1190,62,1498,392))*np.float32((.92,.965,.985));rs=lambda v:int((v-62)/330.*ar.shape[0]);ar[rs(296):rs(337)]*=MAVI/KREM;ar[rs(278):rs(296)]=ar[rs(278):rs(296)]*(KIRM/KREM)*1.05;koy('arka',ar,1004,YB,1000,1068,105);koy('teker',yanres(-.3675-.012,.363+.3675+.004,460/.735,460,460),2008,YB,460,460,150)
koy('krem',sac(700,900,KREM,PX),2008,YB+464,900,600,110);koy('mavi',sac(300,400,MAVI,PX),2472,YB,400,300,110);koy('kirmizi',sac(150,400,KIRM*1.05,PX),2472,YB+304,400,150,95);koy('kaput',ayna(kpq),0,3600,1000,330,110);koy('tampon',ayna(tmq),1004,3600,1000,146,60)
XR=w+8                                                                              # sağ sütun: iç
koy('deri',K6[6:372,150:662],XR,0,700,500,150);koy('paspas',K6[16:368,684:1334],XR,504,700,380,225);koy('celik',K6[384:750,8:664],XR,888,700,390,75);koy('icsac',K6[384:750,680:1340]*np.float32((.93,.93,.93)),XR,1282,700,390,140)
koy('gogus',K2[200:500,890:1300],XR+704,0,840,560,115);koy('klima',K2[508:668,884:1210],XR+704,564,500,246,120);koy('dolap',K5[258:416,505:838],XR+704,814,700,332,80);koy('dolapkapak',K5[128:238,664:822],XR+704,1150,330,230,95);koy('buz',K5[138:232,528:660],XR+1038,1150,330,230,140)
koy('kutu',K5[452:568,92:220],XR+704,1384,240,220,230);koy('kulah',K4[232:328,0:52],XR+948,1384,110,200,215);koy('kap',K5[470:640,750:826],XR+1062,1384,110,240,190);koy('tahta',K5[450:510,905:1060],XR+1176,1384,240,120,190)
koy('tente',np.tile(np.float32([[[228,232,232]]*50+[[178,150,104]]*50]),(120,6,1))*(1+.06*gg(120,600,20)+.05*gg(120,600,1.5))[...,None],XR+704,1628,600,120,225)
from PIL import ImageFilter
L_=Image.new('RGB',(520,640),(40,44,42));dl=ImageDraw.Draw(L_);r_=np.random.default_rng(3)
for i,(a,b) in enumerate((('SUGAR','CONE 15c'),('ORANGE','POP 10c'),('İSMÆND','SPECIAL 25c'))): dl.text((260,70+200*i),a,font=Fn(92),fill=(226,226,214),anchor='mm');dl.text((260,150+200*i),b,font=Fn(76),fill=(240,214,150),anchor='mm')
t=np.asarray(L_)[:,:,::-1].astype('f');t=t*np.clip(1.05-.25*np.clip(gg(640,520,3)-.6,0,1),0,1)[...,None]+10*np.clip(gg(640,520,40),0,2)[...,None];koy('tahtayazi',t,2008,3600,260,320,225)
D_=dict(krom=((198,202,202),46),lastik=((32,33,34),225),siyah=((28,28,29),120),ivory=((186,200,206),95),alt=((38,42,44),215),cam=((120,112,100),30),turuncu=((34,104,218),60),kirlens=((40,34,170),55),far=((214,218,214),40),pirinc=((84,142,178),70),celik2=((132,136,138),110),kablo=((24,24,26),160),beyaz=((226,232,232),160),icpas2=((118,132,146),140),icpas=((60,74,96),225),vanilya=((178,222,240),190),cilek=((150,140,226),190),cikolata=((44,64,96),190),mint=((186,214,170),190))
for i,(ad,(c,al)) in enumerate(D_.items()):
    hh,ww=150,220;t=np.float32(c)[None,None]*(1+.04*gg(hh,ww,14)+.03*gg(hh,ww,1.3))[...,None];x_,y_=(i%9)*226,YB+1076+(i//9)*156;A[y_:y_+hh,x_:x_+ww,:3]=np.clip(t,0,255);A[y_:y_+hh,x_:x_+ww,3]=al;Y[ad]=(x_,y_,ww,hh)
# göstergeler: 02'deki krem pano; yüzler yeniden, ibre oyunda
pn=sac(420,860,KREM*.94,900);GQ=(('hiz',430,205,132,[str(q) for q in range(0,100,10)],-135,135,45),('yakit',165,250,72,['E','1/2','F'],-60,60,8),('isi',235,112,72,['100','180','260'],-60,60,8),('yag',625,112,72,['0','30','60'],-60,60,8),('amper',700,250,72,['30','0','30'],-60,60,8))
cv2.rectangle(pn,(40,24),(820,392),tuple(float(q) for q in KREM*.70),4,cv2.LINE_AA)
for ad,cx,cy,rr,L,a0,a1,n in GQ:
    q=2*rr*2;I_=Image.new('RGB',(q,q),(200,204,202));dr=ImageDraw.Draw(I_);c=q/2;dr.ellipse([c*.10,c*.10,q-c*.10,q-c*.10],fill=(30,31,30));ro=c*.84
    for i in range(n+1): a=math.radians(a0+(a1-a0)*i/n);b_=i%max(n//(len(L)-1),1)==0;u=(math.sin(a),-math.cos(a));kk=.80 if b_ else .88;dr.line([c+u[0]*ro,c+u[1]*ro,c+u[0]*ro*kk,c+u[1]*ro*kk],fill=(224,218,196),width=max(2,int(ro*.026)))
    for i,t_ in enumerate(L): a=math.radians(a0+(a1-a0)*i/(len(L)-1));dr.text((c+math.sin(a)*ro*.62,c-math.cos(a)*ro*.62),t_,font=Fn(ro*.22),fill=(224,218,196),anchor='mm')
    dr.text((c,c+ro*.42),dict(hiz='M P H',yakit='FUEL',isi='TEMP',yag='OIL',amper='AMP')[ad],font=Fn(ro*.18),fill=(196,190,170),anchor='mm');t=cv2.resize(np.asarray(I_)[:,:,::-1].astype('f'),(2*rr,2*rr),interpolation=cv2.INTER_AREA);yy,xx=np.mgrid[0:2*rr,0:2*rr];m=np.clip(rr-1-np.hypot(xx-rr,yy-rr),0,1)[...,None];s_=pn[cy-rr:cy+rr,cx-rr:cx+rr];s_[:]=s_*(1-m)+t*m
koy('pano',pn,2912,YB,860,420,90)
cv2.imwrite(KD+'T_DV_Ismaend.png',A)
bol=lambda ad,a_,b_:(lambda x,y,w,h:((x+2+min(max(a_,0),1)*(w-4))/W_,1-(y+2+min(max(b_,0),1)*(h-4))/H_))(*Y[ad])
s=open(R+'Tools/a9_dv_kamyonet.py',encoding='utf-8').read();bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;PAR=[]
exec(s[s.index("def nes(ad,V,F,m):"):s.index("def kesit(ST,ad")]);exec(s[s.index("def yol(P,r_,ad"):s.index("for s in(-1,1):\n    for x in(0,-DB): yol([")])
_n=nes;TK='g'                                                                       # g gövde (içte ve dışta), d yalnız dıştan, i yalnız içten, w direksiyon, v vites, k dondurucu kapağı
def nes(ad,V,F,m): o=_n(ad,V,F,m);o['tk']=TK;return o
def tk(t): global TK;TK=t
def eks(c,yon,P,ad,n=24):
    c=np.array(c,float);t=np.array(yon,float);t/=np.linalg.norm(t);u=np.cross(t,(0,1.,0) if abs(t[1])<.9 else (1.,0,0));u/=np.linalg.norm(u);w=np.cross(t,u);V=[tuple(c+t*k+r*(math.cos(2*math.pi*j/n)*u+math.sin(2*math.pi*j/n)*w)) for r,k in P for j in range(n)];m=(len(P)-1)*n
    return nes('e',V,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(P)-1) for j in range(n)]+[tuple(range(n)),tuple(range(m,m+n))],ad)
def lev(P,H,f3,ad):                                                               # delikli düzlem levha: P dış, H delikler (2B); f3: 2B -> 3B
    L=[[Vector((a,b,0)) for a,b in q] for q in [P]+H];tr=tessellate_polygon(L);pt=[p for q in L for p in q];return nes('l',[f3(p.x,p.y) for p in pt],[tuple(t) for t in tr],ad)
def yv(x0,y0,x1,y1,r,n=4): o=[]; [o.extend([(cx+r*math.cos(a),cy+r*math.sin(a)) for a in np.linspace(a0,a0+math.pi/2,n+1)]) for cx,cy,a0 in((x1-r,y1-r,0),(x0+r,y1-r,math.pi/2),(x0+r,y0+r,math.pi),(x1-r,y0+r,1.5*math.pi))];return o
HW=.935;ZR=Z(66);ZK=Z(96)                                                          # yarı genişlik; tavan; yan duvarın üstü
kemer=lambda cu,r:[(X(cu)+r*math.cos(a),Z(388)+r*math.sin(a)) for a in np.linspace(math.pi,0,17)]
DIS=[(X(447),Z(389))]+kemer(600,.415)+[(X(690),Z(389)),(X(840),Z(389)),(X(905),Z(387))]+kemer(1001,.415)+[(X(1094),Z(374)),(X(1096),Z(284)),(X(1072),Z(284)),(X(1025),Z(246)),(X(1021),Z(233)),(X(984),Z(97)),(X(447),Z(97))]
dl=lambda *a:[(X(u),Z(v)) for u,v in a]
KP=yv(X(855),Z(225),X(941),Z(134),.06);KE=[(X(u),Z(v)) for u,v in((959,223),(1000,224),(1003,216),(984,133),(975,128),(966,128),(959,136))];SP=[(X(531),Z(243)),(X(714),Z(243)),(X(714),Z(126)),(X(531),Z(126))]
for s_ in(-1,1):
    f=lambda a,b,s_=s_:(a,s_*HW,b);lev(DIS,[KP,KE]+([SP] if s_<0 else []),f,'sag' if s_<0 else 'sol')
    fi=lambda a,b,s_=s_:(a,s_*(HW-.05),b);IC=[(X(452),.62),(X(980),.62),(X(1012),Z(262)),(X(1016),Z(228)),(X(981),Z(99)),(X(935),Z(99)),(X(452),Z(99))];lev(IC,[KP,KE]+([SP] if s_<0 else []),fi,'icsac')
    for D in(KP,KE)+((SP,) if s_<0 else ()):
        n=len(D);nes('p',[(a,s_*HW,b) for a,b in D]+[(a,s_*(HW-.05),b) for a,b in D],[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],'siyah' if D is not SP else 'celik2');yol([(a,s_*(HW+.004),b) for a,b in D],.012,'siyah' if D is not SP else 'celik2',True,6)
    kutu(((X(454)+X(835))/2,s_*(HW+.014),Z(286.5)),(X(835)-X(454),.034,.122),'bant',.014);yol([(X(458),s_*(HW+.030),Z(286.5)),(X(831),s_*(HW+.030),Z(286.5))],.022,'kirmizi',False,8)
    for a,b in((454,522),(664,835)): kutu(((X(a)+X(b))/2,s_*(HW+.012),Z(383.5)),(X(b)-X(a),.030,.070),'kirmizi',.012)
    for cu in(600,1001): yol([(a,s_*(HW+.004),b) for a,b in kemer(cu,.442)],.030,'kirmizi',False,8);V=[(a,s_*y,b) for y in(HW,HW-.34) for a,b in kemer(cu,.415)];nes('k',V,[(j,j+1,18+j,17+j) for j in range(16)],'alt')
    kutu((X(938),s_*(HW+.022),Z(245)),(.045,.030,.16),'krom',.012);kutu((X(468),s_*(HW+.012),Z(112)),(.10,.024,.032),'kirlens',.008);kutu((X(466),s_*(HW+.012),Z(349)),(.09,.024,.038),'kirlens',.005);kutu((X(1057),s_*(HW+.012),Z(293)),(.095,.024,.042),'turuncu',.008);eks((X(1057),s_*HW,Z(314)),(0,s_,0),[(.036,0),(.036,.014),(.018,.024)],'turuncu',16);kutu((X(971),s_*(HW+.006),Z(276)),(.085,.014,.20),'krem',.02);yol([(X(842),s_*(HW+.004),Z(98)),(X(842),s_*(HW+.004),Z(389))],.013,'krem',False,6)
    yol([(X(897),s_*(HW-.012),Z(134)),(X(897),s_*(HW-.012),Z(225))],.010,'krom',False,6)
    # ayna: iki kollu, dik krom kutu
    y0=s_*(HW+.19);yol([(X(1000),s_*HW,Z(140)),(X(1006),y0,Z(150)),(X(1006),y0,Z(232)),(X(1000),s_*HW,Z(238))],.008,'krom',False,6);kutu((X(1006),y0+s_*.03,Z(178)),(.045,.15,.23),'krom',.018);kutu((X(1006),y0+s_*.03,Z(219)),(.045,.13,.13),'krom',.018);nes('a',[(X(1006)-.024,y0+s_*.03+a,Z(178)+b) for a,b in((-.065,-.105),(.065,-.105),(.065,.105),(-.065,.105))],[(0,1,2,3)],'cam')
    if s_<0:
        for u in(592,668): kutu((X(u),s_*(HW-.02),Z(184.5)),(.035,.03,Z(126)-Z(243)),'celik2',.004)
        kutu(((X(531)+X(592))/2,s_*(HW-.02),Z(189)),(X(592)-X(531),.022,.022),'celik2',.003)
# tavan: köşeleri yuvarlak kutu; çevresini kırmızı kuşak dolanır (01)
def halka(k,z,ad=None):
    x0,x1,y1,r=X(447)+k,X(995)-k,HW+.012-k,max(.13-k*.4,.05);o=[]
    for cx,cy,a0 in((x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,-y1+r,180),(x1-r,-y1+r,270)): o+=[(cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a)),z) for a in np.linspace(a0,a0+90,7)]
    return o
RG=[(.0,Z(97.5)),(.0,Z(88)),(.010,Z(81)),(.035,Z(75)),(.080,Z(70.5)),(.16,Z(67.5)),(.40,ZR),(.80,ZR+.012)];RV=[halka(k,z) for k,z in RG];n=28;nes('t',[q for r_ in RV for q in r_],[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(RG)-1) for j in range(n)]+[tuple(range((len(RG)-1)*n,len(RG)*n))],'krem')
nes('ti',halka(.03,Z(97.5)),[tuple(range(n))[::-1]],'icsac');yol(halka(-.004,Z(93)),.021,'kirmizi',True,8)
for y in(-.66,-.11,0,.11,.66): kutu((X(995)-.008,y,Z(82)),(.030,.075,.032),'turuncu',.008)
# ön: cam yüzü, kaput, ızgara, farlar
wx=lambda v:X(np.interp(v,(97,233),(984,1021)))
CM=[yv(-.83,Z(225),-.02,Z(128),.07),yv(.02,Z(225),.83,Z(128),.07)]
for D in CM: yol([(wx(443-z/SM)+.008,y,z) for y,z in D],.017,'siyah',True,6)
P=[(-HW,Z(234)),(HW,Z(234)),(HW,Z(96)),(-HW,Z(96))];lev(P,CM,lambda a,b:(wx(443-b/SM),a,b),'onalin');lev([(q[0]*.95,q[1]) for q in P],CM,lambda a,b:(wx(443-b/SM)-.04,a,b),'icsac')
V=[];n=17;KS=((1020,232,246),(1040,238,260),(1062,248,276),(1082,262,284),(1094,272,284),(1100,280,284.5))      # u, orta çizgi v, yan kenar v
for u,vo,vk in KS:
    for j in range(n): a=-1+2*j/(n-1);k=max(0,(abs(a)-.80)/.20);V.append((X(u)-.045*k**2*(u>1080),HW*a,Z(vo+(vk-vo)*(1-math.sqrt(max(0,1-k*k)))+2.5*a*a)))
nes('n',V,[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(len(KS)-1) for j in range(n-1)],'kaput')
V=[]
for v in(283.5,290,372):
    for j in range(n): a=-1+2*j/(n-1);k=max(0,(abs(a)-.93)/.07);V.append((X(1100 if v>284 else 1099)-.026*(1-math.sqrt(max(0,1-k*k)))*1.,HW*a,Z(v)))
nes('f',V,[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(2) for j in range(n-1)],'onyuz')
for z0,z1 in((.80,.945),(.625,.775)): yol([(X(1100)+.004,y,z) for y,z in yv(-.455,z0,.455,z1,.035)],.013,'krom',True,6)
for s_ in(-1,1):
    yol([(X(1100)+.002,s_*.64+y,z) for y,z in yv(-.135,.605,.135,.965,.05)],.014,'celik2',True,6);eks((X(1100)-.01,s_*.64,.85),(1,0,0),[(.092,0),(.095,.022),(.084,.030)],'krom',28);eks((X(1100)-.01,s_*.64,.85),(1,0,0),[(.084,.024),(.062,.042),(.025,.050)],'far',28);kutu((X(1100)+.006,s_*.64,.71),(.03,.15,.065),'turuncu',.012)
    a,b=(.12,.55);yol([(wx(133)+.022,s_*.30,Z(119)),(wx(140)+.028,s_*.52,Z(139))],.007,'krom',False,5);yol([(wx(136)+.030,s_*.38,Z(133)),(wx(141)+.034,s_*.66,Z(143))],.007,'siyah',False,5)
V=[(X(1122)-.05*max(0,(abs(a)-.9)/.1)**2-(.018 if t in(1,3) else 0),1.0*a,Z(v)) for t,v in enumerate((349,356,365,374,382)) for a in np.linspace(-1,1,15)];nes('tm',V,[(i*15+j,i*15+j+1,(i+1)*15+j+1,(i+1)*15+j) for i in range(4) for j in range(14)],'tampon')
kutu((X(1111),0,Z(365.5)),(.11,1.96,.19),'celik2',.01);kutu((X(434),0,Z(376)),(.13,1.98,.12),'krom',.025)
# arka: çift kapı
ax=X(445);lev([(-HW,Z(389)),(HW,Z(389)),(HW,Z(97)),(-HW,Z(97))],[yv(-.44,Z(211),-.10,Z(137),.05),yv(.08,Z(211),.42,Z(137),.05)],lambda a,b:(ax,a,b),'arkay');lev([(-HW+.05,.62),(HW-.05,.62),(HW-.05,Z(99)),(-HW+.05,Z(99))],[yv(-.44,Z(211),-.10,Z(137),.05),yv(.08,Z(211),.42,Z(137),.05)],lambda a,b:(ax+.05,a,b),'icsac')
for a,b in((-.44,-.10),(.08,.42)): yol([(ax-.006,y,z) for y,z in yv(a,Z(211),b,Z(137),.05)],.013,'siyah',True,6)
for s_ in(-1,1): eks((ax-.01,s_*.70,Z(355)),(-1,0,0),[(.055,0),(.055,.02),(.03,.04)],'kirlens',18);[kutu((ax-.012,s_*.54,Z(v)),(.022,.17,.035),'krem',.005) for v in(126,228,310)];kutu((ax+.062,s_*.10,1.25),(.03,.04,.35),'celik2',.006)
kutu((ax+.07,-.01,1.30),(.03,.26,.035),'celik2',.008)
# altı, tekerler
kutu(((X(452)+X(1085))/2,0,Z(384)),(X(1085)-X(452),1.60,.10),'alt',.01);[eks((X(cu),0,.363),(0,1,0),[(.05,-.70),(.05,.70)],'alt',10) for cu in(600,1001)];eks((X(440),.62,.36),(-1,0,0),[(.028,0),(.028,.10),(.022,.10)],'icpas',10);yol([(X(700),-.45,.36),(X(520),-.50,.36),(X(440),-.62,.36)],.028,'icpas',False,8)
tk('d')
nes('gp',[(X(420),-1.12,.012),(X(1135),-1.12,.012),(X(1135),1.12,.012),(X(420),1.12,.012)],[(0,1,2,3)],'golge')
tk('g')
for cu in(600,1001):
    for s_ in(-1,1):
        c=(X(cu),s_*.80,.363);don(c,'y',[(.20,-.10),(.30,-.115),(.345,-.10),(.363,-.07),(.366,0),(.363,.07),(.345,.10),(.30,.115),(.20,.10)],'lastik',40,True);o=eks((c[0],c[1]+s_*.085,c[2]),(0,s_,0),[(.335,.018),(.24,.010),(.215,-.02),(.19,-.03),(.13,-.01),(.11,.020),(.06,.045),(.01,.050)],'teker|%.4f|%.4f'%(c[0],c[2]),40)
# tente, tezgâh rafı, karatahta, hoparlör, çan, havalandırma
y0=-HW;TX0,TX1=X(504),X(732);V=[];n=13
for i in range(n):
    x=TX0+(TX1-TX0)*i/(n-1)
    for t in(0,.33,.66,1.): V.append((x,y0-.02-.62*t,Z(102)-.20*t-.02*math.sin(math.pi*t)))
    V.append((x,y0-.645,Z(102)-.20-.10-(.035 if i%2 else 0)))
o=nes('te',V,[(i*5+j,i*5+j+1,(i+1)*5+j+1,(i+1)*5+j) for i in range(n-1) for j in range(4)],'tente');mo=o.modifiers.new('s','SOLIDIFY');mo.thickness=.006;uyg(o)
kutu(((TX0+TX1)/2,y0-.02,Z(101)),(TX1-TX0+.03,.05,.045),'celik2',.008)
for x in(TX0+.03,TX1-.03): yol([(x,y0-.60,Z(102)-.20),(x,y0-.01,Z(165))],.009,'celik2',False,6)
kutu(((X(527)+X(718))/2,y0-.15,Z(248)),(X(718)-X(527)+.06,.32,.028),'celik',.006);[yol([(x,y0-.28,Z(250)),(x,y0-.01,Z(270))],.010,'celik2',False,6) for x in(X(545),X(702))];yol([(a,y0-.006,b) for a,b in SP],.018,'celik2',True,6)
kutu((X(480),y0-.010,Z(200)),(.30,.018,.36),'tahta',.006);nes('kt',[(X(480)+a,y0-.022,Z(200)+b) for a,b in((-.135,-.165),(.135,-.165),(.135,.165),(-.135,.165))],[(0,1,2,3)],'tahtayazi')
for y in(-.52,.52): x=X(965);eks((x,y,Z(66)+.115),(1,0,0),[(.034,-.16),(.040,-.15),(.040,-.04),(.034,0),(.045,.06),(.075,.10),(.112,.135),(.118,.142),(.106,.135),(.040,.05)],'celik2',22);[yol([(x+a,y,Z(66)+.10),(x+a,y,Z(66)-.02)],.011,'celik2',False,6) for a in(-.12,-.05)]
cn=(X(965),0,Z(66));[yol([(cn[0],s_*.135,cn[2]-.03),(cn[0],s_*.125,cn[2]+.16),(cn[0],s_*.05,cn[2]+.285),(cn[0],0,cn[2]+.30)],.012,'celik2',False,6) for s_ in(-1,1)];eks((cn[0],0,cn[2]+.30),(0,0,-1),[(.012,-.04),(.030,.0),(.052,.025),(.064,.07),(.070,.14),(.088,.195),(.112,.235),(.106,.235),(.05,.10)],'celik2',28);eks((cn[0],0,cn[2]+.055),(0,0,1),[(.012,-.02),(.018,0),(.010,.02)],'celik2',12)
for u in(890,712): kutu((X(u),0,ZR+.030),(.40,.44,.06),'icpas2',.018);kutu((X(u),0,ZR+.065),(.46,.50,.022),'celik2',.010)
kutu((X(590),0,ZR+.085),(.62,.48,.17),'krem',.05)
# ================= İÇ (g: içeriden de dışarıdan da görünür)
FZ=.62;nes('zem',[(X(452),-HW+.05,FZ),(X(1012),-HW+.05,FZ),(X(1012),HW-.05,FZ),(X(452),HW-.05,FZ)],[(0,1,2,3)],'mavi');kutu(((X(462)+X(900))/2,0,FZ+.008),(X(900)-X(462),.78,.014),'paspas',0);kutu((X(955),0,FZ+.008),(.42,1.60,.014),'paspas',0)
# satış tezgâhı sağda
SX0,SX1=X(470),X(760);kutu(((SX0+SX1)/2,-HW+.05+.26,Z(243)-.02),(SX1-SX0,.52,.035),'celik',.006);[kutu((x,-HW+.05+.44,(FZ+Z(243))/2-.02),(.04,.04,Z(243)-FZ-.04),'celik2',.004) for x in(SX0+.05,SX1-.05)];kutu(((X(600)),-HW+.05+.18,FZ+.18),(.62,.34,.36),'icsac',.08)
CZ=Z(243);kutu((X(520),-HW+.30,CZ+.09),(.16,.22,.18),'celik',.02);kutu((X(640),-HW+.30,CZ+.035),(.42,.24,.06),'celik2',.008);[kutu((X(640)-.16+.08*i,-HW+.30,CZ+.068),(.068,.20,.006),'siyah',0) for i in range(5)]
for i,(x,y) in enumerate(((X(700),-.52),(X(712),-.56))): eks((x,y,CZ),(0,0,1),[(.045,0),(.05,.13),(.052,.135),(.045,.13)],'krom',18)
kx=X(735);kutu((kx,-HW+.17,CZ+.34),(.36,.20,.03),'celik',.004)
for i in range(2):
    for j in range(5): eks((kx-.09+.18*i,-HW+.17,CZ+.36+.045*j),(0,0,1),[(.012,-.13 if j==0 else -.02),(.040,-.01),(.050,.05),(.046,.05)],'kulah',14)
# dondurucular solda: ikisi yan yana; kapakları kayar (k)
for i,xc in enumerate((X(530),X(690))):
    L_=.96;yd=HW-.05-.36;kutu((xc,yd,FZ+.42),(L_,.70,.80),'dolap',.02);[kutu((xc+a,yd+b,FZ+.845),(c,d,.05),'lastik',.012) for a,b,c,d in((0,-.325,L_,.05),(0,.325,L_,.05),(-L_/2+.025,0,.05,.70),(L_/2-.025,0,.05,.70),(0,0,.03,.62))];nes('buz',[(xc+a*(L_/2-.05),yd+b*.30,FZ+.70) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],'buz')
    for j,(a,ad) in enumerate(((-.33,'vanilya'),(-.12,'cilek'),(.12,'cikolata'),(.33,'mint'))): eks((xc+a,yd,FZ+.70),(0,0,1),[(.100,0),(.108,.085),(.110,.09),(.102,.086)],'kap',20);eks((xc+a,yd,FZ+.75),(0,0,1),[(.10,0),(.085,.018),(.03,.028)],ad,16)
    for s_ in(-1,1): kutu((xc+s_*.235,yd-.355,FZ+.62),(.03,.02,.12),'krom',.004)
    tk('g');kutu((xc+.235,yd,FZ+.872),(.44,.60,.018),'dolapkapak',.004);kutu((xc+.40,yd,FZ+.90),(.02,.16,.03),'krom',.005)
tk('k');kutu((0,0,0),(.44,.60,.018),'dolapkapak',.004);kutu((-.165,0,.028),(.02,.16,.03),'krom',.005);tk('g')
# raf ve kutular solda üstte, tavan lambası, duvar notları
kutu((X(600),HW-.05-.17,1.86),(1.55,.32,.02),'celik2',.004);[yol([(x,HW-.06,1.62),(x,HW-.36,1.85)],.012,'celik2',False,5) for x in(X(500),X(600),X(700))];yol([(X(480),HW-.37,1.98),(X(720),HW-.37,1.98)],.010,'celik2',False,5)
for x,w_,h_ in((X(500),.30,.24),(X(552),.26,.30),(X(604),.34,.22),(X(662),.28,.28)): kutu((x,HW-.05-.17,1.87+h_/2),(w_,.26,h_),'kutu',.004)
eks((X(620),0,ZR-.06),(0,0,-1),[(.07,0),(.07,.03),(.055,.035),(.055,.10),(.03,.13)],'far',18);[yol([(X(620)+.06*math.cos(a),.06*math.sin(a),ZR-.08),(X(620)+.06*math.cos(a),.06*math.sin(a),ZR-.17),(X(620),0,ZR-.20)],.003,'celik2',False,4) for a in np.linspace(0,2*math.pi,7)[:-1]]
# bölme direkleri ve kaburgalar
for u in(560,680,800): yol([(X(u),s_*(HW-.075),z) for s_,z in((-1,ZK-.05),)]+[(X(u),-HW+.22,ZR-.10),(X(u),0,ZR-.065),(X(u),HW-.22,ZR-.10),(X(u),HW-.075,ZK-.05)],.018,'krem',False,6)
# ================= SÜRÜCÜ BÖLÜMÜ
SY=.42;SXc=X(878);ZO=1.04                                                        # koltuk solda (01, 02: direksiyon solda)
kutu((X(1006),0,1.22),(.34,1.72,.30),'krem',.05);kutu((X(1003),0,1.392),(.24,1.74,.05),'kirmizi',.02);kutu((X(1016),0,.93),(.02,1.76,.66),'icsac',0);kutu((X(962),-.36,1.21),(.02,.62,.20),'krem',.004)
PNX=X(978);PEG=math.radians(16);PZ=1.262;DN=np.array((-math.cos(PEG),0,math.sin(PEG)));DU=np.array((math.sin(PEG),0,math.cos(PEG)))      # gösterge yüzü: 16 derece yatık
def GP(px,py,d=0.): return tuple(np.array((PNX,SY,PZ))+np.array((0,1.,0))*(430-px)*.000565+DU*(210-py)*.000565+DN*(d+.03))
nes('pn',[GP(0,420),GP(860,420),GP(860,0),GP(0,0)],[(0,1,2,3)],'pano');nes('pk',[GP(0,420),GP(860,420),GP(860,0),GP(0,0)]+[tuple(np.array(GP(a,b))+np.array((.12,0,0))) for a,b in((0,420),(860,420),(860,0),(0,0))],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'krem')
print('KADRAN',[tuple(round(float(q),4) for q in GP(cx,cy,.010)) for _,cx,cy,*_ in GQ])
q=[(PNX-.045,y,z) for y,z in((.12,1.12),(-.34,1.12),(-.34,1.385),(.12,1.385))];nes('go',q,[(0,1,2,3)],'gogus');nes('kl',[(PNX-.03,y,z) for y,z in((.10,.94),(-.22,.94),(-.22,1.10),(.10,1.10))],[(0,1,2,3)],'klima');kutu((PNX+.03,-.06,1.02),(.10,.34,.18),'krem',.01)
eks((PNX-.05,.075,1.265),(-1,0,0),[(.010,0),(.010,.012),(.005,.014),(.005,.035)],'krom',10)      # CHIME BELL düğmesi
print('CAN DUGMESI',(round(PNX-.07,3),.075,1.265))
def koltuk(x,y):
    eks((x,y,FZ+.10),(0,0,1),[(.04,0),(.04,.20)],'icpas',10);[yol([(x+a*.20,y+b*.18,FZ+.02),(x+a*.12,y+b*.10,FZ+.26)],.013,'icpas',False,6) for a in(-1,1) for b in(-1,1)];yol([(x+a*.20,y+b*.18,FZ+.02) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],.013,'icpas',True,6)
    V=[];m=11;KS=((.24,.10,.17,.0),(.25,.155,.21,.01),(.20,.175,.225,.0),(0,.155,.23,0),(-.20,.165,.23,0),(-.255,.22,.235,.0),(-.285,.36,.235,.02),(-.315,.58,.225,.02),(-.330,.74,.195,.0),(-.335,.77,.13,0))
    for i,(a,z,w,_) in enumerate(KS):
        for j in range(m): u=-1+2*j/(m-1);k=abs(u)**4;V.append((x+a-(.03*k if i>4 else 0),y+u*w,ZO-.16+z-(.030*k if i<=4 else 0)))
    o=nes('ot',V,[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(len(KS)-1) for j in range(m-1)],'deri');mo=o.modifiers.new('s','SOLIDIFY');mo.thickness=.075;mo.offset=-1;uyg(o);mo=o.modifiers.new('u','SUBSURF');mo.levels=1;uyg(o)
koltuk(SXc,SY)
kutu((X(960),0,FZ+.12),(.60,.40,.24),'alt',.08);VT=(X(922),.03,FZ+.24);[don(VT,'z',[(.075-.012*i,VT[2]+.014*i),(.065-.012*i,VT[2]+.014*i+.007)],'lastik',18) for i in range(4)] if 0 else None
for i in range(4): eks((VT[0],VT[1],VT[2]+.016*i),(0,0,1),[(.080-.013*i,0),(.084-.013*i,.006),(.070-.013*i,.014)],'lastik',20)
yol([(SXc+.02,SY-.30,FZ+.02),(SXc+.06,SY-.30,FZ+.16),(SXc-.04,SY-.30,FZ+.40)],.012,'celik2',False,8);yol([(SXc+.0,SY-.30,FZ+.32),(SXc-.045,SY-.30,FZ+.41)],.017,'siyah',False,8)
for y,h_,w_ in((SY+.13,.16,.07),(SY+.0,.16,.07),(SY-.13,.12,.05)): kutu((X(985),y,FZ+h_),(.02,w_,.085 if w_>.06 else .16),'lastik',.004,np.array([[.80,0,.60],[0,1,0],[-.60,0,.80]]));yol([(X(985)+.01,y,FZ+h_),(X(996),y,FZ+h_+.22)],.010,'celik2',False,6)
WC=np.array((X(938),SY,1.305));WR=math.radians(38);wn=np.array((math.cos(WR),0,-math.sin(WR)));yol([tuple(WC+wn*.03),tuple(WC+wn*.50)],.026,'krem',False,12);yol([tuple(WC+wn*.09),tuple(WC+wn*.09+np.array((-.02,.19,.01)))],.006,'krom',False,6)
tk('w')
yol([(0,.225*math.cos(t),.225*math.sin(t)) for t in np.linspace(0,2*math.pi,61)[:-1]],.0135,'ivory',True,10);yol([(-.012,.150*math.cos(t),.150*math.sin(t)) for t in np.linspace(0,2*math.pi,41)[:-1]],.004,'krom',True,6)
for t in(math.radians(168),math.radians(12)): yol([(0,.03*math.cos(t),.03*math.sin(t)),(.004,.12*math.cos(t),.12*math.sin(t)),(0,.222*math.cos(t),.222*math.sin(t))],.013,'krom',False,8)
yol([(0,0,-.03),(.004,0,-.12),(0,0,-.222)],.013,'krom',False,8);eks((0,0,0),(-1,0,0),[(.045,-.03),(.055,-.01),(.055,.012),(.042,.024),(.036,.022),(.02,.026)],'krom',26)
tk('v');yol([(0,0,0),(-.01,0,.14),(-.05,0,.30),(-.06,0,.42)],.011,'celik2',False,8);eks((-.061,0,.445),(0,0,1),[(.008,-.026),(.024,-.016),(.029,0),(.024,.016),(.008,.028)],'siyah',16)
print('DIREKSIYON',tuple(round(float(q),3) for q in WC),'egim',38,'VITES',tuple(round(q,3) for q in(VT[0],VT[1],VT[2]+.05)),'KAPAK',[(round(xc-.235,3),round(HW-.41,3),FZ+.872) for xc in(X(530),X(690))],'TEZGAH',(round(X(629),3),-HW,round(CZ,3)),'ZEMIN',FZ,'ARKA',round(ax,3))
# ================= UV
MT=bpy.data.materials.new('DV_Ismaend');MG=bpy.data.materials.new('TN_Golge')
for o in PAR:
    me=o.data;l=me.uv_layers.new(name='UV0');r=o['renk'];jt=r.split('|');co=[v.co for v in me.vertices];bb=[[f_(v[i] for v in co) for i in range(3)] for f_ in(min,max)];d_=[max(bb[1][k]-bb[0][k],1e-4) for k in range(3)];hs=(hash((round(bb[0][0],3),round(bb[0][2],3)))%83)/83.
    for f in me.polygons:
        nn=f.normal
        for i in f.loop_indices:
            c=co[me.loops[i].vertex_index]
            if r=='golge': w=((c.x-bb[0][0])/d_[0],(c.y-bb[0][1])/d_[1])
            elif r in('sag','sol'): a=((c.x/SM+1001)-U0)/(U1-U0);b=((443-c.z/SM)-V0)/(V1-V0);w=bol(r,a if r=='sag' else 1-a,b)
            elif r=='onyuz': w=bol('on',.5+c.y/(2*HW)*.99,(1.06-c.z)/.57)
            elif r=='onalin': w=bol(r,.5+c.y/(2*HW)*.99,((443-c.z/SM)-97)/136.)
            elif r=='kaput': w=bol(r,.5+c.y/(2*HW)*.99,(X(1100)-c.x)/(X(1100)-X(1020))*-1+1)
            elif r=='tampon': w=bol(r,.5+c.y/2.02,(bb[1][2]-c.z)/d_[2])
            elif r=='bant': w=bol('sag',((c.x/SM+1001)-U0)/(U1-U0),((443-c.z/SM)-V0)/(V1-V0))
            elif r=='arkay': w=bol('arka',.5-c.y/(2*HW)*.955,((443-c.z/SM)-62)/330.)
            elif jt[0]=='teker': cx,cz=float(jt[1]),float(jt[2]);w=bol('teker',.5+(c.x-cx)/.735,.5-(c.z-cz)/.735)
            elif r=='tente': w=bol('tente',(c.x-bb[0][0])/d_[0],(bb[1][2]-c.z)/d_[2])
            elif r in('pano','gogus','klima','tahtayazi'): w=bol(r,(bb[1][1]-c.y)/d_[1],(bb[1][2]-c.z)/d_[2]) if r!='tahtayazi' else bol(r,(c.x-bb[0][0])/d_[0],(bb[1][2]-c.z)/d_[2])
            elif r=='deri': w=bol(r,.04+.9*(c.y-bb[0][1])/d_[1],.04+.44*(bb[1][0]-c.x)/d_[0]+.48*(c.z-bb[0][2])/d_[2])
            elif r in('krem','mavi','icsac'):
                ea,eb=((1,2) if abs(nn.x)>.62 else (0,1) if abs(nn.z)>.62 else (0,2));ks=(1.9,1.28) if r=='krem' else (1.9,1.0) if r=='icsac' else (.9,.66);wa,wb=min(1,d_[ea]/ks[0]),min(1,d_[eb]/ks[1]);w=bol(r,hs*(1-wa)+wa*(c[ea]-bb[0][ea])/d_[ea],(1-hs)*(1-wb)+wb*(1-(c[eb]-bb[0][eb])/d_[eb]))
            else: ea,eb=((1,2) if abs(nn.x)>.62 else (0,1) if abs(nn.z)>.62 else (0,2));w=bol(r,.03+.94*(c[ea]-bb[0][ea])/d_[ea],.97-.94*(c[eb]-bb[0][eb])/d_[eb])
            l.data[i].uv=w
    me.materials.clear();me.materials.append(MG if r=='golge' else MT)
GL={}
for o in PAR: GL.setdefault(o['tk'],[]).append(o)
def birles(L,ad):
    C=[]
    for o in L: k=o.copy();k.data=o.data.copy();sc.collection.objects.link(k);C.append(k)
    bpy.ops.object.select_all(action='DESELECT');[k.select_set(True) for k in C];bpy.context.view_layer.objects.active=C[0];bpy.ops.object.join();o=bpy.context.object;o.name=o.data.name=ad
    for f in o.data.polygons: f.use_smooth=True
    b=bmesh.new();b.from_mesh(o.data);[e.__setattr__('smooth',len(e.link_faces)<2 or e.calc_face_angle(0)<.60) for e in b.edges];b.to_mesh(o.data);b.free();o.data.transform(MX.Scale(100,4));bpy.ops.object.select_all(action='DESELECT');o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=KD+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print(ad,'üçgen',sum(len(p.vertices)-2 for p in o.data.polygons),flush=True);return o
D=birles(GL['g']+GL['d']+[],'SM_DV_Ismaend');birles(GL['g'],'SM_DV_Kabin6');W=birles(GL['w'],'SM_DV_Direksiyon6');VV=birles(GL['v'],'SM_DV_Vites6');KK=birles(GL['k'],'SM_DV_IsKapak')
if 'bak' in sys.argv:
    for o in list(sc.objects): o.hide_render=o not in(D,W,VV,KK)
    im=bpy.data.images.load(KD+'T_DV_Ismaend.png');im.alpha_mode='CHANNEL_PACKED';MT.use_nodes=True;t=MT.node_tree;p=t.nodes['Principled BSDF'];x=t.nodes.new('ShaderNodeTexImage');x.image=im;t.links.new(x.outputs[0],p.inputs[0]);t.links.new(x.outputs[1],p.inputs['Roughness'])
    for o in(D,W,VV,KK): o.scale=(.01,)*3
    W.location=tuple(WC);W.rotation_euler=(0,WR,0);VV.location=(VT[0],VT[1],VT[2]+.05);KK.location=(X(530)-.235,HW-.41,FZ+.872)
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.80,.87,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=1.
    l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN'));l.data.energy=2.6;l.data.angle=.05;l.rotation_euler=(.75,.25,-.5);sc.collection.objects.link(l);gz=bpy.data.meshes.new('z');gz.from_pydata([(-12,-12,0),(12,-12,0),(12,12,0),(-12,12,0)],[],[(0,1,2,3)]);gm=bpy.data.materials.new('z');gm.use_nodes=True;gm.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.34,.34,.33,1);gz.materials.append(gm);sc.collection.objects.link(bpy.data.objects.new('z',gz))
    c=bpy.data.cameras.new('c');q=bpy.data.objects.new('c',c);sc.collection.objects.link(q);sc.camera=q;sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.use_denoising=False;sc.render.resolution_x=960;sc.render.resolution_y=600;sc.render.image_settings.file_format='JPEG';c.clip_start=.03
    for ad,yer,bak_,ac in(('sag',(3.4,-5.4,1.9),(-1.25,0,1.15),44),('sol',(3.6,5.0,1.9),(-1.25,0,1.15),44),('surucu',(-1.35,.42,1.90),(0,.10,1.30),86),('arka',(-.9,.05,1.95),(-3.4,-.05,1.25),88)):
        c.angle=math.radians(ac);q.location=yer;q.rotation_euler=(Vector(bak_)-q.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath='/tmp/x/is_'+ad+'.jpg';bpy.ops.render.render(write_still=True)
