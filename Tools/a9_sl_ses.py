# SILO-4'ün sesi: damlayan su, büyük beton kubbenin yankısı, lamba balastı ve havalandırma uğultusu (sentez).  python3 Tools/a9_sl_ses.py
import os,sys,numpy as np
B=os.path.dirname(os.path.abspath(__file__));sys.argv=['x',os.path.join(B,'..','Kaynak_Varliklar','08_Ses','Expedition')]
exec(open(os.path.join(B,'a9_ex_ses.py'),encoding='utf-8').read().split("t = z(14)")[0]);r=np.random.default_rng(44)
t=z(34);x=np.zeros_like(t)
for k in np.sort(np.concatenate([np.arange(1.2,29,3.7)+r.normal(0,.12,8),r.uniform(.5,29,9)])):
    f=r.uniform(900,2100);i=int(k*SR);u=np.arange(int(.12*SR))/SR;y=np.sin(2*np.pi*np.cumsum(f*(1+.5*np.clip(u/.05,0,1)))/SR)*np.exp(-u/.016)*np.minimum(u/.0008,1)*r.uniform(.3,1);x[i:i+len(y)]+=y
u=np.arange(int(5*SR))/SR;ir=sum(f_(r.standard_normal(len(u)),'band',b)*10**(-3*u/T)*a for b,T,a in(([90,400],6.5,.8),([400,1600],4.6,1.),([1600,5000],2.2,.6)));ir*=np.minimum(u/.02,1);ir/=np.sqrt((ir**2).sum());N=2**22;y=np.fft.irfft(np.fft.rfft(x,N)*np.fft.rfft(ir,N),N)[:len(x)]   # 27 000 m3 beton hacim: yankı 5-6 s
h=sum(a*np.sin(2*np.pi*f*t+f) for f,a in((120,.5),(240,.3),(360,.12)))*.018+f_(r.standard_normal(len(t)),'band',[45,240])*.05
yaz('SW_SL_Kubbe',dongu(x/np.abs(x).max()*.5+.8*y/np.abs(y).max()+h,5*SR),-10)
t=z(4.5);x=sum(np.sin(2*np.pi*f*t*(1+.002*np.sin(9*t)))*np.exp(-t/d)*a for f,d,a in((61,1.1,1.),(143,.7,.6),(287,.5,.35),(611,.25,.2)))*np.minimum(t/.004,1)+f_(r.standard_normal(len(t)),'band',[120,2600])*np.exp(-t/.06)*1.2+f_(r.standard_normal(len(t)),'band',[300,1800])*np.exp(-((t-.9)/.5)**2)*.10
N=2**19;y=np.fft.irfft(np.fft.rfft(x,N)*np.fft.rfft(ir[:4*SR],N),N)[:len(x)];yaz('SW_SL_Kapi',(x/np.abs(x).max()+.7*y/np.abs(y).max())*np.clip((4.5-t)/.8,0,1),-5)

def kub_(x,g,db,ad,T):                                                   # kuru ses + kubbenin yankısı
    y=np.fft.irfft(np.fft.rfft(x,N)*np.fft.rfft(ir[:int(4.5*SR)],N),N)[:len(x)];t=np.arange(len(x))/SR;yaz(ad,(x/np.abs(x).max()+g*y/np.abs(y).max())*np.clip((T-t)/.9,0,1),db)
def vur(t,t0,P,s,g=1.): u=np.maximum(t-t0,0);return g*(t>=t0)*(sum(a*np.sin(2*np.pi*f*u+f)*np.exp(-u/d) for f,d,a in P)+r.standard_normal(len(t))*np.exp(-u/s)*.8)
t=z(5.);kub_(vur(t,.02,((410,.03,.5),(930,.02,.4)),.006,.35)+vur(t,.30,((96,.10,1.),(233,.07,.7),(690,.04,.4)),.018)+f_(r.standard_normal(len(t)),'band',[1800,7000])*np.exp(-np.maximum(t-.30,0)/.05)*(t>=.30)*.5,.55,-4,'SW_SL_Kol',5.)
for i,(f0,b) in enumerate(((58,1.),(51,1.12))):                            # kontaktör kapanır, balast uğuldar
    t=z(5.5);h=sum(np.sin(2*np.pi*f*t)*a for f,a in((120,1.),(240,.5),(360,.35),(600,.2)))*.10*np.clip((t-.05)/.3,0,1)*np.exp(-np.maximum(t-.6,0)/1.4);kub_(vur(t,.01,((f0,.42,1.),(f0*2.7,.22,.6),(f0*6.1*b,.10,.35),(f0*13*b,.05,.2)),.022)+h,.9,-3,'SW_SL_Lamba_%d'%(i+1),5.5)
t=z(6.5);fr=np.cumsum(190+55*np.sin(2*np.pi*.21*t)+14*np.sin(2*np.pi*1.3*t))/SR;tk=np.clip(f_(r.standard_normal(len(t)),'band',[3,22])*9,0,1);kub_(sum(np.sin(2*np.pi*k*fr+k)*a for k,a in((1,1.),(2.76,.5),(5.4,.28)))*tk*np.sin(np.pi*np.clip(t/3.2,0,1))**2,1.3,-12,'SW_SL_Gicirti',6.5)   # çelik gevşer: uzakta gıcırtı
# tepe kapağı: motor, zincir dişlisi, 60 tonluk yarımın raydaki gürültüsü (döngü) ve tampona oturuşu
t=z(10.);n_=len(t);rb=f_(r.standard_normal(n_),'band',[28,120])*1.1+f_(r.standard_normal(n_),'band',[120,420])*.45;mt=sum(np.sin(2*np.pi*f*t+f)*a for f,a in((49.,.5),(98.,.35),(147.,.22),(294.,.10)))*(1+.10*np.sin(2*np.pi*.7*t));zn=np.zeros(n_)
for k in np.arange(0,10,.31): i=int((k+r.normal(0,.008))*SR)%n_;u=np.arange(int(.09*SR))/SR;y=(np.sin(2*np.pi*r.uniform(380,460)*u)+.6*np.sin(2*np.pi*r.uniform(1150,1400)*u))*np.exp(-u/.014)*r.uniform(.5,1);zn[(i+np.arange(len(y)))%n_]+=y
gc=np.sin(2*np.pi*np.cumsum(310+60*np.sin(2*np.pi*.3*t)+9*np.sin(2*np.pi*3.7*t))/SR)*np.clip(np.sin(2*np.pi*.2*t+1),0,1)**6*.35;x=rb*.55+mt*.35+zn*.45+gc;N3=2**21;y=np.fft.irfft(np.fft.rfft(x,N3)*np.fft.rfft(ir[:4*SR],N3),N3)[:n_];yaz('SW_SL_Kapak',dongu(x/np.abs(x).max()+.8*y/np.abs(y).max(),2*SR),-6)
t=z(6.);kub_(vur(t,.02,((38,.35,1.),(71,.25,.8),(166,.12,.5),(420,.05,.3)),.03)+vur(t,.55,((52,.2,.35),(210,.07,.2)),.02),1.1,-2,'SW_SL_KapakSon',6.)
