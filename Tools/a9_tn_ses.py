# Tünelin sesleri (tamamı sentez): betonda çizme adımı + 34 m'lik beton tünelin yankısı; floresan balastların 120 Hz uğultusu (60 Hz şebeke). python3 Tools/a9_tn_ses.py
import os,sys,numpy as np
B=os.path.dirname(os.path.abspath(__file__));sys.argv=['x',os.path.join(B,'..','Kaynak_Varliklar','08_Ses','Expedition')]
exec(open(os.path.join(B,'a9_ex_ses.py'),encoding='utf-8').read().split("t = z(14)")[0]);r=np.random.default_rng(909)
# yankı: hacim ~1700 m3, yüzey ~1000 m2, beton soğurması .03 + açık ağız 35 m2 -> Sabine T60 = .161 V/A = yaklaşık 4 s; kısa tutulur (tizler havada ve pürüzde ölür)
t=z(2.4);ir=sum(f_(r.standard_normal(len(t)),'band',b)*10**(-3*t/T)*a for b,T,a in(([90,400],3.6,1.),([400,1600],2.6,.8),([1600,5000],1.4,.45)));ir*=np.minimum(t/.012,1);ir/=np.sqrt((ir**2).sum())
for i in range(4):
    n=r.standard_normal(len(t));k=.075+.012*i;q=np.maximum(t-k,0)                    # topuk, sonra taban
    x=f_(n,'band',[70,260+30*i])*np.exp(-t/.030)*1.5+f_(n,'band',[900,3600])*np.exp(-t/.008)*.55+(t>=k)*(f_(n,'band',[120,520])*np.exp(-q/.028)*.7+f_(n,'band',[1500,5200])*np.exp(-q/.016)*.28)
    N=2**int(np.ceil(np.log2(2*len(t))));y=np.fft.irfft(np.fft.rfft(x,N)*np.fft.rfft(ir,N),N)[:len(t)];son=np.clip((t[-1]-t)/.5,0,1)
    yaz('SW_TN_Adim_%d'%(i+1),(x/np.abs(x).max()+.55*y/np.abs(y).max())*son,-8)
t=z(12);x=sum(a*np.sin(2*np.pi*f*t+f)*(1+.10*np.sin(2*np.pi*(j+1)*t/6)) for j,(f,a) in enumerate(((120,1.),(240,.55),(360,.22),(480,.16),(600,.07))))+.5*f_(r.standard_normal(len(t)),'band',[60,420]);yaz('SW_TN_Ugultu',dongu(x,2*SR),-14)
# sabah kuşları: dört uydurma ötüş (kayıt yok), çok hafif ot hışırtısı; dikişsiz 20 sn
t=z(24);x=np.zeros_like(t)
def not_(k,s,f0,f1,a,tr=0.,td=0.):
    i=int(k*SR);u=np.arange(int(s*SR))/SR;f=f0+(f1-f0)*u/s+td*np.sin(2*np.pi*tr*u);e=np.sin(np.pi*np.clip(u/s,0,1))**.7;y=np.sin(2*np.pi*np.cumsum(f)/SR)*e*a;j=min(len(y),len(x)-i);x[i:i+j]+=y[:j]
for k in np.sort(r.uniform(.2,22.6,26)):
    c=r.integers(4);a=r.uniform(.12,1.)**1.6
    if c==0: [not_(k+.13*j,.09,3900+120*j,4700-90*j,a) for j in range(int(r.integers(3,6)))]
    elif c==1: not_(k,.62,2500,2350,a*.8,28,260)
    elif c==2: not_(k,.16,2900,3500,a);not_(k+.21,.34,3300,2450,a)
    else: [not_(k+.075*j,.05,5200,4300,a*.6) for j in range(int(r.integers(5,11)))]
N=2**21;y=np.fft.irfft(np.fft.rfft(x,N)*np.fft.rfft(np.exp(-np.arange(int(.5*SR))/SR/.13)*r.standard_normal(int(.5*SR)),N),N)[:len(x)];y/=np.abs(y).max();h=f_(r.standard_normal(len(t)),'band',[900,5200])*(1+.5*np.sin(2*np.pi*t/7))*.05
yaz('SW_TN_Kus',dongu(x/np.abs(x).max()*.8+.22*y+h,4*SR),-9)
