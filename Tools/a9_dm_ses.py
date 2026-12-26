# Tren sesleri: ray eki (gerçek metal ve ahşap kayıtları), iki zamanlı 12 silindir dizel (EMD 567 ateşleme düzeni, darbeden hesaplanır), teker uğultusu, fren, beş borulu hava kornası.  python3 Tools/a9_dm_ses.py
import os,numpy as np
kit_=open(os.path.dirname(os.path.abspath(__file__))+'/a9_te_ses2.py',encoding='utf-8').read();__file__=os.path.abspath(__file__);exec(kit_[:kit_.index("# sac gövdenin")]);r=np.random.default_rng(1033)
def yaz(ad,x,db,ucl=False): x=norm(x)*10**(db/20);x=x if ucl else zar(x,.0005,.03);sf.write(O+ad+'.wav',x.astype('f'),SR,subtype='PCM_16');print(ad,round(len(x)/SR,2),'sn')
def dongu(sn,egri,mod=0,d=.3):
    n=int(sn*SR);F=np.fft.rfftfreq(n,1/SR);x=np.fft.irfft(np.fft.rfft(r.standard_normal(n))*egri(np.maximum(F,1)),n);x/=np.std(x)
    if mod: m=np.fft.irfft(np.fft.rfft(r.standard_normal(n))*(F<mod),n);x*=1+d*np.clip(m/np.std(m),-2,2)
    return x
tepe=lambda F,f0,w:np.exp(-(np.log(F/f0)/w)**2)
for i in range(3):                                                              # bojinin iki tekeri: tak-tak (0 ve 0,14 sn), arkadan komşu boji
    y=np.zeros(int(.95*SR))
    for t,g in((.004,1.),(.142+.006*i,.85),(.47,.42),(.61,.36)):
        k=1+r.uniform(-.04,.04);ekle(y,suz(norm(al('impactMetal_heavy_00%d.ogg'%((i+int(t*10))%5),hiz=.62*k)),45,3200),t,.8*g);ekle(y,suz(norm(al('impactWood_heavy_00%d.ogg'%((i+1)%5),hiz=.55*k)),30,420),t,.9*g);ekle(y,suz(norm(al('impactMetal_medium_00%d.ogg'%(1,2,4)[i],hiz=.9*k)),900,6000),t,.18*g)
    yaz('SW_DM_Ek_%d'%i,np.tanh(norm(y)*1.5),-5)
# motor: 12 silindir iki zamanlı, 500 d/dk = 100 darbe/sn; her silindirin kendi payı ve gecikmesi var; 6 sn'de tam tur kapanır
n=6*SR;p=n/600.;pay=1+.16*r.standard_normal(12);kay=r.uniform(-.05,.05,12)*p;x=np.zeros(n);m=int(.05*SR);u=np.arange(m)/SR
dar=np.exp(-u/.0035)*np.sin(2*np.pi*88*u)+.45*np.exp(-u/.0016)*np.sin(2*np.pi*310*u);
for j in range(600): i0=int(j*p+kay[j%12]);b=dar*pay[j%12]*(1+.07*r.standard_normal())+r.standard_normal(m)*np.exp(-u/.004)*.10;x[(i0+np.arange(m))%n]+=b
F=np.fft.rfftfreq(n,1/SR);x=np.fft.irfft(np.fft.rfft(x)*(1/(1+(F/1500)**2)),n);x=norm(x)+.10*norm(dongu(6,lambda F:tepe(F,1250,.35)+.5*tepe(F,2600,.3)))+.05*np.sin(2*np.pi*1180*np.arange(n)/SR)*(1+.3*np.sin(2*np.pi*2*np.arange(n)/SR))      # Roots üfleyicinin ıslığı
yaz('SW_DM_Motor',np.tanh(x*1.6),-7,True)
yaz('SW_DM_Teker',dongu(6,lambda F:tepe(F,62,.7)+.55*tepe(F,240,.8)+.10*tepe(F,1500,.6),7,.22),-9,True)
y=dongu(5,lambda F:.25*tepe(F,700,.8),12);t=np.arange(len(y))/SR
for f,g in((1840,.5),(2760,.35),(3490,.25),(4610,.12)): f=round(f*5)/5;y+=g*3*np.sin(2*np.pi*f*t+1.6*np.sin(2*np.pi*3*t)+.8*np.sin(2*np.pi*7*t))*(1+.35*np.sin(2*np.pi*4*t+f))
yaz('SW_DM_Fren',y,-15,True)
t=np.arange(int(3.6*SR))/SR;y=np.zeros_like(t);acik=np.clip(t/.09,0,1)*np.clip((3.1-t)/.12,0,1)                          # iki uzun nefes: uzun, kısa ara, kısa
acik*=1-.96*(np.clip((t-1.65)/.05,0,1)*np.clip((1.98-t)/.05,0,1))
for f in(311.1,370.,415.3,493.9,622.3):                                          # K5LA türü beş boru
    ph=2*np.pi*np.cumsum(f*(1-.035*np.exp(-np.maximum(t,0)/.06)-.02*(1-np.clip((3.1-t)/.12,0,1))))/SR;y+=np.sum([a*np.sin(k*ph+k*f) for k,a in((1,.55),(2,1.),(3,.75),(4,.5),(5,.34),(6,.2),(7,.13),(8,.08))],0)
y=norm(y)*acik+.05*suz(r.standard_normal(len(t)),900,5000)*acik;e=y.copy()
for d,g in((.11,.22),(.23,.16),(.37,.12),(.55,.08)): i=int(d*SR);e[i:]+=g*suz(y,None,1800)[:-i]
yaz('SW_DM_Korna',np.tanh(norm(e)*1.3),-4)
