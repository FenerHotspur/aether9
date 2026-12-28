"""Vinç helikopterinin sesleri -> Florida/AgirKurtarma/ses/SW_VH_*.wav.  Kural: Documentation/SES_DERSI.md.   python3 Tools/a9_vh_ses.py
Fiziğinden: 185 devir/dk x altı pala = saniyede 18,5 vuruş; kuyruk rotoru 850 devir/dk x dört pala = 56,7 Hz; türbin ve dişli yüksek ve ince tonlar. Vurmalılar gerçek kayıttan (OGA, Kenney; CC0). Gerçek helikopter kaydı yoktur: SENTEZ."""
import os
s_=open(os.path.dirname(os.path.abspath(__file__))+'/a9_ck_mekanik_ses.py',encoding='utf-8').read()
exec(s_[:s_.index('# --- vurmalılar')]);exec(s_[s_.index('# --- dönenler'):s_.index('L=4.;N=')]);O=H+'Florida/AgirKurtarma/ses/SW_VH_'
F0=18.5;L=108/F0;N=int(round(L*SR));t=np.arange(N)/SR      # 18 tam rotor turu
def gur(L_,sekil,s=0): q=np.fft.rfftfreq(N,1/SR);x=np.fft.irfft(np.fft.rfft(np.random.default_rng(170+s).standard_normal(N))*sekil(np.maximum(q,1)),N);return x/x.std()
tur=lambda a,s:1+a*np.interp(t*F0%6,range(7),np.r_[(g:=np.random.default_rng(s).normal(0,1,6)),g[:1]])      # altı pala birbirinin aynı değildir
def nabiz(ka,ge): f=(t*F0+ka)%1.;return np.exp(-((np.minimum(f,1-f))/ge)**2)
# pala: basınç vuruşu (18,5 Hz'in katları), arkasından havanın yırtılması, altta gövdeyi titreten dalga
h=sum(np.sin(2*np.pi*F0*k*t+r.uniform(0,6)*.25+k*.7)*g for k,g in((1,1.),(2,.95),(3,.70),(4,.50),(5,.34),(6,.22),(8,.12)))
x=h*tur(.10,3)*.9+nabiz(0,.055)*gur(L,lambda q:tepe(q,130,.6)+.35*tepe(q,420,.5),1)*2.4*tur(.16,4)+nabiz(.10,.13)*gur(L,lambda q:tepe(q,900,.7)+.4*tepe(q,2300,.6),2)*.75*tur(.2,5)+.30*gur(L,lambda q:tepe(q,300,1.),3)
dz('Pala',np.tanh(x/x.std()*.8),.20)
# iki türbin: kompresörün çığlığı iki ayrı devirde, emişin ve egzozun soluğu
x=ton(L,(3120,3164,6240,1560),(.55,.5,.16,.2),((F0,.10),))+.95*gur(L,lambda q:tepe(q,2600,.55)+.7*tepe(q,5200,.4),4)*(1+.10*gur(L,lambda q:(q<8)*1.,5))+1.0*gur(L,lambda q:tepe(q,360,.8),6)
dz('Turbin',x,.13)
# ana dişli kutusu: 670 ve 1.340 Hz diş geçişi, yan bantları rotorun turu
dz('Disli',ton(L,(672,1344,2016,455,910),(1.,.55,.25,.5,.25),((3.083,.25),(F0,.16)))*(1+.10*gur(L,lambda q:(q<4)*1.,7))+.5*gur(L,lambda q:tepe(q,760,.6),8),.12)
dz('Kuyruk',sum(np.sin(2*np.pi*(round(56.667*L)/L)*k*t+k)*g for k,g in((1,1.),(2,.8),(3,.55),(4,.36),(5,.24),(6,.15)))*(1+.18*np.sin(2*np.pi*(round(14.167*L)/L)*t))+.6*gur(L,lambda q:tepe(q,520,.7),9),.13)
# hidrolik vinç: motorun ötüşü, tamburda halatın sürtünmesi
dz('Vinc',ton(L,(412,824,1236,206),(.9,.5,.22,.5),((6.,.2),))+1.1*gur(L,lambda q:tepe(q,1500,.7)+.5*tepe(q,3600,.5),10)*(1+.35*np.sin(2*np.pi*(round(3.4*L)/L)*t)),.12)
for c in range(3):
    p=(1.,.94,1.06)[c];n=lambda a:'%s_%d'%(a,c+1)
    yaz(n('Kanca'),oda(kat(.8,(0,.8,lp(oku(ME('heavy',c),.7*p),2600)),(.003,.7,alt(.25,70,48)),(.05,.5,lp(oku(OG('metal_hit_0%d.ogg'%(1,3,4)[c]),.7*p),3600)),(.18,.3,oku(OG('keys_0%d.ogg'%(c+1)),.5*p))),.14,.2),.75)
    yaz(n('Oturdu'),oda(kat(1.6,(0,.9,lp(oku(OG('metal_slam_01.ogg'),.46*p),900)),(.004,1.,alt(.5,46,30)),(.03,.6,lp(oku(OG('metal_sheet_0%d.ogg'%(6,2,4)[c]),.36*p),1500)),(.30,.25,lp(oku(OG('metal_spring_0%d.ogg'%(1+c%2)),.4*p,0,.8),2200))),.22,.3),.85)
    yaz(n('Tik'),kat(.12,(0,.6,oku(ME('light',c),1.4*p,0,.05)),(0.,.1,alt(.06,170,130))),.34)
# marş: yakıt, ateşleyicinin tıkırtısı, türbinin yükselen çığlığı
M=9.;k=int(M*SR);u=np.arange(k)/SR;f=np.interp(u,[0,1.2,6.5,9],[180,420,2300,3050]);x=np.sin(2*np.pi*np.cumsum(f)/SR)*.4+.2*np.sin(2*np.pi*np.cumsum(f*2.01)/SR);g_=bp(r.standard_normal(k),700,5200);x=x*np.interp(u,[0,1,7,9],[0,.5,1,.8])+g_/g_.std()*.25*np.interp(u,[0,1.5,4,9],[0,.2,1,.9])
for i in range(26): j=int((.9+i*.115)*SR);c_=oku(ME('light',i%5),2.0,0,.03);x[j:j+len(c_)]+=c_*.5
yaz('Mars',x*np.interp(u,[0,7.8,9],[1,1,0]),.55)
