"""Walt'ın garajının sesleri -> Florida/AgirKurtarma/gorev/ses/SW_AK_*.wav.  Kural: Documentation/SES_DERSI.md.   python3 Tools/a9_hg_ses.py
Vuruşlar gerçek kayıttan (OGA, Kenney; CC0). Zil fiziğinden kurulur: 20 Hz hatla sallanan tokmak iki ayrı çana sırayla vurur (saniyede 40 vuruş); çanın üst sesleri çelik kubbenin katlarıdır. Çanların perdesi TAHMİNDİR."""
import os
s_=open(os.path.dirname(os.path.abspath(__file__))+'/a9_ck_mekanik_ses.py',encoding='utf-8').read()
exec(s_[:s_.index('# --- vurmalılar')]);exec(s_[s_.index('# --- dönenler'):s_.index('L=4.;N=')]);O=H+'Florida/AgirKurtarma/gorev/ses/SW_AK_'
def zil(p):
    L=3.2;n=int(L*SR);x=np.zeros(n);t=np.arange(n)/SR;C=[(1430*p,(1,2.31,3.87,5.6),(.9,.42,.18,.07)),(1790*p,(1,2.28,3.92,5.5),(.85,.45,.20,.06))]
    for f0,k_,g_ in C:
        for k,g in zip(k_,g_):      # her vuruş çanı yeniden besler; sönüm üst seslerde hızlı
            tau=.42/k;e=np.zeros(n)
            for i in range(80): j=int((.004+i/40.+(0 if f0<1600*p else 1/80.))*SR*1.0);e[j]+=1+.12*r.normal()
            e=sosfilt(np.array([[1,0,0,1,-np.exp(-1/(tau*SR)),0]]),e);x+=g*e*np.sin(2*np.pi*f0*k*t+r.uniform(0,6))
    x/=np.abs(x).max();v=np.zeros(n)
    for i in range(160): j=int((.004+i/80.)*SR);c=bp(oku(ME('light',i%5),2.2,0,.03),900,5000);v[j:j+len(c)]+=c[:n-j]*.10*(1+.3*r.normal())
    return oda(x*.8+v+.25*lp(v,700),.10,.16)      # masanın tahtası alçaktan titrer
for c in range(3):
    p=(1.,.95,1.05)[c];n=lambda ad:'%s_%d'%(ad,c+1)
    yaz(n('Telefon'),zil((1.,1.002,.998)[c]),.62)
    yaz(n('KepenkBas'),oda(kat(1.1,(0,.7,lp(oku(OG('metal_sheet_0%d.ogg'%(1,2,4)[c]),.55*p),1500)),(.01,1.,alt(.34,60,38)),(.06,.5,oku(OG('keys_0%d.ogg'%(c+1)),.45*p)),(.22,.35,lp(oku(OG('metal_falling_0%d.ogg'%(1+c%2)),.7*p,0,.6),2600))),.30,.3),.8)
    yaz(n('KepenkTik'),oda(kat(.5,(0,.7,lp(oku(ME('medium',c),.72*p),2600)),(.004,.7,alt(.18,84,60)),(.03,.3,oku(ME('light',c+1),.8*p)),(.05,.2,bp(oku(OG('metal_sheet_0%d.ogg'%(3,5,6)[c]),.8*p,0,.3),300,2400))),.28,.28),.55)
    yaz(n('KepenkDur'),oda(kat(1.3,(0,.9,lp(oku(OG('metal_slam_01.ogg'),.58*p),1500)),(.003,1.,alt(.40,52,34)),(.02,.55,lp(oku(OG('metal_sheet_0%d.ogg'%(6,1,3)[c]),.5*p),1900)),(.14,.25,lp(oku(OG('metal_spring_0%d.ogg'%(1+c%2)),.5*p,0,.5),2600))),.34,.34),.85)
    yaz(n('Kapak'),oda(kat(.35,(0,.5,oku(ME('light',c),1.15*p)),(.02,.2,oku(ME('light',c+2),1.3*p)),(.0,.12,alt(.1,160,120)))),.45)
    yaz(n('Dugme'),kat(.14,(0,.6,bp(oku(WO('light',c),1.5*p,0,.06),400,5000)),(.0,.1,alt(.06,180,140))),.32)
for c in range(3):      # meteorologun takımı: vana, ipin çözülüşü, okuma zili
    p=(1.,.95,1.05)[c];n=lambda ad:'%s_%d'%(ad,c+1)
    yaz(n('Vana'),oda(kat(.55,(0,.5,lp(oku(OG('gear%02d.flac'%(3,4,2)[c]),1.1*p,0,.3),4200)),(.02,.3,oku(ME('light',c),1.0*p)),(.0,.2,alt(.12,120,90)))),.45)
    yaz(n('Birak'),oda(kat(.7,(0,.5,bp(oku(OG('wood_misc_0%d.ogg'%(3,4,6)[c]),1.6*p,0,.3),500,6000)),(.05,.8,hava(.5,.10*p,500,3200,.02)))),.40)
    u=np.arange(int(1.6*SR))/SR;yaz(n('Zil'),kat(1.6,(0,.8,sum(np.sin(2*np.pi*f*p*u)*np.exp(-u/t_)*g for f,t_,g in((2210,.55,1.),(5120,.22,.4),(8640,.10,.2)))),(0,.35,oku(ME('light',c+1),1.9*p,0,.05))),.42)
# kepenk yürürken: zincirin baklaları kasnağa oturur (sn'de 7), makaralar rayda döner, sac titrer
L=4.;N=int(L*SR);t=np.arange(N)/SR;x=.55*gur(L,lambda q:tepe(q,170,.6)+.6*tepe(q,620,.5)+.12*tepe(q,2600,.5),11)*(1+.35*np.sin(2*np.pi*2.25*t))
for i in range(28): c=lp(oku(ME('light',i%5),.8+.05*(i%3),0,.10),4200);j=int((i/7.+r.uniform(-.012,.012))*SR)%N;ix=(j+np.arange(len(c)))%N;x[ix]+=c*2.6*(1+.25*r.normal())
dz('Kepenk',x,.12)
# demlik: buharın tıslaması (kamyonunkiyle aynı bant), altında fokurdama ve kapağın tıkırtısı
b=np.fft.irfft(np.fft.rfft(np.random.default_rng(5).standard_normal(N))*(lambda q:tepe(np.maximum(q,1),3600,.75))(np.fft.rfftfreq(N,1/SR)),N);b/=b.std();x=b*(1+.30*gur(L,lambda q:(q<6)*1.,12))
for i in range(52):      # kabarcık: yükselen kısa ton
    f0=r.uniform(620,1500);d=r.uniform(.012,.030);m=int(d*SR);u=np.arange(m)/SR;c=np.sin(2*np.pi*(f0*u+f0*5*u*u))*np.exp(-u/(d*.35))*(1-np.exp(-u/.0015));ix=(int(r.uniform(0,N))+np.arange(m))%N;x[ix]+=c*r.uniform(.8,2.2)
for i in range(22): c=oku(ME('light',i%5),1.5,0,.05);ix=(int(r.uniform(0,N))+np.arange(len(c)))%N;x[ix]+=c*r.uniform(.5,1.5)
dz('Demlik',x,.10)
# BAY 3: damga, fişin oturması, ucun değmesi, kurşun kalem, köprü vincin motoru
for c in range(3):
    p=(1.,.95,1.05)[c];n=lambda ad:'%s_%d'%(ad,c+1)
    yaz(n('Damga'),oda(kat(.45,(0,.8,lp(oku(OG('wood_misc_0%d.ogg'%(3,4,6)[c]),.8*p,0,.3),2600)),(.0,.9,alt(.12,96,62)),(.012,.35,oku(ME('light',c),.9*p)),(.10,.2,oku(ME('light',c+1),1.2*p))),.10,.16),.6)
    yaz(n('FisOtur'),oda(kat(.4,(0,.6,oku(ME('light',c),1.3*p)),(.05,.9,lp(oku(ME('medium',c),1.1*p,0,.2),5000)),(.05,.3,alt(.07,170,120))),.10,.16),.5)
    yaz(n('UcDeger'),kat(.12,(0,.6,bp(oku(ME('light',c+1),1.9*p,0,.06),900,8000))),.22)
# kalem: üç rakam ve nokta; kâğıtta sürtünme bandı, her çizgide yükselip iner
n=int(2.0*SR);x=np.zeros(n);g=np.random.default_rng(9)
for a,m in((.02,.30),(.46,.05),(.86,.32),(1.28,.30)):
    for j in range(1 if m<.1 else 2): d=m/(1 if m<.1 else 2)*.85;k=int(d*SR);u=np.linspace(0,1,k);b=bp(g.standard_normal(k),1400,7000)*np.sin(np.pi*u)**.6*(1+.4*np.interp(u,np.linspace(0,1,14),g.standard_normal(14)));i=int((a+j*m/2)*SR);x[i:i+k]+=b*.5
    k=int(.03*SR);i=int(a*SR);x[i:i+k]+=lp(g.standard_normal(k),900)*np.exp(-np.linspace(0,6,k))*1.4
yaz('Kalem',x,.20)
# köprü vincin motoru: 60 Hz'in iki katı uğultu, dişli kutusu, rayda tekerlek
x=.9*gur(L,lambda q:tepe(q,120,.10)+.5*tepe(q,240,.10)+.25*tepe(q,480,.12),21)+.55*gur(L,lambda q:tepe(q,310,.5)+.35*tepe(q,900,.4),22)*(1+.25*np.sin(2*np.pi*3.*t))
for i in range(16): c=lp(oku(ME('medium',i%4),.55,0,.2),1500);ix=(int((i/4.+r.uniform(-.02,.02))*SR)%N+np.arange(len(c)))%N;x[ix]+=c*1.2
dz('BayMotor',x,.12)
for c in range(3):      # BAY 3 tezgâhının resepsiyon zili: gerçek daktilo zili (ding1, _stubb, CC0) ve düğmenin tıkı
    p=(1.,.985,1.012)[c];yaz('Cingirak_%d'%(c+1),oda(kat(1.6,(0,.35,oku(ME('light',c),1.5*p,0,.05)),(.006,.9,oku('ding1.wav',1.32*p,0,1.5))),.10,.16),.45)
