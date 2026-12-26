# Kantin masasındaki konuşmaların sesi: A9ExpeditionIndoor.cpp Tables() satırlarından okunur -> SW_YM_Soh_<konuşma>_<satır>.wav.   python3 Tools/a9_ym_sohbet.py
# İki ses de Kokoro karışımıdır; gerçek kimsenin sesi değildir.
import os,re,numpy as np,soundfile as sf
from scipy.signal import resample_poly
from kokoro_onnx import Kokoro
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');s=open(P+'/Source/Aether9/Private/Expedition/A9ExpeditionIndoor.cpp',encoding='utf-8').read();s=s[s.index('static const TArray<FTable> T = {'):];s=s[:s.index('return T;')]
K=Kokoro('/home/claude/tts/kokoro-v1.0.int8.onnx','/home/claude/tts/voices-v1.0.bin');g=K.get_voice_style;V={4:(g('am_fenrir')*.55+g('am_onyx')*.45,.93),5:(g('am_puck')*.4+g('am_eric')*.6,.98)}
for i,r in enumerate(l for l in s.split('\n') if 'ETableWhen::' in l):
    for j,(k,t) in enumerate(re.findall(r'\{ (\d), TEXT\("(.*?)"\) \}',r)):
        x,q=K.create(t,voice=V[int(k)][0],speed=V[int(k)][1],lang='en-us');e=np.where(np.abs(x)>.008)[0];d=np.gcd(48000,q);x=resample_poly(x[max(e[0]-240,0):e[-1]+1400].astype(float),48000//d,q//d)
        x*=.125/np.sqrt((x[np.abs(x)>.02]**2).mean());x=np.tanh(x*1.1)/1.1;sf.write(P+'/Kaynak_Varliklar/08_Ses/Expedition/SW_YM_Soh_%d_%d.wav'%(i,j),x,48000,subtype='PCM_16');print(i,j,k,t,'%.1f'%(len(x)/48000))
