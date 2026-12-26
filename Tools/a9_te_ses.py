# Daktilonun (ayaklı teleprinter) sesleri: harf vuruşu 5 çeşit, ara çubuğu, şaryo dönüşü, zil, kâğıt koparma, motor (sentez).  python3 Tools/a9_te_ses.py
import os,sys,numpy as np
B=os.path.dirname(os.path.abspath(__file__));sys.argv=['x',os.path.join(B,'..','Kaynak_Varliklar','08_Ses','Expedition')]
exec(open(os.path.join(B,'a9_ex_ses.py'),encoding='utf-8').read().split("t = z(14)")[0]);r=np.random.default_rng(1969)
def vur(t,t0,P,s,g=1.,gr=.7): u=np.maximum(t-t0,0);return g*(t>=t0)*(sum(a*np.sin(2*np.pi*f*u+f)*np.exp(-u/d) for f,d,a in P)+r.standard_normal(len(t))*np.exp(-u/s)*gr)
for i in range(5):                                                                    # tuş dibe iner (8 ms), kol kalkar, harf lastik merdaneye vurur (38 ms), kol yatağına düşer (75 ms)
    k=1+.05*r.uniform(-1,1);t=z(.34);x=vur(t,.004,((410*k,.010,.35),(1730*k,.004,.3)),.0016,.45)+vur(t,.038+.003*r.uniform(-1,1),((96*k,.030,.9),(212*k,.022,.8),(655*k,.012,.55),(2140*k,.007,.5),(3920*k,.004,.45),(6100*k,.002,.3)),.0028,1.)+vur(t,.078+.004*r.uniform(-1,1),((520*k,.012,.35),(1480*k,.007,.3)),.0015,.32)
    x+=f_(r.standard_normal(len(t)),'band',[900,5200])*.05*np.exp(-np.maximum(t-.04,0)/.05)*(t>.038);yaz('SW_TE_Vur_%d'%i,np.tanh(x*1.1),-5)
t=z(.26);yaz('SW_TE_Bosluk',vur(t,.004,((180,.020,.8),(390,.014,.5),(1250,.005,.3)),.002,.7)+vur(t,.045,((310,.016,.5),(980,.008,.35)),.0016,.4),-9)
t=z(.95);x=np.zeros_like(t)
for k in range(34): x+=vur(t,.03+.40*(k/34)**.92,((1350+r.uniform(-90,90),.004,.4),(2700,.0025,.35)),.0008,.20)      # cırcır
x+=f_(r.standard_normal(len(t)),'band',[260,1900])*.11*np.clip(t/.08,0,1)*np.clip((.45-t)/.05,0,1)+vur(t,.445,((74,.060,1.),(168,.040,.8),(470,.022,.5),(1320,.010,.35)),.005,1.05)
for k in(.52,.565,.61): x+=vur(t,k,((860,.007,.5),(2050,.004,.35)),.0012,.30)                                          # kâğıt bir satır yürür
yaz('SW_TE_Satir',np.tanh(x),-5)
t=z(1.5);yaz('SW_TE_Zil',vur(t,.004,((2093,.50,.8),(4210,.26,.4),(5870,.13,.22),(8120,.05,.15)),.0008,.8,.2),-12)
t=z(.85);zr=np.clip(t/.05,0,1)*np.clip((.62-t)/.06,0,1);x=f_(r.standard_normal(len(t)),'band',[1100,8800])*zr*(.45+.55*(r.random(len(t))>.965).astype(float).cumsum()%2)*(.6+.6*t/.6)
for k in np.linspace(.04,.60,46): x+=vur(t,k,((2400+r.uniform(-500,700),.003,.5),),.0012,.55)
yaz('SW_TE_Yirt',np.tanh(x*1.2),-7)
n=int(4*SR);t=np.arange(n)/SR;F=np.fft.rfftfreq(n,1/SR);sp=np.fft.rfft(r.standard_normal(n));sp*=np.exp(-(np.log(np.maximum(F,1)/420.)/1.1)**2);g=np.fft.irfft(sp,n);g/=np.std(g)
x=.34*np.sin(2*np.pi*60*t)+.42*np.sin(2*np.pi*120*t+.6)+.16*np.sin(2*np.pi*240*t+1.1)+.10*np.sin(2*np.pi*360*t)+g*.11*(1+.25*np.sin(2*np.pi*30*t))+.05*np.sin(2*np.pi*1740*t)*(1+.4*np.sin(2*np.pi*29*t));yaz('SW_TE_Motor',x*.5,-14)
