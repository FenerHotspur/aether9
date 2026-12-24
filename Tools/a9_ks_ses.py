# Kalkışın bedene değen sesleri (tamamı sentez, kayıt yok). python3 Tools/a9_ks_ses.py
import os,sys,numpy as np
B=os.path.dirname(os.path.abspath(__file__));sys.argv=['x',os.path.join(B,'..','Kaynak_Varliklar','08_Ses','Expedition')]
exec(open(os.path.join(B,'a9_ex_ses.py'),encoding='utf-8').read().split("t = z(14)")[0]);r=np.random.default_rng(2412)
def vur(t,k,F,s,a): q=np.maximum(t-k,0);return (t>=k)*a*sum(np.sin(2*np.pi*f*q+f)*np.exp(-q/(s*(300/f)**.5)) for f in F)/len(F)
# takırtı: kemer tokaları, defter klipsleri, dolap kapakları; her vuruş başka bir küçük nesne
t=z(11);x=np.zeros_like(t);TAK=[(1900,3100,4700),(820,1330,2270),(2600,3900,6100),(430,760,1210),(3300,5200)]
for k in np.sort(r.uniform(0,10.6,260)): x+=vur(t,k,TAK[r.integers(5)],r.uniform(.006,.022),r.uniform(.15,1.)**2)
yaz('SW_EX_Takirti',dongu(x+.05*f_(r.standard_normal(len(t)),'band',[1200,5200]),2*SR),-5)
# hava dövmesi: ses hızı civarında gövdeye düzensiz çarpan akış
t=z(15);n=r.standard_normal(len(t));g=np.clip(f_(r.standard_normal(len(t)),'band',[1.2,7])*38,-1,3);g=(1+np.maximum(g,-.8))
x=f_(n,'band',[26,120])*3.4*g+f_(n,'band',[120,700])*1.1*g**1.5+.35*f_(n,'band',[700,3800])*g**2
for k in np.sort(r.uniform(0,14.5,34)): x+=vur(t,k,(41,63,97),.12,r.uniform(.4,1.6))
yaz('SW_EX_Hava',dongu(np.tanh(x*.6),3*SR),-2)
# soğuk buhar: yerdeki boşaltma vanaları
t=z(12);n=r.standard_normal(len(t));g=1+.35*np.sin(2*np.pi*t/4.1)*np.sin(2*np.pi*t/2.3+1);yaz('SW_EX_Buhar',dongu((f_(n,'band',[900,5200])+.7*f_(n,'band',[240,900]))*g,3*SR),-10)
# soğuyan metal: depo cidarının inlemesi
for i,(a,b,s) in enumerate(((92,71,2.6),(138,121,1.9),(63,84,3.1))):
    t=z(s);f=a+(b-a)*t/s+4*np.sin(2*np.pi*1.7*t);p=2*np.pi*np.cumsum(f)/SR;surt=.5+.5*np.sign(np.sin(p*.5+3*np.sin(2*np.pi*.9*t)));e=np.sin(np.pi*t/s)**1.4
    x=sum(np.sin(p*h+h)*.8**h for h in(1,2.76,5.4,8.9))*(.55+.45*surt)*e+.5*vur(t,s*.7,(210,388,640,1130),.09,1.);yaz('SW_EX_Metal_%d'%(i+1),f_(x,'low',2600),-6)
# kapsülün içinden itki dalgası (yaylanma): 5,3 Hz vurgu, dikişsiz (16 vurgu)
k=5.3;t=z(16/k*2);x=sum(np.sin(2*np.pi*q*t)*a for q,a in((26.5,1.),(42.4,.6),(63.6,.35)))*np.maximum(np.sin(2*np.pi*k*t),0)**1.6;yaz('SW_EX_Yaylanma',x,-3)
# rampada yürüyüş: ızgara üstünde adım, asansör motoru, kafes kapısı
for i in range(4):
    t=z(.55);x=f_(r.standard_normal(len(t)),'band',[90,420])*np.exp(-t/.035)*1.2+vur(t,.004,(187+23*i,421+31*i,963,1740+90*i),.05,1.1)+vur(t,.055,(243,618+40*i,1320),.035,.45);yaz('SW_EX_Izgara_%d'%(i+1),x,-8)
t=z(9);n=r.standard_normal(len(t));x=sum(a*np.sin(2*np.pi*q*t+q)*(1+.12*np.sin(2*np.pi*(k+2)*t)) for k,(q,a) in enumerate(((48,1.),(96,.6),(192,.22),(287,.16),(574,.07))))+.8*f_(n,'band',[60,380])
for k in np.arange(.2,9,1.115): x+=vur(t,k,(310,760,1480),.05,.9)                       # ray ekleri
yaz('SW_EX_Asansor',dongu(x,2*SR),-7)
t=z(1.5);yaz('SW_EX_Kafes',vur(t,.0,(143,322,617,1240,2210),.16,1.)+vur(t,.13,(181,402,888,1660),.12,.7)+vur(t,.34,(97,212,530),.2,.8)+.3*f_(r.standard_normal(len(t)),'band',[500,3000])*np.exp(-t/.07),-4)
# yağmur: çelik güverteye vuran damlalar (yakın tek tek, uzakta uğultu)
t=z(13);n=r.standard_normal(len(t));x=.55*f_(n,'band',[1800,9000])+.35*f_(n,'band',[300,1800]);im=np.zeros_like(t);k=r.integers(0,len(t)-4000,2600);im[k]=r.pareto(2.4,2600)*.5+.1
for F,s,g in((1450,.006,1.),(2600,.004,.8),(640,.014,.7)): kk=np.arange(3500)/SR;x+=g*np.convolve(np.roll(im,int(F)),np.sin(2*np.pi*F*kk)*np.exp(-kk/s),'same')
x/=np.sqrt((x*x).mean());yaz('SW_EX_Yagmur',dongu(np.tanh(x*.45),3*SR),-6)
# yıldırım: gövdeye çarpma, ardından uzayan gürleme
t=z(4.5);n=r.standard_normal(len(t));cat=np.exp(-t/.016)*3+.9*np.exp(-np.maximum(t-.05,0)/.05)*(t>.05)+.6*np.exp(-np.maximum(t-.13,0)/.09)*(t>.13);x=f_(n,'band',[400,9000])*cat+f_(n,'band',[28,240])*4*np.exp(-t/1.1)*(1+.7*f_(r.standard_normal(len(t)),'low',5)*9)+.4*vur(t,.02,(118,233,411,760),.3,1.);yaz('SW_EX_Yildirim',np.tanh(x*.9),-1)
