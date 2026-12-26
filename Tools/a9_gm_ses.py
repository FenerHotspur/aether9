# Görev kontrol merkezinin sesleri: oda (menfez, güç kaynağı uğultusu, uzak teleprinter) ve altı istasyonun iki bildirimi (Kokoro, 1969 yer hattı). Yapay seslerdir, gerçek kimsenin sesi değildir.   python3 Tools/a9_gm_ses.py
import os
B=os.path.dirname(os.path.abspath(__file__));_s=open(os.path.join(B,'a9_el_ses.py'),encoding='utf-8').read();exec(_s[:_s.index("L=20;t=z(L+2)")]);r=np.random.default_rng(33)
h=lambda s,o,f:sosfilt(butter(4,f,o,fs=SR,output='sos'),s);L=24;t=z(L+2);n=len(t)
x=h(r.standard_normal(n),'bandpass',[70,520])*.34+h(r.standard_normal(n),'bandpass',[900,3600])*.020
for f,g in((120,.034),(240,.016),(60,.02),(480,.005)): x+=g*np.sin(2*np.pi*f*t+f)
u=3.
while u<L-2:                                                                 # uzakta teleprinter: saniyede on harf, satır satır
    for k in range(int(r.integers(14,46))):
        i=int((u+k*.1)*SR)
        if i+2000>=n: break
        w=np.arange(2000)/SR;x[i:i+2000]+=h(r.standard_normal(2000)*np.exp(-w/.004)*.06,'lowpass',1500)
    u+=k*.1+r.uniform(3,7)
m=int(2*SR);w=np.linspace(0,1,m)**.5;y=x[:n-m].copy();y[:m]=y[:m]*w+x[n-m:]*w[::-1];yaz('SW_GM_Oda',y,-18)
from kokoro_onnx import Kokoro
from scipy.signal import resample_poly
from math import gcd
K=Kokoro('/home/claude/tts/kokoro-v1.0.int8.onnx','/home/claude/tts/voices-v1.0.bin');g=K.get_voice_style
IS=[('am_michael',.97,"Cape Halcyon has acquisition. Good morning, little one.","Cape Halcyon, loss of signal. She went east. She always goes east."),('bm_george',.95,"Bermuda. We have her.","Bermuda. She has gone. Lovely pass."),('em_alex',.96,"Canary has acquisition. Signal is strong.","Canary, loss of signal. Over the desert now."),('bm_lewis',.98,"Carnarvon here. Got her, clear as a bell.","Carnarvon. Lost her. The kangaroos say thanks."),('am_fenrir',.94,"Hawaii has acquisition.","Hawaii, loss of signal. Nobody here was surfing."),('am_puck',.96,"Guaymas. Acquisition. All good.","Guaymas. Loss of signal. See you in ninety minutes.")]
for i,(se,hz,a,b) in enumerate(IS):
    for j,s in((1,a),(0,b)):
        v,sr=K.create(s,voice=g(se),speed=hz,lang='en-us' if se[0] in 'ae' else 'en-gb');q=gcd(SR,sr);v=resample_poly(np.asarray(v,float),SR//q,sr//q);v=h(v/abs(v).max(),'bandpass',[320,2900]);v=np.tanh(v*2.0/abs(v).max());p=h(r.standard_normal(int(.16*SR)),'bandpass',[700,2800])*.16
        v=np.concatenate([p*np.linspace(1,.4,len(p)),v,p[::-1]*.7]);v+=h(r.standard_normal(len(v)),'bandpass',[320,2900])*(.012+.012*(i in(3,4)));yaz('SW_GM_Ist_%d_%d'%(i,j),v,-7)
