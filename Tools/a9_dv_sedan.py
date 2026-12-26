# 1969 mavi sedan (sahibin köşe paketi, kose72/06) -> Paket/Dis/SM_DV_Sedan.fbx (gövde), SM_DV_SedanTeker.fbx (tek teker, dışı +Y) + T_DV_Sedan.png.  python3 Tools/a9_dv_sedan.py
# Resmin perspektifi kendi içinde tutarsızdır: kamera 42 noktadan çözülür, kalan sapma üç boyutlu yumuşak düzeltmeyle (RBF) alınır. +X ön, +Y sol, metre, ön dingil x=0, arka -2,95. Sağ yan solun aynasıdır. Marka harfleri silinir.
import bpy,bmesh,math,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from scipy.interpolate import RBFInterpolator
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(s_[s_.index("R='/home"):s_.index("O=2576/1600")])
exec(open('/home/claude/aether9/Tools/a9_dv_sedan_kamera.py',encoding='utf-8').read())
rbf=RBFInterpolator(X,uv-cam(KAM,X),kernel='thin_plate_spline',smoothing=.002)
def proj(P): P=np.asarray(P,float).reshape(-1,3);return cam(KAM,P)+np.clip(rbf(P),-60,60)
S=cv2.imread(R+'Kaynak_Varliklar/Paketler_2612/kose72/asil/4k/06_1972_corner_cars_turnaround_kit_4k.png');A=np.zeros((2048,2048,4),'uint8');A[:]=(120,100,78,255);Y={}
exec(s_[s_.index("def koy("):s_.index("koy('tel_on'")]);gur=lambda h,w,s,g:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s)[...,None]*g
mk=np.zeros(S.shape[:2],'uint8')
for x,y,a,b in((2783,1223,14,9),(2833,1228,14,9),(2926,1234,14,9),(2985,1237,14,9),(3271,1312,17,15)): cv2.ellipse(mk,(x,y),(a,b),0,0,360,255,-1)      # kaput harfleri ve çamurluk arması
S=cv2.inpaint(S,mk,7,cv2.INPAINT_TELEA)
OX,OY,SK=2545,895,1.64;t=cv2.resize(S[895:1585,2545:3765],None,fx=SK,fy=SK,interpolation=cv2.INTER_CUBIC).astype('f')
# araç dışı: stüdyo fonu ve soldaki sarı araba; gövde rengi içeriden taşar
g=t;gri=((g.max(2)-g.min(2)<17)&(g.mean(2)>150)).astype('uint8');gri=cv2.morphologyEx(gri,cv2.MORPH_OPEN,np.ones((9,9)));n_,Lb,st,_=cv2.connectedComponentsWithStats(gri);H_,W_0=gri.shape
kenar=set(Lb[0,:])|set(Lb[-1,:])|set(Lb[:,-1])|set(Lb[:,0]);bg=np.isin(Lb,[a for a in kenar if a]);sari=(g[...,2]-g[...,0]>40);sari[:,int(230*SK):]=0;bg|=cv2.dilate(sari.astype('uint8'),np.ones((25,25)))>0
yy,xx=np.mgrid[:H_,:W_0];X4,Y4=xx/SK+OX,yy/SK+OY;bg|=(X4<2560);ky_=np.zeros(bg.shape,'uint8')
for P_ in([(3252,1450),(3283,1360),(3308,1310),(3338,1281),(3365,1277),(3388,1292),(3396,1330),(3392,1372),(3376,1404),(3358,1440)],[(3556,1340),(3588,1275),(3618,1222),(3646,1196),(3670,1198),(3678,1225),(3670,1252),(3652,1280)],[(3700,1245),(3708,1218),(3734,1138),(3756,1140),(3750,1250)]): cv2.fillPoly(ky_,[np.int32((np.float32(P_)-(OX,OY))*SK)],1)      # teker yuvaları ve arka tampon ucu: yerleri modeldedir, dokuda boya kalır
bg|=ky_>0;bg=cv2.dilate(bg.astype('uint8'),np.ones((7,7)))>0;k=(~bg).astype('f');f=t.copy();bos=bg.copy()
for s in(6,24,80):
    a=cv2.GaussianBlur(t*k[...,None],(0,0),s);b=cv2.GaussianBlur(k,(0,0),s);y_=bos&(b>.02);f[y_]=(a/(b[...,None]+1e-4))[y_];bos&=~y_
f[bos]=(120,100,78);koy('foto',f,0,0,215);FH=f.shape[0]
im=Image.new('RGB',(480,240),(196,206,196));d=ImageDraw.Draw(im);d.rectangle([8,8,471,231],outline=(40,84,120),width=8);d.text((240,140),'PH 1969',font=F_(150),fill=(40,84,120),anchor='mm');d.text((240,38),'PORT HALCYON',font=F_(44),fill=(150,50,34),anchor='mm');koy('plaka',np.asarray(im)[:,:,::-1].astype('f'),0,FH+8)
for i,(ad,c) in enumerate(dict(mavi=(84,100,122),koyu=(20,20,21),krom=(168,170,170),kirmizi=(150,24,20),cam=(58,72,76),lastik=(34,33,32),alt=(38,40,44)).items()): koy(ad,np.float32(c[::-1])*(1+gur(90,90,4,.05)),484+i*94,FH+8,90 if ad in('cam','krom') else 235)
# teker: ön tekerin dış yüzü (elips -> daire)
hk=cv2.getPerspectiveTransform(np.float32([(3317,1306),(3356,1433),(3317,1557),(3281,1433)]),np.float32([(256,6),(506,256),(256,506),(6,256)]));w=cv2.warpPerspective(S,hk,(512,512),flags=cv2.INTER_CUBIC).astype('f')
Y5,X5=np.mgrid[:512,:512]-256.;r5=np.hypot(X5,Y5)/250.;a5=np.arctan2(Y5,X5);sol=cv2.warpPolar(w,(256,720),(256,256),250,cv2.WARP_POLAR_LINEAR+cv2.INTER_CUBIC);ort=np.median(sol,0);or2=ort[np.clip(r5*256,0,255).astype(int)];w=np.where((r5<1.01)[...,None],or2*.86+w*.14,np.float32((32,33,34)));koy('teker',w,1200,FH+8,200)
cv2.imwrite(K+'T_DV_Sedan.png',A)
exec(s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("'DV_Esya'","'DV_Sedan'"));exec(s_[s_.index("def zem("):s_.index("fbx('SM_DV_Sokak')")])
def fu(P): p=(proj(P)-(OX,OY))*SK;return [(float(np.clip(a,2,W_0-3))/2048,float(np.clip(b,2,FH-3))/2048) for a,b in p]
I=np.interp;ARK,ON,KEM=-2.95,0.,.385
def alt(x): return float(I(x,[-4.13,-3.5,-2.5,-.4,.45,.78],[.42,.33,.24,.24,.27,.32]))
def dip(x):                                                                # yanın alt çizgisi: çamurluk kemeri kesiktir
    z=alt(x)
    for c in(ARK,ON):
        if abs(x-c)<KEM: z=max(z,.34+math.sqrt(KEM**2-(x-c)**2))
    return z
yan=lambda z:float(I(z,[.24,.45,.65,.80,.92,.985],[.905,.945,.955,.95,.915,.875]));uc=lambda x:float(I(x,[-4.13,-3.6,-3,.2,.6,.78],[.955,.985,1,1,.985,.955]));ust=lambda x:float(I(x,[-4.13,-3.3,-2.2,-1.0,-.2,.5,.78],[.985,1.0,.985,.98,.955,.90,.855]))
xs=sorted(set([.78,.70,.60,.50]+[ON+KEM*math.cos(a) for a in np.linspace(0,math.pi,13)]+[ARK+KEM*math.cos(a) for a in np.linspace(0,math.pi,13)]+list(np.linspace(-.5,-2.45,12))+[-3.42,-3.6,-3.8,-4.0,-4.13]),reverse=True)
YS=9;yn=[]
for x in xs:
    a,b=dip(x)+0.,ust(x);zz=[a+(b-a)*(j/(YS-1))**.9 for j in range(YS)];yn.append([(x,yan(z*.985/b if z>.7 else z)*uc(x),z) for z in zz])
yn=np.array(yn)
def yuz(P,ay=True):                                                       # sol yüz ve sağdaki aynası aynı dokudan
    uvv=fu(P);q(P[::-1],uvv[::-1])
    if ay: PR=[tuple(np.array(p)*(1,-1,1)) for p in P];q(PR,uvv)
for i in range(len(xs)-1):
    for j in range(YS-1): yuz([yn[i,j],yn[i,j+1],yn[i+1,j+1],yn[i+1,j]])
for c in(ARK,ON):                                                          # kemerin içi
    p=[(c+KEM*math.cos(a),.34+KEM*math.sin(a)) for a in np.linspace(0,math.pi,13)]
    for s in(-1,1):
        for (x0,z0),(x1,z1) in zip(p,p[1:]): P=[(x0,s*.945,z0),(x1,s*.945,z1),(x1,s*.52,z1),(x0,s*.52,z0)];q(P if s<0 else P[::-1],[bol('koyu',.5,.5)]*4)
        o=[(c+(KEM+.022)*math.cos(a),.34+(KEM+.022)*math.sin(a)) for a in np.linspace(0,math.pi,13)];ky1=lambda x,z:s*(yan(z)*uc(x)+.006)
        for a_,b_,e_,g_ in zip(p,p[1:],o,o[1:]): P=[(a_[0],ky1(*a_),a_[1]),(e_[0],ky1(*e_),e_[1]),(g_[0],ky1(*g_),g_[1]),(b_[0],ky1(*b_),b_[1])];q(P if s<0 else P[::-1],[bol('krom',.5,.5)]*4)      # kemerin krom çıtası
        P=[(x,s*.52,z) for x,z in p]+[(c-KEM,s*.52,.2),(c+KEM,s*.52,.2)];q(P if s<0 else P[::-1],[bol('koyu',.5,.5)]*len(P))
# üst: kaput, ön cam, tavan, arka cam, bagaj. Her satır x; y'ler ortadan yana
def serit(satir,uvf,ayna=False):
    satir=np.array(satir,float)
    for i in range(len(satir)-1):
        for j in range(satir.shape[1]-1):
            P=[satir[i,j],satir[i,j+1],satir[i+1,j+1],satir[i+1,j]];uvv=uvf(P);n=np.cross(P[1]-P[0],P[3]-P[0]);q(P if n[2]>0 else P[::-1],uvv if n[2]>0 else uvv[::-1])
ky=[-1,-.86,-.6,-.3,0,.3,.6,.86,1]
def kap(x): b=ust(x);e=yan(.985)*uc(x);return [(x,k_*e,b+(1-abs(k_))**.8*I(x,[-1.05,-.6,.78],[.035,.045,.035])+(.012 if k_==0 else 0)) for k_ in ky]
serit([[(.80,k_*.835,.852+.03*(1-abs(k_))**.8) for k_ in ky]]+[kap(x) for x in(.78,.6,.4,.1,-.2,-.5,-.8,-1.02)],fu)
bg_=lambda x:[(x,k_*yan(.985)*uc(x),ust(x)+(1-abs(k_))**.7*.02) for k_ in ky]
def orta(P): return fu(P) if np.mean([p[1] for p in P])>.25 and np.mean([p[0] for p in P])>-3.9 else [bol('mavi',.5,.5)]*4
serit([[(-3.28,k_*.862,1.03 if abs(k_)<.9 else .985) for k_ in ky]]+[bg_(x) for x in(-3.32,-3.5,-3.75,-4.0,-4.13)],orta)
def yay(x0,z0,y0,bel,n=9): return [(x0-bel*(k_**2)*0-(.05*k_**2),k_*y0,z0+.022*(1-k_**2)) for k_ in np.linspace(-1,1,n)]
serit([[(-1.0-.62*u-.06*k_**2*(1-u),k_*(.80-.17*u),1.0+.335*u+.022*(1-k_**2)) for k_ in np.linspace(-1,1,9)] for u in(0,.33,.67,1)],fu)              # ön cam
TV=lambda u:.022+.033*u
serit([[(x-(.06*k_**2 if x>-1.7 else 0),k_*w,z+(.022*(1-k_**2) if x>-1.7 else .055*(1-abs(k_)**2.2))) for k_ in np.linspace(-1,1,9)] for x,w,z in((-1.62,.63,1.335),(-1.72,.635,1.342))],fu)
serit([[(x,k_*w,z+(.055 if x<-1.8 else .036)*(1-abs(k_)**2.2)) for k_ in np.linspace(-1,1,9)] for x,w,z in((-1.72,.635,1.342),(-1.9,.645,1.352),(-2.3,.645,1.348),(-2.68,.625,1.325))],fu)      # tavan
serit([[(-2.68-.60*u,k_*(.625+.13*u),1.325-.315*u+.055*(1-u)*(1-abs(k_)**2.2)+.02*u) for k_ in np.linspace(-1,1,9)] for u in(0,.12,.88,1)],lambda P:[bol('cam' if abs(np.mean([p[1] for p in P]))<.52 and -3.21<np.mean([p[0] for p in P])<-2.74 else 'mavi',.5,.5)]*4)      # arka cam
# yan camlar: bel çizgisinden tavana
bx=[-1.0,-1.2,-1.45,-1.7,-1.95,-2.2,-2.45,-2.7,-2.95,-3.28];tx=[-1.62,-1.68,-1.78,-1.9,-2.03,-2.2,-2.36,-2.5,-2.6,-2.68]
B_=[(x,yan(.985)*.985,ust(x)) for x in bx];B_[0]=(-1.0,.80,1.0);T_=[(x,float(I(x,[-2.68,-2.3,-1.9,-1.62],[.625,.645,.645,.63])),float(I(x,[-2.68,-2.3,-1.9,-1.62],[1.325,1.348,1.352,1.338]))) for x in tx]
for i in range(9):
    for a in range(3): m_=lambda i_,u:tuple(np.array(B_[i_])*(1-u)+np.array(T_[i_])*u);yuz([m_(i,a/3),m_(i,(a+1)/3),m_(i+1,(a+1)/3),m_(i+1,a/3)])
for s in(-1,1):                                                            # cam dibindeki ve bagaj yanındaki ince raf
    P=[(x,s*yan(.985)*uc(x),ust(x)) for x in bx]
    for i in range(9): c=[P[i],P[i+1],tuple(np.array(B_[i+1])*(1,s,1)),tuple(np.array(B_[i])*(1,s,1))];q(c if s<0 else c[::-1],[bol('mavi',.5,.5)]*4)
    c=[(-3.28,s*.755,1.03),(-3.28,s*.862,.985),(-2.68,s*.625,1.325)];q(c if s<0 else c[::-1],[bol('mavi',.5,.5)]*3)
# burun: ızgara yüzü, tampon; gerçek iki yan
ys=np.linspace(-1,1,15);zs=[.30,.40,.52,.545,.56,.67,.78,.80,.855];xo=[.84,.90,.88,.85,.79,.80,.80,.80,.78];gn=[.905,.925,.93,.92,.90,.90,.90,.90,.835]
B=np.array([[(x_+.045*(1-y*y)*(1 if z<.55 else .5)-(.03 if abs(y)>.99 and z<.55 else 0),y*g_,z+(.03*(1-abs(y))**.8 if z>.84 else 0)) for y in ys] for z,x_,g_ in zip(zs,xo,gn)])
for i in range(len(zs)-1):
    for j in range(14): P=[B[i,j],B[i,j+1],B[i+1,j+1],B[i+1,j]];q(P,fu(P))
for s,j in((-1,0),(1,14)):                                                  # tamponun ve burnun yan dönüşü
    for i in range(len(zs)-1):
        a,b=B[i,j],B[i+1,j];e=.42 if i<3 else .76;P=[a,(e,s*(yan(a[2])*.985 if i>2 else .945),a[2]),(e,s*(yan(b[2])*.985 if i>2 else .945),b[2]),b];uvv=[bol('krom',.5,.5)]*4 if i<3 else [bol('mavi',.5,.5)]*4;q(P if s>0 else P[::-1],uvv)
q([(.975,-.155,.345),(.975,.155,.345),(.975,.155,.495),(.975,-.155,.495)],[bol('plaka',*v) for v in((0,1),(1,1),(1,0),(0,0))])
q([(.86,-.9,.31),(.86,.9,.31),(-4.12,.86,.40),(-4.12,-.86,.40)][::-1],[bol('koyu',.5,.5)]*4)
# arka yüz: panel, boydan boya ince lambalar, tampon, plaka
E=yn[-1];r=[tuple(p) for p in E]+bg_(-4.13)[1:-1][::-1]+[tuple(p*(1,-1,1)) for p in E[::-1]];q(r,[bol('mavi',.5,.5)]*len(r));ku((-4.165,0,.50),(.12,1.84,.17),'krom');ku((-4.14,0,.785),(.03,1.62,.15),'krom')
for s in(-1,1): ku((-4.16,s*.60,.785),(.02,.36,.115),'kirmizi');ku((-4.165,s*.33,.785),(.02,.10,.115),'krom')
q([(-4.232,.155,.43),(-4.232,-.155,.43),(-4.232,-.155,.58),(-4.232,.155,.58)],[bol('plaka',*v) for v in((0,1),(1,1),(1,0),(0,0))])
for s in(-1,1): bo((-1.18,s*.885,.99),(-1.13,s*1.0,1.06),.010,'krom',5);bo((-1.17,s*1.02,1.085),(-1.10,s*1.02,1.085),.052,'krom',12)
bo((-.55,-.80,.97),(-.62,-.80,1.78),.005,'krom',4)
q([(-4.6,-1.22,.012),(1.3,-1.22,.012),(1.3,1.22,.012),(-4.6,1.22,.012)],[(0,0),(1,0),(1,1),(0,1)],'TN_Golge');fbx('SM_DV_Sedan')
for a in(V,F,U,M): a.clear()
n=28;r_=[(.34,-.10),(.34,.075),(.325,.098),(.25,.095),(.235,.055),(.12,.055),(.10,.085),(0,.095)]
for (r0,y0),(r1,y1) in zip(r_,r_[1:]):
    for j in range(n):
        C=lambda r,y,j:(r*math.cos(2*math.pi*j/n),y,r*math.sin(2*math.pi*j/n));u=lambda r,j:bol('teker',.5+.488*r/.34*math.cos(2*math.pi*j/n),.5-.488*r/.34*math.sin(2*math.pi*j/n));P=[C(r0,y0,j),C(r1,y1,j),C(r1,y1,j+1),C(r0,y0,j+1)]
        q(P if r1>0 else P[:2]+P[3:],([bol('lastik',.5,.5)]*4 if y0<0 else [u(r0,j),u(r1,j),u(r1,j+1),u(r0,j+1)]) if r1>0 else [u(r0,j),u(0,j),u(r0,j+1)])
q([(.34*math.cos(2*math.pi*j/n),-.10,.34*math.sin(2*math.pi*j/n)) for j in range(n)],[bol('lastik',.5,.5)]*n);fbx('SM_DV_SedanTeker')
