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
