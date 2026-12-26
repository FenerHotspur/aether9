# PORT HALCYON'un mahallesi: iki ahşap ev (sahibin dört yönlü paftası, dort_yon/01: ön, yan, arka duvar ve sac çatı resmin kendisi; 90 piksel = 1 m) ve iki beton blok ev (1960'lar Florida evi: panjur cam, araba sundurması, delikli tuğla perde, geniş saçak).
# -> Paket/Kasaba/SM_KB_{EvA,EvB,EvC,EvD,Bahce}.fbx + T_KB_Evler.png.  python3 Tools/a9_kb_evler.py     Ön yüz -Y'ye bakar, y = 0; SM_KB_Bahce kasabanın ekseninde. Işığı: Tools/a9_ev_isik.py EvA kb ...
import bpy,math,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
z_=open('/home/claude/aether9/Tools/a9_kb_kose.py',encoding='utf-8').read()
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();s0=open('/home/claude/aether9/Tools/a9_oy_orman.py',encoding='utf-8').read();exec(s0[:s0.index("KD='/home")])
R_='/home/claude/aether9/Kaynak_Varliklar/';K=R_+'Paket/Kasaba/';rg=np.random.default_rng(1958);NX,NY=4096,2048;A=np.zeros((NY,NX,4),'uint8');A[:]=(90,96,100,200);Y={}
def kp(ad,t,x,y,a=225): h,w=t.shape[:2];A[y:y+h,x:x+w,:3]=np.clip(t,0,255);A[y:y+h,x:x+w,3]=a;Y[ad]=(x,y,w,h)
I=cv2.imread(R_+'Paketler_2612/dort_yon/asil/4k/01_turnaround_farmhouse_exterior_4k.png').astype('f')
def gr(sx,sy,h,w): a=cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=sx,sigmaY=sy);return a/a.std()
def fon(t):                                                                         # stüdyo zemini duvar rengine döner
    m=((t.min(2)>196)&(t[...,0]>=t[...,2]+2)).astype('uint8');m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9),'uint8'));m=cv2.dilate(m,np.ones((5,5),'uint8'));o=t.copy();o[m>0]=(26,28,30);return o
def boya(t,c):                                                                      # yalnız açık krem tahta boyanır; ahşap, sac ve tuğla kalır
    l=t.mean(2);s=t.max(2)-t.min(2);m=np.clip((l-88)/30,0,1)*np.clip((62-s)/20,0,1)*(t[...,2]>=t[...,0]-2);m=cv2.GaussianBlur(m.astype('f'),(0,0),1.)[...,None];return t*(1-m)+(l[...,None]*np.float32(c[::-1])/200.)*m
AH=dict(on=(90,1112,866,1352),yan=(1085,820,1846,1352),arka=(2012,1050,2886,1352),sac=(186,832,850,1034),baca=(1545,860,1592,1330))
for v,c in enumerate((None,(168,196,190))):
    x0=v*1700
    for ad,(a,b,c_,d),x,y in(('on',AH['on'],0,0),('yan',AH['yan'],0,244),('arka',AH['arka'],780,0),('sac',AH['sac'],780,306),('baca',AH['baca'],1450,306)):
        t=I[b:d,a:c_].copy();t=fon(t) if ad=='yan' else t
        if c and ad not in('sac','baca'): t=boya(t,c)
        if c and ad=='sac': t=t*np.float32((.86,.90,.98))
        kp(ad+str(v),t,x0+x,y,150 if ad=='sac' else 225)
        if ad=='on': A[y+34:y+150,x0+x+146:x0+x+286,3]=44;A[y+34:y+150,x0+x+480:x0+x+620,3]=44      # perdeli pencereler akşam içeriden yanar
        if ad=='yan':
            for u,w,p,r in((372,600,60,110),(645,600,60,110),(480,180,55,105)): u0,w0=u-85+0-0,w;A[y+w0-0-20-0:y+w0+90,x0+x+u0-20:x0+x+u0+p-20,3]=44 if y+w0+90<y+t.shape[0] else 225
# ---- beton blok ev
def blok(c,h=520,w=1000):                                                          # 40 x 20 cm bloklar boyalı; derz belli belirsiz, su izi, yosunlu dip. 5 m x 2,6 m
    yy,xx=np.mgrid[0:h,0:w].astype('f');s=(yy//40).astype(int);d=np.minimum(np.abs((yy%40)),np.abs(((xx+(s%2)*40)%80)));t=np.float32(c[::-1])*(1+.030*gr(50,50,h,w)+.018*gr(1,1,h,w)-.075*np.exp(-(d/1.6)**2)+.02*gr(3,60,h,w))[...,None]
    dip=np.clip((yy-h*.84)/(h*.16),0,1)**1.6;t=t*(1-.34*dip[...,None])+np.float32((58,78,74))*.18*dip[...,None];ak=np.clip(gr(5,90,h,w)*.6-.8,0,1)*np.clip(1-yy/(h*.7),0,1);return t*(1-.22*ak[...,None])
def panjur(w=300,h=220,c=(226,224,212)):                                            # jalousie: yatay cam kanatlar, alüminyum çerçeve, arkasında perde
    t=np.zeros((h,w,3),'f');yy,xx=np.mgrid[0:h,0:w].astype('f');k=(yy%16)/16;t[:]=np.float32((92,98,86))*(.55+.75*k)[...,None]*(1+.10*np.sin(xx/9)*np.exp(-((xx-w*.25)/(w*.2))**2))[...,None];t[(yy%16)<1.6]=(150,156,156)
    for a in(0,w//2-3,w-8): t[:,a:a+8]=np.float32(c[::-1])
    t[:8]=t[-8:]=np.float32(c[::-1]);return t
def kapi(c,w=130,h=270): t=np.zeros((h,w,3),'f');t[:]=np.float32(c[::-1])*(1+.03*gr(2,30,h,w))[...,None];t[:7]=t[:,:7]=t[:,-7:]=(212,220,222);[cv2.rectangle(t,(24,a),(w-24,b),tuple(float(v)*.72 for v in c[::-1]),2) for a,b in((26,70),(86,130),(146,190),(206,250))];[t.__setitem__((slice(a+6,b-5),slice(30,w-30)),(74,84,82)) for a,b in((26,70),(86,130))];cv2.circle(t,(w-20,146),5,(90,170,196),-1,cv2.LINE_AA);return t
kp('blokC',blok((206,170,156)),0,820);kp('blokD',blok((158,190,180)),1004,820);kp('blokb',blok((216,212,198)),2008,820)
for i,c in enumerate(((60,110,112),(176,86,52))): kp('kapi%d'%i,kapi(c),0+i*134,1344)
kp('panjur',panjur(),272,1344,44);kp('panjur2',panjur(150,130),576,1344,44)
h_,w_=300,600;yy,xx=np.mgrid[0:h_,0:w_].astype('f');t=np.float32((104,112,116))*(1+.09*gr(1.1,1.1,h_,w_)+.06*gr(30,30,h_,w_))[...,None]*(1-.20*((yy%25)<2))[...,None]*(1-.14*((((xx+(yy//25)*17)%50))<1.6))[...,None]*(1+.07*np.float32(rg.normal(0,1,(12,14)))[(yy//25).astype(int)%12,((xx+(yy//25)*17)//50).astype(int)%14])[...,None];kp('kiremit',t,730,1344,235)      # asfalt şıngıl, beyazımsı
h_=300;yy,xx=np.mgrid[0:h_,0:h_].astype('f');u=(xx%60)-30;v=(yy%60)-30;r=np.hypot(u,v);de=((r<24)&(r>0)&~((np.abs(u)<4)|(np.abs(v)<4))|(np.hypot(np.abs(u)-30,np.abs(v)-30)<9));t=np.where(de[...,None],np.float32((34,38,36)),np.float32((196,206,210))*(1+.04*gr(12,12,h_,h_)[...,None]));t*=(1-.25*((np.abs(u)>28.6)|(np.abs(v)>28.6)))[...,None];kp('delikli',t,1334,1344,230)      # delikli blok
t=blok((178,172,160),260,520)*.96;kp('beton',t,1638,1344,230)
F2='/home/claude/aether9/Content/Slate/Fonts/BarlowCondensed-Medium.ttf'
def tab(w,h,bg,L,cer=None):
    im=Image.new('RGB',(w,h),bg);d=ImageDraw.Draw(im)
    if cer: d.rectangle([6,6,w-7,h-7],outline=cer,width=5)
    [d.text((w/2,y),s,font=ImageFont.truetype(F2,b),fill=c,anchor='mm') for s,y,b,c in L];return np.asarray(im)[:,:,::-1].astype('f')*(1+.04*gr(9,9,h,w))[...,None]
kp('sokak',tab(420,90,(38,92,66),(('GARDENIA LANE',46,62,(236,236,226)),)),2162,1344);kp('satilik',tab(260,200,(240,236,222),(('FOR RENT',50,62,(170,40,34)),('ENGINEERS',112,44,(40,44,60)),('WELCOME',160,44,(40,44,60))),(170,40,34)),2586,1344)
AD=('MARLOW ST','HALE','OKAFOR','LINDQVIST','BAKER','RUIZ','TANAKA','WHITFIELD');[kp('ad%d'%i,tab(180,60,(222,220,208),((s,31,40,(34,40,52)),)),2850+(i%4)*184,1344+(i//4)*64) for i,s in enumerate(AD[1:]+('CORBIN',))]
def duz(ad,c,i,a=190,s=.05):
    t=np.float32(c[::-1])*(1+s*cv2.GaussianBlur(rg.normal(0,1,(110,110)).astype('f'),(0,0),7)[...,None]*8);x,y=2162+(i%14)*114,1560+(i//14)*114;A[y:y+110,x:x+110,:3]=t.clip(0,255);A[y:y+110,x:x+110,3]=a;Y[ad]=(x,y,110,110)
for i,z in enumerate((('beyaz',(222,218,204),210),('koyu',(24,25,26),220),('ahsap',(132,112,88),225),('celik',(150,154,154),110),('ampul',(255,206,128),25),('kirmizi',(166,44,36),150),('mavi',(54,92,132),150),('sari',(206,164,60),160),('yesil',(52,96,72),160),('lastik',(34,34,35),230),('krom',(188,192,192),70),('carsaf',(226,226,218),235),('havlu',(196,120,104),235),('gomlek',(120,150,178),235),('toprak',(74,56,40),240),('kursun',(92,96,98),180))): duz(z[0],z[1],i,z[2])
cv2.imwrite(K+'T_KB_Evler.png',A)
MT=['KB_Evler'];a=z_.index("MT=['KB_Kose'];")+len("MT=['KB_Kose'];");b=z_.index("# ================ KAFE");exec(z_[a:b])
E=.9;P9=90.
def poli(P,uv): n=np.cross(np.subtract(P[1],P[0]),np.subtract(P[2],P[0]));q(P,uv);return n
def cift(P,uv): q(P,uv)                                                            # malzeme iki yüzlüdür: tek yüz yeter (üst üste iki yüz ışık pişirmede siyahlanır)
def ahsap(v,ay):                                                                    # ay: +1 resimdeki gibi, -1 aynası
    n0=len(V);nf=len(F);X=lambda p:(p-497.5)/P9;Z=lambda p:(1400-p)/P9;D=lambda p:(p-1105)/P9
    of=lambda px,py:bol('on%d'%v,(px-90)/776,(py-1112)/240);yf=lambda px,py:bol('yan%d'%v,(px-1085)/761,(py-820)/532);af=lambda px,py:bol('arka%d'%v,(px-2012)/874,(py-1050)/302);sf=lambda a,b:bol('sac%d'%v,a,b)
    def onp(p0,p1,r0,r1,y,ic=0): q([(X(p0),y,Z(r1)),(X(p1),y,Z(r1)),(X(p1),y,Z(r0)),(X(p0),y,Z(r0))],[of(p0,r1),of(p1,r1),of(p1,r0),of(p0,r0)])
    onp(90,392,1112,1330,0);onp(553,866,1112,1330,0);onp(392,553,1112,1138,0);onp(400,546,1138,1330,1.52);onp(90,866,1328,1352,-.02)      # orta göz açıktır: kapı 1,5 m içeride
    for px,s in((392,1),(553,-1)): P=[(X(px),0,Z(1330)),(X(px),1.52,Z(1330)),(X(px),1.52,Z(1138)),(X(px),0,Z(1138))];q(P if s<0 else P[::-1],[yf(1256,1330),yf(1330,1330),yf(1330,1138),yf(1256,1138)][::(1 if s<0 else -1)])
    q([(X(392),0,.80),(X(553),0,.80),(X(553),1.52,.80),(X(392),1.52,.80)],[bol('ahsap',a,b) for a,b in((0,0),(1,0),(1,1),(0,1))]);q([(X(392),0,2.90),(X(553),0,2.90),(X(553),1.52,2.90),(X(392),1.52,2.90)][::-1],[bol('ahsap',.2,.2)]*4)
    for px in(98,222,384,558,716,858): ku((X(px),-.03,(2.92+.78)/2),(.13,.10,2.14),'beyaz')
    ku((0-.02,-.05,2.95),(8.7,.14,.12),'beyaz')
    # basamak ve korkuluk
    for i in range(4): ku((X(472),-.14-.26*(3-i),.10+.19*i),(1.86,.30,.05),'ahsap');ku((X(472),-.02-.26*(3-i),.05+.19*i),(1.80,.03,.18),'koyu')
    for px in(386,560): bo((X(px),-1.02,0),(X(px),-1.02,1.02),.045,'ahsap',6);bo((X(px),-1.02,.98),(X(px),-.02,1.68),.035,'ahsap',5);[bo((X(px),-1.02+t,.70*t),(X(px),-1.02+t,.98+.70*t),.016,'ahsap',4) for t in(.25,.5,.75)]
    SX,WX=X(866),X(862);LX=X(90);MX=X(245)                                      # sağ duvar, sol sundurma, ana gövdenin solu
    # sağ yan: tek yüz, resmin çizgisiyle
    G_=[(1105,1328),(1246,1328),(1246,1066),(1105,1118)];q([(SX,D(a),Z(b)) for a,b in G_],[yf(a,b) for a,b in G_])
    G_=[(1246,1350),(1712,1350),(1712,1048),(1477,836),(1246,1048)];q([(SX,D(a),Z(b)) for a,b in G_],[yf(a,b) for a,b in G_]);G_=[(1712,1350),(1843,1350),(1843,1118),(1712,1068)];q([(SX,D(a),Z(b)) for a,b in G_],[yf(a,b) for a,b in G_]);G_=[(1105,1350),(1246,1350),(1246,1328),(1105,1328)];q([(SX,D(a),Z(b)) for a,b in G_],[yf(a,b) for a,b in G_])
    # baca
    for (d0,d1,z0,z1,w_) in((D(1520),D(1612),0,2.0,.42),(D(1541),D(1592),2.0,7.0,.40)): c=((d0+d1)/2,z0,z1);[q(P,u) for P,u in(([(SX+w_,d0,z0),(SX+w_,d1,z0),(SX+w_,d1,z1),(SX+w_,d0,z1)],[bol('baca%d'%v,*t) for t in((0,1),(1,1),(1,1-(z1-z0)/5.2),(0,1-(z1-z0)/5.2))]),([(SX,d0,z0),(SX+w_,d0,z0),(SX+w_,d0,z1),(SX,d0,z1)],[bol('baca%d'%v,*t) for t in((0,1),(.8,1),(.8,1-(z1-z0)/5.2),(0,1-(z1-z0)/5.2))]),([(SX+w_,d1,z0),(SX,d1,z0),(SX,d1,z1),(SX+w_,d1,z1)],[bol('baca%d'%v,*t) for t in((0,1),(.8,1),(.8,1-(z1-z0)/5.2),(0,1-(z1-z0)/5.2))]))]
    ku((SX+.20,(D(1541)+D(1592))/2,7.02),(.56,.72,.14),'toprak');q([(SX,D(1541),7.0-5.2+.01),(SX,D(1592),1.81),(SX,D(1592),7.0),(SX,D(1541),7.0)][::-1],[bol('baca%d'%v,*t) for t in((0,1),(1,1),(1,0),(0,0))][::-1])
    # sol yan: ana gövdenin kalkanı içeride, önünde telli sundurma sürer
    G_=[(1246,1350),(1712,1350),(1712,1048),(1477,836),(1246,1048)];q([(MX,D(a),Z(b)) for a,b in G_][::-1],[yf(1256+(a-1246)*.17,1062+(b-836)*.55) for a,b in G_][::-1])      # yalnız tahta kaplama, yatay sıraları düz
    TL=[(1105,1328),(1246,1328),(1246,1128),(1105,1128)]
    for i in range(5): d0=i*D(1843)/5;q([(LX,d0+(a-1105)/P9*(D(1843)/5/1.567),Z(b)) for a,b in TL][::-1],[yf(a,max(b,1118)) for a,b in TL][::-1]);ku((LX-.02,d0,(2.92+.78)/2),(.10,.13,2.14),'beyaz')
    ku((LX-.02,D(1843),(2.92+.78)/2),(.10,.13,2.14),'beyaz');ku((LX,D(1474),.68),(.05,D(1843)+.02,.26),'beyaz');ku((LX-.03,D(1474),2.98),(.12,D(1843),.14),'beyaz')
    # arka: solda ana gövde, sağda çıkma ve sundurma
    RX=lambda p:4.05-(p-2012)/102.5
    for a,b,y,r0 in((2012,2385,D(1712),1052),(2385,2886,D(1843),1120)): q([(RX(a),y,Z(1350)),(RX(b),y,Z(1350)),(RX(b),y,Z(r0)),(RX(a),y,Z(r0))],[af(a,1350),af(b,1350),af(b,r0),af(a,r0)])
    q([(RX(2385),D(1843),Z(1350)),(RX(2385),D(1712),Z(1350)),(RX(2385),D(1712),Z(1068)),(RX(2385),D(1843),Z(1118))][::-1],[yf(1842,1350),yf(1715,1350),yf(1715,1070),yf(1842,1118)][::-1])
    # çatılar: sac levha, alt yüzü ve kalkan tahtası
    def sac(P,na,nb): cift(P,[sf(na*u,nb*w) for u,w in((0,1),(1,1),(1,0),(0,0))])
    RD,RZ=D(1477),6.42;x0,x1=X(225),X(880)
    for s in(-1,1):
        ed=RD+s*2.86;ez=3.98;m_=[(x0,ed,ez),(x1,ed,ez),(x1,RD,RZ),(x0,RD,RZ)];sac(m_,1.,1.)
        for x in(x0,x1): P=[(x,ed,ez-.02),(x,ed,ez-.17),(x,RD,RZ-.17),(x,RD,RZ-.02)];cift(P,[bol('beyaz',.5,.5)]*4)
        ku(((x0+x1)/2,ed-s*.01,ez-.09),(x1-x0,.05,.16),'beyaz')
    bo((x0,RD,RZ+.01),(x1,RD,RZ+.01),.06,'celik',6)
    ex,fy,wz,tz=.28,-.30,3.16,3.80                                                  # sundurma: ön ve sol, köşesi kırma
    sac([(LX-ex,fy,wz),(SX+ex,fy,wz),(SX+.10,D(1250),tz),(MX,D(1250),tz)],1.1,.5);sac([(LX-ex,D(1843)+.3,wz),(LX-ex,fy,wz),(MX,D(1250),tz),(MX,D(1712),tz)],1.0,.5);sac([(RX(2385)+.2,D(1843)+.3,wz),(LX-ex,D(1843)+.3,wz),(MX,D(1712),tz),(RX(2385)+.2,D(1712),tz)],.6,.5)
    ku(((LX+SX)/2,fy+.02,wz-.05),(SX-LX+2*ex,.04,.12),'beyaz');ku((LX-ex+.02,(fy+D(1843)+.3)/2,wz-.05),(.04,D(1843)+.3-fy,.12),'beyaz')
    # ayaklar ve altı
    for x in(LX+.18,X(245),X(400),X(572),X(720),SX-.18):
        for y in(.18,D(1262),D(1400),D(1700),D(1828)): ku((x,y,.27),(.32,.32,.55),'beton')
    q([(LX+.9,.9,.02),(SX-.5,.9,.02),(SX-.5,.9,.6),(LX+.9,.9,.6)],[bol('koyu',.5,.5)]*4);q([(LX+.7,.7,.56),(SX-.1,.1,.56),(SX-.1,D(1840),.56),(LX+.1,D(1840),.56)][::-1],[bol('koyu',.5,.5)]*4)
    for s,x in((1,SX-.5),(-1,LX+.9)): P=[(x,.9,.02),(x,7.4,.02),(x,7.4,.6),(x,.9,.6)];q(P if s>0 else P[::-1],[bol('koyu',.5,.5)]*4)
    # sundurma lambası, salıncaklı sandalye
    ku((X(545),1.44,2.35),(.12,.12,.20),'ampul')
    if ay<0:
        for i in range(n0,len(V)): x,y,z=V[i];V[i]=(-x,y,z)
        for i in range(nf,len(F)): F[i]=tuple(F[i][::-1]);U[i]=U[i][::-1]
ahsap(0,1);print('EvA',say());yaz_('SM_KB_EvA');ahsap(1,-1);print('EvB',say());yaz_('SM_KB_EvB')
def blokev(rk,kp_,ay):
    n0=len(V);nf=len(F);W0,W1,D,H=-5.6,4.0,7.6,2.62
    wl=lambda P0,ux,L,z0=.12,H_=H: dose(rk,(P0[0],P0[1],z0),ux,(0,0,1),L,H_-z0,5.,2.6)
    ku(((W0+W1)/2+1.9,D/2-.2,.06),(W1-W0+4.2,D+.8,.12),'beton')
    wl((W0,0),(1,0,0),W1-W0);wl((W1,0),(0,1,0),D);wl((W1,D),(-1,0,0),W1-W0);wl((W0,D),(0,-1,0),D)
    def pen(x,z,w,h,y=-.03,t='panjur'): on(t,x,x+w,z,z+h,y);ku((x+w/2,y-.03,z-.05),(w+.16,.14,.07),'beyaz');ku((x+w/2,y-.02,z+h+.03),(w+.10,.08,.06),'beyaz')
    pen(-5.0,.95,2.2,1.35);pen(-1.9,.95,2.2,1.35);pen(2.55,1.25,1.0,.95,t='panjur2')
    for x in(-5.15,-2.65,-2.05,.45): ku((x,-.035,1.62),(.30,.04,1.42),'yesil' if rk=='blokC' else 'beyaz')      # panjur kapağı
    on(kp_,.95,1.95,.12,2.20,-.03);ku((1.45,-.55,.10),(1.5,1.1,.08),'beton');ku((.72,-.10,1.92),(.12,.16,.20),'ampul')
    # çiçeklik: taş kaplama, delikli blok perde
    ku((-3.0,-.42,.32),(4.6,.62,.42),'beton');ku((-3.0,-.42,.55),(4.3,.46,.04),'toprak')
    for z in(0,): cift([(4.02,-.02,.12),(4.02,2.4,.12),(4.02,2.4,2.52),(4.02,-.02,2.52)],[bol('delikli',*t) for t in((0,1),(1,1),(1,0),(0,0))])
    # araba sundurması ve deposu
    for x,y in((7.75,.1),(7.75,2.7),(7.75,5.3)): bo((x,y,.12),(x,y,2.46),.045,'beyaz',7)
    dose(rk,(4.0,5.6,.12),(1,0,0),(0,0,1),3.8,2.4,5.,2.6);dose(rk,(7.8,5.6,.12),(0,1,0),(0,0,1),2.0,2.4,5.,2.6);on(kp_,4.6,5.5,.12,2.15,5.57)
    # kırma çatı, geniş saçak
    e=.75;a,b,c,d=W0-e,7.95+.35,-e,D+e;rz=3.72;ry=(c+d)/2;r0,r1=a+4.2,b-4.2;z=2.60
    for P in([(a,c,z),(b,c,z),(r1,ry,rz),(r0,ry,rz)],[(b,d,z),(a,d,z),(r0,ry,rz),(r1,ry,rz)]):
        for k in range(4): t=lambda s,h:tuple(np.array(P[0])*(1-s)*(1-h)+np.array(P[1])*s*(1-h)+np.array(P[2])*s*h+np.array(P[3])*(1-s)*h);q([t(k/4,0),t((k+1)/4,0),t((k+1)/4,1),t(k/4,1)],[bol('kiremit',*u) for u in((0,1),(1,1),(1,0),(0,0))])
    for P in([(b,c,z),(b,d,z),(r1,ry,rz)],[(a,d,z),(a,c,z),(r0,ry,rz)]): q(P,[bol('kiremit',*u) for u in((0,1),(1,1),(.5,0))])
    q([(a,c,z-.02),(b,c,z-.02),(b,d,z-.02),(a,d,z-.02)][::-1],[bol('beyaz',.5,.5)]*4)
    for c_,s in((((a+b)/2,c,z-.05),(b-a,.05,.20)),(((a+b)/2,d,z-.05),(b-a,.05,.20)),((a,(c+d)/2,z-.05),(.05,d-c,.20)),((b,(c+d)/2,z-.05),(.05,d-c,.20))): ku(c_,s,'beyaz')
    bo((1.2,ry,rz-.1),(1.2,ry,rz+2.2),.02,'celik',5);[bo((1.2-w,ry,rz+2.2-h),(1.2+w,ry,rz+2.2-h),.008,'celik',4) for w,h in((.75,0),(.6,.25),(.5,.5))]      # televizyon anteni
    for x in(-4.,-.8): on('panjur',x-1.,x+1.,.95,2.2,D+.03) if 0 else q([(x+1.,D+.03,.95),(x-1.,D+.03,.95),(x-1.,D+.03,2.2),(x+1.,D+.03,2.2)],[bol('panjur',*u) for u in((0,1),(1,1),(1,0),(0,0))])
    if ay<0:
        for i in range(n0,len(V)): x,y,z=V[i];V[i]=(-x,y,z)
        for i in range(nf,len(F)): F[i]=tuple(F[i][::-1]);U[i]=U[i][::-1]
blokev('blokC','kapi0',1);print('EvC',say());yaz_('SM_KB_EvC');blokev('blokD','kapi1',-1);print('EvD',say());yaz_('SM_KB_EvD')
# ================ bahçeler, kasabanın ekseninde. Yerler A9ExpeditionTown.cpp'deki TownPieces ile aynı
YER=[(-24,1,'A'),(-47,1,'C'),(-71,1,'B'),(-95,1,'D'),(-21,-1,'D'),(-45,-1,'B'),(-68,-1,'C'),(-92,-1,'A')];YB=15.
for i,(x,s,t) in enumerate(YER):
    g=lambda dx,y:(x+dx*s,s*y);r=np.random.default_rng(900+i)
    dx=6.0*(1 if t in'C' else -1 if t=='D' else 0) if t in'CD' else (-6.6 if t=='A' else 6.6)
    dx=dx if t in'CD' else dx
    for k in range(5): a,b=6.0+k*(YB-6)/5,6.0+(k+1)*(YB-6)/5+(.0 if k<4 else (5.4 if t in'CD' else 3));P=[(*g(dx-1.45,a),.012),(*g(dx+1.45,a),.012),(*g(dx+1.45,b-.03),.03),(*g(dx-1.45,b-.03),.03)];n=np.cross(np.subtract(P[1],P[0]),np.subtract(P[2],P[0]));q(P if n[2]>0 else P[::-1],[bol('beton',*u) for u in(((0,1),(1,1),(1,0),(0,0)) if n[2]>0 else ((0,0),(1,0),(1,1),(0,1)))])      # araba yolu
    yx=1.45*(1 if t in'C' else -1) if t in'CD' else -.28*(1 if t=='A' else -1)
    for k in range(6): a=7.2+k*(YB-1.4-7.2)/6;ku((*g(yx,a+.5),.02),(1.05,1.0,.05),'beton')      # evin yolu
    # posta kutusu ve isim
    mx=dx+(2.1 if dx<0 else -2.1);ku((*g(mx,6.1),.55),(.09,.09,1.1),'ahsap');ku((*g(mx,6.0),1.18),(.20,.50,.20),('krom','beyaz','mavi','kursun')[i%4]);ku((*g(mx+.12,6.05),1.26),(.02,.14,.05),'kirmizi')
    c=g(mx,5.735)
    P=[(c[0]-.42*s*0-.40,s*6.13,.80),(c[0]+.40,s*6.13,.80),(c[0]+.40,s*6.13,1.02),(c[0]-.40,s*6.13,1.02)];P=[(p[0],p[1]-s*.18,p[2]) for p in P];u=[bol('ad%d'%i,*w) for w in((0,1),(1,1),(1,0),(0,0))];q(P if s>0 else [P[1],P[0],P[3],P[2]],u)
    if i%3!=1:                                                                     # alçak çit: evin önünde, kapı aralıklı
        for a,b in((-9.5,min(yx,dx)-1.9),(max(yx,dx)+1.9,9.5)) if abs(yx-dx)<4.2 else ((-9.5,min(yx,dx)-1.6),(min(yx,dx)+1.6,max(yx,dx)-1.6),(max(yx,dx)+1.6,9.5)):
            m=int((b-a)/.16)
            if m<4: continue
            for z in(.30,.72): p0,p1=g(a,8.0),g(b,8.0);ku(((p0[0]+p1[0])/2,p0[1]+s*.03,z),(abs(p1[0]-p0[0]),.04,.07),'beyaz')
            for k in range(m+1): p=g(a+(b-a)*k/m,8.0);h=.92 if k%14 else 1.05;ku((p[0],p[1],h/2),(.075 if k%14 else .10,.022 if k%14 else .10,h),'beyaz')
    if i in(0,3,5,6):                                                              # arka bahçede çamaşır ipi
        for d_ in(-3.2,3.2): p=g(d_,28);bo((*p,0),(*p,1.95),.04,'celik',6);bo((p[0],p[1]-.6,1.92),(p[0],p[1]+.6,1.92),.025,'celik',5)
        for o in(-.5,0,.5): bo((*g(-3.2,28+o),1.9),(*g(3.2,28+o),1.9),.006,'beyaz',3)
        for k,(ad,w,h) in enumerate((('carsaf',1.5,1.25),('havlu',.6,.9),('gomlek',.55,.7),('carsaf',1.4,1.2),('mavi',.5,.75))): p=g(-2.5+k*1.25,28+(-.5,.5)[k%2]);P=[(p[0]-w/2,p[1],1.88-h),(p[0],p[1]+.05,1.86-h),(p[0]+w/2,p[1],1.88-h),(p[0]+w/2,p[1],1.89),(p[0]-w/2,p[1],1.89)];cift(P,[bol(ad,*u) for u in((0,1),(.5,1),(1,1),(1,0),(0,0))])
    if i in(1,4,7):                                                                # bahçe sandalyeleri: roketi seyretmeye dönük
        for o in(-.9,.6): 
            p=g(-4.2*(1 if t!='C' else -1)+o,11.2);z=.36
            for sx in(-.27,.27): bo((p[0]+sx,p[1]-.25,0),(p[0]+sx,p[1]+.22,.62),.013,'krom',5);bo((p[0]+sx,p[1]+.25,0),(p[0]+sx,p[1]-.22,.62),.013,'krom',5);bo((p[0]+sx,p[1]+s*.18,z),(p[0]+sx,p[1]+s*.42,.95),.013,'krom',5)
            for k in range(4): ku((p[0],p[1]-.20+k*.13,z),(.54,.09,.012),('yesil','beyaz')[k%2]);ku((p[0],p[1]+s*(.22+k*.05),z+.13+k*.13),(.54,.012,.09),('yesil','beyaz')[k%2])
    if i in(2,6):                                                                  # yan yatmış çocuk bisikleti
        p=g(3.4,10.5)
        for o in(-.38,.38):
            c=np.array((p[0]+o,p[1],.10));pr=[c+(.24*math.cos(a),.235*math.sin(a),.06*math.sin(a)) for a in np.linspace(0,2*math.pi,15)];boru(pr,.018,'lastik',4);[bo(tuple(c),tuple(pr[k]),.004,'krom',3) for k in range(0,14,2)]
        boru([(p[0]-.38,p[1],.10),(p[0]-.06,p[1]-.20,.13),(p[0]+.26,p[1]-.22,.15),(p[0]+.38,p[1],.10)],.017,'kirmizi',5);bo((p[0]-.06,p[1]-.2,.13),(p[0]-.05,p[1]-.36,.16),.012,'krom',4);boru([(p[0]+.26,p[1]-.22,.15),(p[0]+.25,p[1]-.42,.05),(p[0]+.05,p[1]-.44,.24)],.012,'krom',5)
# sokağın tabelası ve kiralık levhası
bo((-9.4,8.6,0),(-9.4,8.6,2.7),.035,'celik',7)
for s in(-1,1): P=[(-9.4-.62,8.6+s*.02,2.44),(-9.4+.62,8.6+s*.02,2.44),(-9.4+.62,8.6+s*.02,2.70),(-9.4-.62,8.6+s*.02,2.70)];u=[bol('sokak',*w) for w in((0,1),(1,1),(1,0),(0,0))];q(P if s<0 else [P[1],P[0],P[3],P[2]],u)
x,s=-92,-1;ku((x+3.6,-7.4,.75),(.06,.06,1.5),'beyaz');cift([(x+2.95,-7.36,.70),(x+4.25,-7.36,.70),(x+4.25,-7.36,1.50),(x+2.95,-7.36,1.50)][::-1],[bol('satilik',*w) for w in((1,1),(0,1),(0,0),(1,0))][::-1])
print('bahçe',say());yaz_('SM_KB_Bahce')
