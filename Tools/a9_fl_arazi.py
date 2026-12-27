# YENİ EARTH BASE, 2 × 2 km arazi (sahibin onayı 27 Aralık 2026). -> Kaynak_Varliklar/Florida/arazi.r16 (2017 × 2017, 1 m), T_FL_Maske.png (R toprak, G biçilmiş çim, B kuru çalılık), arazi_onizleme.png
# Eksen: Unreal, metre; sıfır eski dünyanın tünel ağzıdır, böylece üssün, kasabanın ve rampanın bilinen yerleri aynen geçerlidir. +X doğu (rampa, Atlantik), -Y kuzey (kasaba, ev).
# Coğrafya: Cape Canaveral'ın kıyı adaları gibi. Doğuda okyanus, kumsal ve kumul; batıda sığ lagün; kuzey ve güneyde su yolu. Haritanın sınırı gerçek sudur.
import numpy as np,cv2
R='/home/claude/aether9/';N=2017;X0,Y0=-700.,-1500.;DENIZ=-1.2;ZO=15.;YERALTI=-.06
x=np.arange(N)+X0;y=np.arange(N)+Y0;X,Y=np.meshgrid(x.astype('f'),y.astype('f'));rg=np.random.default_rng(1969)
def g(s): a=cv2.GaussianBlur(rg.normal(0,1,(N//4+1,N//4+1)).astype('f'),(0,0),s/4);a=cv2.resize(a,(N,N),interpolation=cv2.INTER_CUBIC);return (a-a.mean())/a.std()
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
n1,n2,n3=g(90),g(28),g(180)
h=.55+.35*n1+.10*n2+.25*n3                                                         # alçak, hafif dalgalı kıyı toprağı
# --- düz tutulan yerler: üs, kasaba, ev, ana yol (gerçekte de dolgu yapılmış yerler)
def kutu(x0,y0,x1,y1,k): dx=np.maximum(np.maximum(x0-X,X-x1),0);dy=np.maximum(np.maximum(y0-Y,Y-y1),0);return 1-ss(0,k,np.hypot(dx,dy))
duz=np.maximum.reduce([kutu(-70,-196,176,80,45),kutu(-60,-640,150,-185,55),kutu(36,-1260,58,78,16),1-ss(48,95,np.hypot(X-30,Y+1250))])
# --- rampa seti: tepesi ölçülmüş 11,88 m (A9_Rampa.bin), sekizgen; yamaç 1:4,5. Batıdan araç yolu %14,5 ile, kuzeyden paletli taşıyıcının yolu %5 ile çıkar (LC-39 rampalarının eğimi de %5'tir)
TEPE=11.88;dx,dy=np.abs(X-330),np.abs(Y);sek=np.maximum(np.maximum(dx,dy),(dx+dy)*.7071*1.02);r=np.clip(TEPE-(sek-104)/4.5,0,TEPE)
r=np.where(sek>98,TEPE-(np.maximum(sek-104,0)+6*np.exp(-np.maximum(sek-104,0)/6)-6*0)/4.5+6/4.5*0,r);r=np.clip(r,0,TEPE)
bati=np.clip((X-150)*.145,0,TEPE)*(X<330)*(1-ss(7,30,np.abs(Y-.65)));kuz=np.clip(TEPE-.05*np.maximum(-Y-100,0),0,TEPE)*(Y<0)*(1-ss(21,62,np.abs(X-330)))
r=np.maximum.reduce([r,bati,kuz]);r=cv2.GaussianBlur(r.astype('f'),(0,0),1.6)
# üs gölü: mevcut lagünün ölçülmüş yeri
gl=1-ss(.72,1.12,np.hypot((X-86)/36.,(Y-106)/24.)+.05*n2)
h=h*(1-duz);h=np.where(r>.02,h*(1-ss(.0,.8,r))+r,h);h=h*(1-gl)-2.2*gl
# --- kıyılar
kiy=9*n2+16*n1
dogu=X-(985+kiy*.8);kumul=2.4*np.exp(-((dogu+62+4*n2)/15.)**2)*(.75+.25*np.tanh(n2))+1.1*np.exp(-((dogu+100)/22.)**2)
h=h+kumul*(1-ss(-20,0,dogu));h=np.where(dogu>-45,h*(1-ss(-45,-8,dogu))+(1.1-1.1*ss(-45,0,dogu)-.045*np.maximum(dogu,0)-1.2*ss(-6,24,dogu))*ss(-45,-8,dogu),h)
def su(d,dip,en): 
    global h;k=ss(-en,en*.35,d);h=h*(1-k)+dip*k
su(-(X+575+kiy),-2.6,34);su(Y-(430+kiy),-2.8,30);su(-(Y+1405+kiy*.8),-2.8,30)         # lagün, güney ve kuzey su yolu
h=h+YERALTI;h=np.clip(h,-8.,30.)
v=np.clip(np.round(h*100/ZO*128+32768),0,65535).astype('<u2');v.tofile(R+'Kaynak_Varliklar/Florida/arazi.r16')
# --- maske
yol=np.abs(X-47.25);top=np.clip(ss(8.5,4.2,yol)*((Y<74)&(Y>-1245))+.55*ss(.62,.95,.5+.5*np.tanh(n2*1.3))*(1-duz)*.6,0,1)
bic=np.clip(np.maximum.reduce([kutu(-60,-190,170,74,10),kutu(-50,-630,140,-190,12),1-ss(30,46,np.hypot(X-36,Y+1262)),ss(.3,2.,r)]),0,1);cal=np.clip(ss(-.2,.9,n1*.7+n3*.6)*(1-bic),0,1)
cv2.imwrite(R+'Kaynak_Varliklar/Florida/T_FL_Maske.png',cv2.resize((np.dstack([cal,bic,top])*255).astype('uint8'),(2048,2048),interpolation=cv2.INTER_AREA))
gy,gx=np.gradient(h);sh=np.clip(.62+(-gx*.7-gy*.7)*2.2,.2,1.25);c=np.zeros((N,N,3),'f');c[:]=(70,128,104);c=c*(1-bic[...,None]*.35)+np.float32((60,150,110))*bic[...,None]*.35;c=c*(1-cal[...,None]*.4)+np.float32((62,110,128))*cal[...,None]*.4;c=c*(1-top[...,None]*.7)+np.float32((120,160,186))*top[...,None]*.7
ku=ss(-.2,-.75,h)[...,None]+(ss(-75,-60,dogu)*(h>-1))[...,None]*.6;ku=np.clip(ku,0,1);c=c*(1-ku)+np.float32((170,206,222))*ku;c*=sh[...,None];s=(h<DENIZ)[...,None];c=np.where(s,np.float32((150,120,60))*(1+.06*np.clip(h[...,None],-6,0)),c)
c=np.clip(c,0,255).astype('uint8').copy()
for a,(px,py) in dict(PAD=(330,0),US=(80,-60),KASABA=(47,-400),EV=(47,-1250),TUNEL=(0,0)).items(): p=(int(px-X0),int(py-Y0));cv2.circle(c,p,7,(0,0,255),-1);cv2.putText(c,a,(p[0]+12,p[1]),0,1.1,(0,0,255),3)
cv2.line(c,(int(47-X0),int(74-Y0)),(int(47-X0),int(-1240-Y0)),(60,60,60),7)
cv2.imwrite(R+'Kaynak_Varliklar/Florida/arazi_onizleme.png',cv2.resize(np.clip(c,0,255).astype('uint8'),(1000,1000),interpolation=cv2.INTER_AREA));print(h.min(),h.max(),'su payi %.2f'%(h<DENIZ).mean(),'en dik',np.hypot(gx,gy).max())
