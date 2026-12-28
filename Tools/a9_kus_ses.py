# Kalkan kuşun kanadı: gerçek kayıttan (Kenney "cardFan1", CC0: yelpaze gibi açılan kâğıt, tüy gibi hışırdar) -> Florida/Kuslar/ses/SW_KS_Kalkis_{Pelikan,Marti}_{1..3}.wav   python3 Tools/a9_kus_ses.py
import numpy as np,os
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,resample,resample_poly
K=os.path.dirname(os.path.abspath(__file__))+'/../Kaynak_Varliklar/';O=K+'Florida/Kuslar/ses/';os.makedirs(O,exist_ok=True);sr,x=wavfile.read(K+'08_Ses/Kayit_CC0/cardFan1.wav');x=x.astype(float);x=x.mean(1) if x.ndim>1 else x;x/=np.abs(x).max();r=np.random.default_rng(8)
def parca(hiz,n):      # kayıttan rastgele bir dilim, istenen hızda
    m=min(int(n*hiz),len(x)-1);b=r.integers(0,max(1,len(x)-m));return resample(x[b:b+m],n)
for ad,hz,hiz,al,ust,say in(('Pelikan',2.3,.34,70.,1500.,6),('Marti',4.2,.62,220.,3800.,8)):
    for v in range(3):
        T=say/hz+.5;y=np.zeros(int(T*sr));t0=.03
        for i in range(say):
            n=int(sr*.62/hz*(1+.1*r.uniform(-1,1)));e=np.sin(np.linspace(0,np.pi,n))**1.6;g=(1-.75*i/say)*(1+.2*r.uniform(-1,1));p=parca(hiz*(1+.12*r.uniform(-1,1)),n);p/=np.abs(p).max()+1e-9;a=int(t0*sr);y[a:a+n]+=(p*e*g)[:max(0,len(y)-a)];t0+=(1+.10*r.uniform(-1,1))/hz*(.8+.05*i)
        y=sosfilt(butter(2,[al,ust],'band',fs=sr,output='sos'),y);k=int(.05*sr);y[-k:]*=np.linspace(1,0,k);y=y/np.abs(y).max()*.6;y=y[max(0,np.nonzero(np.abs(y)>.01*np.abs(y).max())[0][0]-200):];y=resample_poly(y,160,147) if sr==44100 else y;y=y/np.abs(y).max()*.6;wavfile.write(O+'SW_KS_Kalkis_%s_%d.wav'%(ad,v+1),48000,(y*32767).astype('int16'))
