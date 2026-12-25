# Gölün sesleri (tamamı sentez, kayıt yok): kıyıya vuran küçük su, sazlıkta böcek ve kurbağa, balık sıçraması.  python3 Tools/a9_dv_gol_ses.py
import os,sys,numpy as np
B=os.path.dirname(os.path.abspath(__file__));sys.argv=['x',os.path.join(B,'..','Kaynak_Varliklar','08_Ses','Expedition')]
exec(open(os.path.join(B,'a9_ex_ses.py'),encoding='utf-8').read().split("t = z(14)")[0]);r=np.random.default_rng(1969)
def damla(x,k,f,a,s=.05,yuk=1.35):                                       # hava kabarcığı: Minnaert tınısı, yüzeye çıkarken tizleşir
    i=int(k*SR);u=np.arange(int(s*5*SR))/SR;y=np.sin(2*np.pi*np.cumsum(f*(1+(yuk-1)*np.clip(u/(s*3),0,1)))/SR)*np.exp(-u/s)*np.minimum(u/.0012,1)*a;j=max(0,min(len(y),len(x)-i));x[i:i+j]+=y[:j]
t=z(26);x=np.zeros_like(t)
for k in np.sort(r.uniform(.1,25,300)): damla(x,k,r.uniform(420,1500),r.uniform(.05,1)**2*.5,r.uniform(.010,.035),r.uniform(1.05,1.4))
for k in np.arange(.4,24.5,2.1)+r.uniform(-.4,.4,12):                      # kazıklara ve çamura vuran küçük dalga
    e=np.exp(-((t-k-.35)/.30)**2)*r.uniform(.4,1.);x+=f_(r.standard_normal(len(t)),'band',[260,1700])*e*.16
    for _ in range(9): damla(x,k+r.uniform(.1,.9),r.uniform(260,800),r.uniform(.2,.7),r.uniform(.02,.05))
yaz('SW_GL_Su',dongu(x,4*SR),-12)
t=z(26);x=np.zeros_like(t)
for f,h,a in((4350,41,.5),(5120,57,.34),(3780,33,.26)):                  # cırcır böcekleri: titreşen dar ton, yavaş yükselip alçalır
    x+=a*np.sin(2*np.pi*f*t+np.cumsum(f_(r.standard_normal(len(t)),'low',8))*.02)*np.clip(np.sin(2*np.pi*h*t),0,1)**1.5*(.45+.55*np.sin(2*np.pi*t/22*(1 if h<50 else 2)+h))
for k in np.sort(r.uniform(.3,23.5,15)):                                  # kurbağa: 2-4 vuruşlu kısa ses
    f=r.uniform(330,620);a=r.uniform(.15,.8)
    for j in range(int(r.integers(2,5))):
        i=int((k+j*.19)*SR);u=np.arange(int(.11*SR))/SR;y=sum(np.sin(2*np.pi*f*m*(1-.12*u/.11)*u)/m for m in(1,2,3,5))*np.clip(np.sin(2*np.pi*46*u),0,1)*np.sin(np.pi*u/.11)*a;q=max(0,min(len(y),len(x)-i));x[i:i+q]+=y[:q]
yaz('SW_GL_Sazlik',dongu(x,4*SR),-15)
for n,(bu,s) in enumerate(((1.,.9),(.62,.75))):                          # sıçrama: şlap, sonra çöken boşluğun kabarcıkları
    t=z(1.5);x=f_(r.standard_normal(len(t)),'band',[500,6200])*np.exp(-t/.055)*np.minimum(t/.002,1)*.9*bu+f_(r.standard_normal(len(t)),'band',[180,900])*np.exp(-((t-.07)/.06)**2)*.8
    for k in r.uniform(.05,.75,46): damla(x,k,r.uniform(380,2300),r.uniform(.05,.6)*np.exp(-k*2.2),r.uniform(.008,.03))
    yaz('SW_GL_Sicrama_%d'%(n+1),x*np.clip((1.5-t)/.3,0,1),-6)
