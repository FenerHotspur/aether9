# Arşivci Joan Hale ile danışmadaki Ruth'un sözleri: A9ExpeditionIndoor.cpp HostLine -> SW_BA_Walt_<n>.wav, SW_OF_Joan_<n>.wav, SW_LB_Ruth_<n>.wav.   python3 Tools/a9_of_joan.py     Sesler Kokoro karışımıdır, gerçek kimsenin sesi değildir.
import os,re,sys,numpy as np,soundfile as sf
from scipy.signal import resample_poly
from kokoro_onnx import Kokoro
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');s=open(P+'/Source/Aether9/Private/Expedition/A9ExpeditionIndoor.cpp',encoding='utf-8').read();s=s[s.index('HostLine[HostCount] = {'):];s=s[:s.index('};')]
K=Kokoro('/home/claude/tts/kokoro-v1.0.int8.onnx','/home/claude/tts/voices-v1.0.bin');g=K.get_voice_style;V={'Joan':(g('bf_emma')*.45+g('af_kore')*.55,.95),'Walt':(g('am_michael')*.55+g('bm_george')*.45,.88),'Ruth':(g('af_sarah')*.6+g('af_bella')*.4,.97)}
for ad,t in re.findall(r'TEXT\("(SW_\w+)"\), TEXT\("(.*?)"\)',s):
    if len(sys.argv)>1 and sys.argv[1] not in ad: continue
    v,h=V[ad.split('_')[2]];x,q=K.create(t,voice=v,speed=h,lang='en-us');e=np.where(np.abs(x)>.008)[0];d=np.gcd(48000,q);x=resample_poly(x[max(e[0]-240,0):e[-1]+1400].astype(float),48000//d,q//d);x*=.12/np.sqrt((x[np.abs(x)>.02]**2).mean());sf.write(P+'/Kaynak_Varliklar/08_Ses/Expedition/%s.wav'%ad,np.tanh(x*1.1)/1.1,48000,subtype='PCM_16');print(ad,t,'%.1f'%(len(x)/48000))
