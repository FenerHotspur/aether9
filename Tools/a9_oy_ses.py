# Orman yolu ve Ulumay Lagünü sesleri (sentez): çam uğultusu, palmiye hışırtısı, böcekler, sığ su, beş kuş.  python3 Tools/a9_oy_ses.py
# Kuşlar Florida'nın kıyı ormanından: kardinal, tovi, çalıkuşu, balık kartalı, ağaçkakan. Ses şekilleri yayımlanmış perde ve süre tariflerinden kuruldu, kayıt değildir.
import os,sys,numpy as np
B=os.path.dirname(os.path.abspath(__file__));sys.argv=['x',os.path.join(B,'..','Kaynak_Varliklar','08_Ses','Expedition')]
exec(open(os.path.join(B,'a9_ex_ses.py'),encoding='utf-8').read().split("t = z(14)")[0]);r=np.random.default_rng(71)
g=lambda t:r.standard_normal(len(t));yavas=lambda t,f:(lambda y:(y-y.min())/(y.max()-y.min()))(f_(g(t),'band',[f*.3,f]))
t=z(32);x=f_(g(t),'band',[180,900])*.8*(.35+.65*yavas(t,.25))+f_(g(t),'band',[900,3200])*.45*(.2+.8*yavas(t,.35))**1.5+f_(g(t),'band',[60,180])*.25
yaz('SW_OY_Cam',dongu(x,4*SR),-14)                                        # iğne yaprak ıslığı: alçak, sürekli
t=z(28);z_=yavas(t,.5)**2;x=np.zeros_like(t)
for k in r.uniform(.1,27.6,2600):
    i=int(k*SR)
    if r.random()<z_[i]*1.6: n=int(r.uniform(.003,.016)*SR);w=r.standard_normal(n)*np.hanning(n)*r.uniform(.2,1);x[i:i+n]+=w[:len(x)-i]
x=f_(x,'band',[1400,7500])+f_(g(t),'band',[1200,5000])*.05*z_;yaz('SW_OY_Palm',dongu(x,4*SR),-15)    # sert yapraklar birbirine çarpar
t=z(30);x=np.zeros_like(t)
for f,p,a in((4300,2.1,1.),(4720,2.9,.7),(3900,3.7,.5)):
    ph=(t+r.uniform(0,3))%p;zil=np.sin(2*np.pi*f*t)*(np.sin(2*np.pi*38*t)>0)*np.clip(np.sin(np.pi*np.clip(ph/(p*.45),0,1)),0,1);x+=a*zil*(.3+.7*yavas(t,.15))
x+=f_(g(t),'band',[5200,7600])*.9*yavas(t,.10)**2;yaz('SW_OY_Bocek',dongu(f_(x,'low',9000),4*SR),-20)
t=z(26);x=np.zeros_like(t)
for k in np.arange(.4,24,1.9): k=k+r.normal(0,.25);d=r.uniform(.5,1.);u=np.clip((t-k)/d,0,None);x+=f_(g(t),'band',[250,1500])*np.where(t>k,u*np.exp(1-u*1.6),0)*r.uniform(.4,1)
for k in r.uniform(0,25,90): i=int(k*SR);u=np.arange(int(.05*SR))/SR;y=np.sin(2*np.pi*r.uniform(500,1500)*(u+3*u*u))*np.exp(-u/.012)*r.uniform(.05,.3);x[i:i+len(y)]+=y[:len(x)-i]
yaz('SW_OY_Gol',dongu(x+f_(g(t),'band',[100,500])*.08,4*SR),-16)
def nota(x,t0,d,f0,f1,a=1.,e=1.,h=.12):
    i=int(t0*SR);u=np.arange(int(d*SR))/SR;f=f0+(f1-f0)*(u/d)**e;p=2*np.pi*np.cumsum(f)/SR;y=(np.sin(p)+h*np.sin(2*p)+h*.4*np.sin(3*p))*np.sin(np.pi*np.clip(u/d,0,1))**.7*a;x[i:i+len(y)]+=y[:len(x)-i]
def kus(ad,T,cal,db):                                                     # ağaçların arasında yankı: kısa, dağınık
    t=z(T);x=np.zeros_like(t);cal(x);y=x.copy()
    for s in range(26): k=int(r.uniform(.02,.75)*SR);y[k:]+=x[:-k]*r.choice([-1,1])*.20*np.exp(-k/SR/.28)
    yaz(ad,f_(y,'low',8500)*np.clip((T-t)/.25,0,1),db)
kus('SW_OY_Kus_1',3.4,lambda x:[nota(x,.05+i*.36,.30,4200,2100,1,.55) for i in range(4)]+[nota(x,1.55+i*.19,.13,2300,3300,.8) for i in range(6)],-14)      # kardinal
kus('SW_OY_Kus_2',2.2,lambda x:[nota(x,.05,.18,3700,3400),nota(x,.32,.16,2500,2350)]+[nota(x,.55+i*.043,.034,4300,3500,.7) for i in range(18)],-15)          # tovi: "drink-your-teee"
kus('SW_OY_Kus_3',2.6,lambda x:[nota(x,.05+k*.55+i*.11,.09,f,f*.72,.9) for k in range(4) for i,f in enumerate((3000,4100,3500))],-14)                       # Carolina çalıkuşu
kus('SW_OY_Kus_4',3.2,lambda x:[nota(x,.05+i*.30*(1+.05*i),.16,3300-90*i,2500-90*i,.6+.4*np.sin(i/8*np.pi),1.,.25) for i in range(8)],-17)                  # balık kartalı
kus('SW_OY_Kus_5',2.2,lambda x:[x.__setitem__(slice(int(k*SR),int(k*SR)+900),x[int(k*SR):int(k*SR)+900]+(np.sin(2*np.pi*720*np.arange(900)/SR)+.6*np.sin(2*np.pi*1450*np.arange(900)/SR))*np.exp(-np.arange(900)/130.)*a) for k,a in((.05+i*.058*(1-.007*i),1-.035*i) for i in range(19))],-13)    # ağaçkakan
