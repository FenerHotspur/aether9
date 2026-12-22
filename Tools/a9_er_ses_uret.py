import numpy as np, soundfile as sf, os
from scipy.signal import butter,sosfilt
SR=48000;rng=np.random.default_rng(69);O='/mnt/user-data/outputs/a9/er/ses/'
def n(s): return rng.standard_normal(int(SR*s))
def f(x,a,b=None,o=2):
    if b is None: return sosfilt(butter(o,a,'low',fs=SR,output='sos'),x)
    return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
def t(s): return np.arange(int(SR*s))/SR
def nr(x): return x/np.abs(x).max()
def loop(g,s,c=1.0):   # bas-son capraz gecis
    x=g(s+c);k=int(SR*c);w=np.linspace(0,1,k);y=x[:-k].copy();y[:k]=y[:k]*np.sqrt(w)+x[-k:]*np.sqrt(1-w);return y
def yaz(a,x,p=.8): sf.write(O+'SW_ER_%s.wav'%a,nr(x)*p,SR,subtype='PCM_16');print(a,round(len(x)/SR,1))
yaz('Plazma',loop(lambda s:nr(f(n(s+1),28,140))[SR:]*1.0+.35*nr(f(n(s+1),140,900))[SR:]*(1+.5*np.sin(2*np.pi*1.7*t(s)+np.sin(2*np.pi*.31*t(s))))+.10*nr(f(n(s+1),1500,5000))[SR:],8))
yaz('Ruzgar',loop(lambda s:nr(f(n(s+1),180,900))[SR:]*(1+.45*np.sin(2*np.pi*.23*t(s)))+.3*nr(f(n(s+1),900,2600))[SR:],9),.6)
yaz('Okyanus',loop(lambda s:nr(f(n(s+1),90,700))[SR:]*(.6+.4*np.sin(2*np.pi*t(s)/4.5))+.35*nr(f(n(s+1),900,5000))[SR:]*(.45+.45*np.sin(2*np.pi*t(s)/4.5-.9))**2,9),.6)
def heli(s):
    T=t(s);b=17.1;p=(T*b)%1;v=np.exp(-p*7)*np.sin(2*np.pi*62*p/b*1.3+.4);return nr(f(v,420))+.28*nr(f(n(s+1),250,1800))[SR:]*(.4+.6*np.exp(-p*4))+.10*np.sin(2*np.pi*820*T)*.4
yaz('Helikopter',loop(heli,6,.5848))
T=t(1.4);yaz('Pyro',np.exp(-T*30)*nr(n(1.4))+.9*np.exp(-T*6)*np.sin(2*np.pi*(48+30*np.exp(-T*14))*T)+.25*np.exp(-T*5)*nr(f(n(1.4),300,1800)))
T=t(2.2);yaz('Parasut',np.minimum(T/.05,1)*np.exp(-T*2.2)*nr(f(n(2.2),120,1600))+1.1*np.where(T>.35,np.exp(-(T-.35)*14),0)*np.sin(2*np.pi*70*T)+.5*np.where(T>.35,np.exp(-(T-.35)*22),0)*nr(n(2.2)))
T=t(5);yaz('Suya_Inis',np.exp(-T*5)*np.sin(2*np.pi*(38+40*np.exp(-T*9))*T)*1.2+np.minimum(T/.04,1)*np.exp(-T*1.1)*nr(f(n(5),200,3800))+.4*np.minimum(T/.8,1)*np.exp(-T*.8)*nr(f(n(5),1500,7000)))
T=t(4);yaz('Sisirme',np.minimum(T/.05,1)*np.where(T<3,1,np.exp(-(T-3)*6))*(nr(f(n(4),1800,7000))*.8+.3*nr(f(n(4),300,900))))
T=t(1.2);yaz('RCS',np.minimum(T/.01,1)*np.where(T<.35,1,np.exp(-(T-.35)*12))*nr(f(n(1.2),60,900)),.7)
