# Üs hoparlörü: Kokoro (Apache 2.0) sesiyle altı anons -> Kaynak_Varliklar/08_Ses/Expedition/SW_DV_Anons_*.wav. Saatleri A9ExpeditionScene.cpp içinde, geri sayımla aynı saniyede çalar.  python3 Tools/a9_dv_anons.py
# Akustik: korna hoparlörün dar bandı, sonra 90 m ötedeki ikinci direkten 0,26 sn gecikmiş ses ve bina yankısı.
import numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
from scipy.signal import butter,sosfilt,resample_poly
k=Kokoro('/home/claude/tts/kokoro-v1.0.int8.onnx','/home/claude/tts/voices-v1.0.bin');K='/home/claude/aether9/Kaynak_Varliklar/08_Ses/Expedition/'
L=[('am_michael',"This is Halcyon launch control. T minus two hours, fifty nine minutes, and counting."),
('af_sarah',"Attention on the base. The road to the pad is open to the crew van only. All other vehicles, please stay clear."),
('am_michael',"T minus two hours, fifty five minutes, and counting. The weather is go."),
('af_sarah',"Day shift. Someone left the lights on in a blue station wagon, second row. Please see security at gate three."),
('am_michael',"T minus two hours, fifty minutes, and counting. All stations are ready."),
('af_sarah',"Flight crew. Your van is waiting at gate three.")]
rg=np.random.default_rng(2)
for i,(v,t) in enumerate(L):
    x,sr=k.create(t,voice=v,speed=.92,lang='en-us');x=resample_poly(np.asarray(x),2,1);SR=sr*2;ding=np.zeros(int(SR*1.1));tt=np.arange(len(ding))/SR
    for f,a in((659,.0),(523,.42)): ding+=np.where(tt>=a,np.sin(2*np.pi*f*(tt-a))*np.exp(-np.maximum(tt-a,0)*5),0)*.5
    x=np.r_[ding*.7*np.abs(x).max(),x,np.zeros(int(SR*1.6))];x=sosfilt(butter(4,[380,3300],'bandpass',fs=SR,output='sos'),x);x=np.tanh(x/np.abs(x).max()*2.2);y=x.copy()
    for d,g,lp in((.26,.42,2400),(.41,.22,1700),(.63,.12,1200),(.9,.07,900)): n=int(d*SR);y[n:]+=g*sosfilt(butter(1,lp,'low',fs=SR,output='sos'),x)[:-n]
    y+=rg.normal(0,.004,len(y));e=np.ones(len(y));e[-SR//4:]=np.linspace(1,0,SR//4);y*=e;sf.write(K+'SW_DV_Anons_%d.wav'%(i+1),y/np.abs(y).max()*.7,SR,subtype='PCM_16');print(i+1,round(len(y)/SR,1),SR)
