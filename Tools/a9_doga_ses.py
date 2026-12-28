# Doğanın gerçek kayıtları -> Kaynak_Varliklar/Florida/Doga/ses/SW_DG_*.wav ve ana tema SW_MZ_AnaTema.ogg.   python3 Tools/a9_doga_ses.py <mp3 klasörü> <ana tema wav>
# Kayıtlar: ABD Ulusal Parklar Servisi (NPS Natural Sounds), kamu malı; sahibi indirdi (28 Aralık 2026 16:02). Ana tema: Google Lyria ile yapay zekâ üretimi, sahibinin.
import sys,os,glob,subprocess,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,sosfiltfilt
G,TEMA=sys.argv[1:3];K=os.path.dirname(os.path.abspath(__file__))+'/../Kaynak_Varliklar/Florida/Doga/ses/';os.makedirs(K,exist_ok=True);SR=48000
def al(ad):
    f=glob.glob(G+'/*'+ad+'*.mp3')[0];return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True,check=True).stdout,'<f4').astype(float)
yuk=lambda x,f:sosfiltfilt(butter(3,f,'high',fs=SR,output='sos'),x)
def gurultu(x,a,b):      # kayıttaki dip gürültüsü: sessiz yerin tayfı çıkarılır, en çok 12 dB; ses boğulmaz
    n=2048;h=n//4;w=np.hanning(n);X=np.pad(x,n);q=np.abs(np.array([np.fft.rfft(X[i:i+n]*w) for i in range(n+int(a*SR),n+int(b*SR)-n,h)])).mean(0)*1.6;o=np.zeros(len(X));s=np.zeros(len(X));g0=np.ones(n//2+1)
    for i in range(0,len(X)-n,h):
        F=np.fft.rfft(X[i:i+n]*w);g=np.clip(1-(q/(np.abs(F)+1e-9))**1.4,.25,1);g0=np.maximum(g,g0*.72);o[i:i+n]+=np.fft.irfft(F*g0)*w;s[i:i+n]+=w*w
    return (o/np.maximum(s,1e-3))[n:n+len(x)]
def yaz(ad,x,ic=.004,dis=.05,tepe=.5):
    x=np.array(x);a,b=int(ic*SR),int(dis*SR);x[:a]*=np.linspace(0,1,a);x[-b:]*=np.linspace(1,0,b)**2;x*=tepe/np.abs(x).max();wavfile.write(K+'SW_DG_%s.wav'%ad,SR,(x*32767).astype('<i2'));print(ad,round(len(x)/SR,2))
s=lambda x,a,b:x[int(a*SR):int(b*SR)]
c=yuk(al('Cricket'),2600);c=s(c,5,26);u=int(1.5*SR);w=np.linspace(0,1,u);d=c[:-u].copy();d[:u]=d[:u]*np.sqrt(w)+c[-u:]*np.sqrt(1-w);d*=.4/np.abs(d).max();wavfile.write(K+'SW_DG_Circir.wav',SR,(d*32767).astype('<i2'))
f=yuk(al('GreenTreeFrog'),350)
for i,(a,b) in enumerate(((.02,2.42),(2.55,5.08),(5.2,7.58),(7.68,9.88))): yaz('AgacKurbaga_%d'%(i+1),s(f,a,b),.01,.12)
p=gurultu(yuk(al('PigFrog'),90),1.3,2.0)
for i,(a,b) in enumerate(((.66,.99),(.96,1.32),(.66,1.40))): yaz('DomuzKurbaga_%d'%(i+1),s(p,a,b),.012,.12)
t=yuk(al('Alligator'),28)
for i,(a,b) in enumerate(((0.,5.4),(6.9,13.2),(14.4,21.2))): yaz('Timsah_%d'%(i+1),s(t,a,b),.25,.9,.7)
k=gurultu(yuk(al('Osprey'),2400),3.42,3.56) if 0 else yuk(al('Osprey'),2900)
yaz('Kartal_1',s(k,.06,3.45),.03,.2);yaz('Kartal_2',s(k,.06,1.36),.03,.15);yaz('Kartal_3',s(k,1.45,3.45),.03,.2)
g=yuk(al('Thunder'),24);yaz('Gok_1',s(g,2.6,34),.2,9.,.7);yaz('Gok_2',s(g,11.6,40),.6,10.,.6)
subprocess.run(['ffmpeg','-y','-v','error','-i',TEMA,'-ar','48000','-c:a','libvorbis','-q:a','7',K+'SW_MZ_AnaTema.ogg'],check=True)
