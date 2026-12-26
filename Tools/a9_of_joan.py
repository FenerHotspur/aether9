# Arşivci Joan Hale'in sözleri: A9ExpeditionIndoor.cpp JoanLine -> SW_OF_Joan_<sıra>.wav.   python3 Tools/a9_of_joan.py     Ses banttakiyle aynı Kokoro karışımıdır, gerçek kimsenin sesi değildir.
import os,re,numpy as np,soundfile as sf
from scipy.signal import resample_poly
from kokoro_onnx import Kokoro
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');s=open(P+'/Source/Aether9/Private/Expedition/A9ExpeditionIndoor.cpp',encoding='utf-8').read();s=s[s.index('JoanLine[JoanCount] = {'):];s=s[:s.index('};')]
K=Kokoro('/home/claude/tts/kokoro-v1.0.int8.onnx','/home/claude/tts/voices-v1.0.bin');g=K.get_voice_style;v=g('bf_emma')*.45+g('af_kore')*.55
for i,t in enumerate(re.findall(r'TEXT\("(.*?)"\)',s)):
    x,q=K.create(t,voice=v,speed=.95,lang='en-us');e=np.where(np.abs(x)>.008)[0];d=np.gcd(48000,q);x=resample_poly(x[max(e[0]-240,0):e[-1]+1400].astype(float),48000//d,q//d);x*=.12/np.sqrt((x[np.abs(x)>.02]**2).mean());sf.write(P+'/Kaynak_Varliklar/08_Ses/Expedition/SW_OF_Joan_%d.wav'%i,np.tanh(x*1.1)/1.1,48000,subtype='PCM_16');print(i,t,'%.1f'%(len(x)/48000))
