# Huey'nin telsiz sesleri (Kokoro, telsiz bandı) -> 08_Ses/Expedition/SW_HY_*.wav   python3 Tools/a9_hy_ses.py
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,resample_poly
from kokoro_onnx import Kokoro
SR=48000;r=np.random.default_rng(204);KO=Kokoro('/home/claude/tts/kokoro-v1.0.int8.onnx','/home/claude/tts/voices-v1.0.bin');g=KO.get_voice_style;KU=g('am_michael')*.55+g('am_eric')*.45
S={'Kule_0':(KU,"Two oh four, tower.|The range is closed out there.|Bring her home.")}
for ad,(v,m) in S.items():
    o=[]
    for j,p in enumerate(m.split('|')): a,sr=KO.create(p,voice=v,speed=1.04,lang='en-us');e=np.where(np.abs(a)>.008)[0];o+=[np.zeros(int(sr*.22))] if j else [];o.append(a[max(e[0]-200,0):e[-1]+900])
    x=resample_poly(np.concatenate(o).astype(float),SR,sr);x=np.concatenate([np.zeros(int(.08*SR)),x/np.abs(x).max(),np.zeros(int(.12*SR))]);h=lambda q,b:sosfilt(butter(4,b,'bandpass',fs=SR,output='sos'),q)
    x=np.tanh(h(x,[380,3200])*3.2);n=len(x);x=x/np.abs(x).max()+h(r.standard_normal(n),[500,4000])*.035;x[:260]+=r.standard_normal(260)*.4;x[-1400:]+=h(r.standard_normal(1400),[800,5000])*.5
    x*=10**(-17/20)/np.sqrt((x**2).mean());x=np.tanh(x);wavfile.write('/home/claude/aether9/Kaynak_Varliklar/08_Ses/Expedition/SW_HY_%s.wav'%ad,SR,(x*32000).astype('int16'));print(ad,round(n/SR,2))
